"""Raw CSV -> cleaned predictor groups -> splits/subset -> feature shards.

The temporary vector store is used only for
equality verification/fitting and removed after successful export. The final
manifest retains row references without storing every flow's feature vector.
"""

from __future__ import annotations

from collections import Counter
from contextlib import closing
import csv
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
import pickle
import shutil
import sqlite3
import time
import uuid
import zlib

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .common import (SPLITS, canonical_labels, class_weights, find_label_column,
                     iter_chunks, normalize_header, source_hash, write_json)
from .splitting import assign_and_select
from .benchmark import create_benchmark, input_chunks, load_benchmark

MISSING = {"", "nan", "na", "n/a", "null", "none", "<na>"}
INTERNAL = {"row_id", "source_hash", "source_file", "record_index", "label_raw", "label_canonical", "label_binary", "label_id"}
METHOD = "stratified-predictor-groups"
SCHEMA_VERSION = 2


def check_space(output, minimum):
    if shutil.disk_usage(output).free < minimum * 1024**3:
        raise OSError(f"Free space below --min-free-gib={minimum}: {output}")


def batches(connection, query, size, parameters=()):
    with closing(connection.execute(query, parameters)) as cursor:
        while rows := cursor.fetchmany(size):
            yield rows


def protocol_token(value):
    text = str(value).strip()
    if text.casefold() in MISSING:
        return "missing"
    try:
        number = Decimal(text)
        if not number.is_finite():
            return "missing"
        # Protocol numbers are small; avoid arbitrary ordinal encoding.
        text = str(int(number)) if number == number.to_integral_value() else str(number.normalize())
    except InvalidOperation:
        pass
    return "value:" + text


def clean(frame, numeric_columns, protocol_column, spec, quality=None):
    labels = canonical_labels(frame[find_label_column(frame.columns)], spec).tolist()
    numeric = np.empty((len(frame), len(numeric_columns)), dtype=np.float32)
    reasons = [set() for _ in range(len(frame))]
    for index, name in enumerate(numeric_columns):
        raw = frame[name] if name in frame else pd.Series("", index=frame.index, dtype="string")
        missing = raw.str.strip().str.casefold().isin(MISSING).to_numpy(dtype=bool)
        parsed = pd.to_numeric(raw.mask(missing), errors="coerce").to_numpy(dtype=float, na_value=np.nan)
        parse_fail = np.isnan(parsed) & ~missing
        infinite = np.isinf(parsed)
        negative = np.isfinite(parsed) & (parsed < 0)
        if quality is not None:
            for reason, mask in [("missing", missing), ("parse_failure", parse_fail), ("inf", infinite), ("negative_finite", negative)]:
                quality[name, reason] += int(mask.sum())
        for row in np.flatnonzero(parse_fail):
            reasons[row].add("numeric_parse_failure")
        if name.casefold() == "flow duration":
            for row in np.flatnonzero(negative):
                reasons[row].add("negative_duration")
        if name.casefold() in {"source port", "destination port"}:
            with np.errstate(invalid="ignore"):
                invalid_port = ~missing & (~np.isfinite(parsed) | (parsed < 0) | (parsed > 65535) | (parsed != np.floor(parsed)))
            for row in np.flatnonzero(invalid_port):
                reasons[row].add("invalid_port")
            if quality is not None:
                quality[name, "invalid_port"] += int(invalid_port.sum())
        parsed[infinite] = np.nan
        with np.errstate(over="ignore", invalid="ignore"):
            rounded = parsed.astype(np.float32)
        overflow = np.isfinite(parsed) & ~np.isfinite(rounded)
        for row in np.flatnonzero(overflow):
            reasons[row].add("float32_overflow")
        if quality is not None:
            quality[name, "float32_overflow"] += int(overflow.sum())
        rounded[overflow] = np.nan
        rounded[rounded == 0] = 0.0
        numeric[:, index] = rounded
    if protocol_column:
        raw_protocol = frame[protocol_column] if protocol_column in frame else [""] * len(frame)
        protocols = [protocol_token(value) for value in raw_protocol]
    else:
        protocols = [""] * len(frame)
    return numeric, protocols, labels, [";".join(sorted(value)) for value in reasons]


def vector_bytes(values):
    values = np.asarray(values, dtype="<f4").copy()
    values[np.isnan(values)] = np.nan
    values[values == 0] = 0.0
    return values.tobytes()


def vector_hash(payload):
    return hashlib.sha256(payload).digest(), hashlib.blake2b(payload, digest_size=16).digest()


@dataclass
class Preprocessor:
    numeric_columns: list[str]
    numeric_indices: list[int]
    imputer: object
    encoder: object
    keep_indices: list[int]
    feature_columns: list[str]
    scaler: object = None

    def transform(self, numeric, protocols):
        pieces = []
        if self.imputer is not None:
            pieces.append(self.imputer.transform(numeric[:, self.numeric_indices]))
        if self.encoder is not None:
            pieces.append(self.encoder.transform(np.asarray(protocols, dtype=object).reshape(-1, 1)))
        result = np.concatenate(pieces, axis=1)[:, self.keep_indices]
        with np.errstate(over="ignore", invalid="ignore"):
            result = result.astype(np.float32)
        if not np.isfinite(result).all():
            raise ValueError("Non-finite float32 output; choose a documented numeric policy before proceeding.")
        return result

    def scaled(self, features):
        """Scale the one stored imputed feature matrix when a model needs it."""
        return self.scaler.transform(features)


def create_stores(db, work):
    db.executescript("""
        PRAGMA journal_mode=DELETE; PRAGMA cache_size=-65536; PRAGMA foreign_keys=ON;
        CREATE TABLE sources(source_id INTEGER PRIMARY KEY,source_file TEXT,source_hash TEXT UNIQUE);
        CREATE TABLE labels(label_id INTEGER PRIMARY KEY,label_raw TEXT UNIQUE,canonical TEXT);
        CREATE TABLE groups(group_pk INTEGER PRIMARY KEY,fingerprint BLOB,guard BLOB,canonical TEXT,
            protocol TEXT,row_count INTEGER NOT NULL DEFAULT 0,split TEXT,
            reason_codes TEXT NOT NULL DEFAULT '',tie BLOB,training_selected INTEGER NOT NULL DEFAULT 0,
            label_count INTEGER NOT NULL DEFAULT 0,priority INTEGER,
            UNIQUE(fingerprint,guard),CHECK(split IN ('train','validation','test')));
        CREATE TABLE group_labels(group_pk INTEGER REFERENCES groups,canonical TEXT,row_count INTEGER NOT NULL,
            PRIMARY KEY(group_pk,canonical)) WITHOUT ROWID;
        CREATE TRIGGER new_group_label AFTER INSERT ON group_labels BEGIN
            UPDATE groups SET canonical=CASE WHEN label_count=0 THEN NEW.canonical ELSE NULL END,
                label_count=label_count+1 WHERE group_pk=NEW.group_pk;
        END;
        CREATE TABLE records(source_id INTEGER REFERENCES sources,record_index INTEGER,
            group_pk INTEGER REFERENCES groups,label_id INTEGER REFERENCES labels,reason_codes TEXT NOT NULL,
            PRIMARY KEY(source_id,record_index)) WITHOUT ROWID;
        CREATE VIEW row_assignments AS SELECT s.source_hash || ':' || r.record_index AS row_id,
            CASE WHEN g.group_pk IS NOT NULL THEN lower(hex(g.fingerprint)) || ':' || lower(hex(g.guard)) END AS group_id,
            COALESCE(g.split,'quarantine') AS split,
            CASE WHEN r.reason_codes!='' THEN r.reason_codes ELSE g.reason_codes END AS reason_codes,
            COALESCE(g.training_selected,0) AS training_selected,
            COALESCE(g.label_count>1,0) AS ambiguous_group,
            s.source_file,s.source_hash,r.record_index,l.label_raw,l.canonical AS label_canonical
            FROM records r JOIN sources s USING(source_id) JOIN labels l USING(label_id) LEFT JOIN groups g USING(group_pk);
        CREATE VIEW training_subset AS SELECT * FROM row_assignments WHERE split='train' AND training_selected=1;
        CREATE VIEW quarantine_manifest AS SELECT * FROM row_assignments WHERE split='quarantine';
    """)
    work.executescript("""
        PRAGMA journal_mode=DELETE; PRAGMA cache_size=-32768;
        CREATE TABLE vectors(group_pk INTEGER PRIMARY KEY,vector BLOB NOT NULL);
        CREATE TABLE transformed(fingerprint BLOB,guard BLOB,group_pk INTEGER,split TEXT,
                                 PRIMARY KEY(fingerprint,guard)) WITHOUT ROWID;
    """)


def ingest(db, work, frame, numeric, protocols, labels, reasons, source_id, record_indices, prefix, seed):
    raw_labels = frame[find_label_column(frame.columns)].tolist()
    label_ids = {}
    for raw, canonical in zip(raw_labels, labels):
        if raw not in label_ids:
            db.execute("INSERT OR IGNORE INTO labels(label_raw,canonical) VALUES (?,?)", (raw, canonical))
            label_ids[raw] = db.execute("SELECT label_id FROM labels WHERE label_raw=?", (raw,)).fetchone()[0]
    records, counts, label_counts = [], Counter(), Counter()
    for index, (values, protocol, label, reason) in enumerate(zip(numeric, protocols, labels, reasons)):
        group = None
        if not reason:
            vector = vector_bytes(values)
            payload = prefix + json.dumps(protocol).encode() + b"\n" + vector
            fingerprint, guard = vector_hash(payload)
            existing = db.execute("SELECT group_pk,protocol FROM groups WHERE fingerprint=? AND guard=?", (fingerprint, guard)).fetchone()
            if existing:
                group, original_protocol = existing
                stored = work.execute("SELECT vector FROM vectors WHERE group_pk=?", (group,)).fetchone()[0]
                original_payload = prefix + json.dumps(original_protocol).encode() + b"\n" + zlib.decompress(stored)
                if original_payload != payload:
                    raise ValueError("Predictor fingerprint collision failed equality verification.")
            else:
                tie = hashlib.sha256(str(seed).encode() + fingerprint + guard).digest()
                cursor = db.execute("INSERT INTO groups(fingerprint,guard,canonical,protocol,tie) VALUES (?,?,?,?,?)", (fingerprint, guard, label, protocol, tie))
                group = cursor.lastrowid
                work.execute("INSERT INTO vectors VALUES (?,?)", (group, zlib.compress(vector)))
            counts[group] += 1
            label_counts[group, label] += 1
        records.append((source_id, record_indices[index], group, label_ids[raw_labels[index]], reason))
    db.executemany("INSERT INTO records VALUES (?,?,?,?,?)", records)
    db.executemany("UPDATE groups SET row_count=row_count+? WHERE group_pk=?", [(count, group) for group, count in counts.items()])
    db.executemany("""INSERT INTO group_labels VALUES (?,?,?)
        ON CONFLICT(group_pk,canonical) DO UPDATE SET row_count=row_count+excluded.row_count""",
        [(group, label, count) for (group, label), count in label_counts.items()])



def load_vector(work, group, width):
    data = work.execute("SELECT vector FROM vectors WHERE group_pk=?", (group,)).fetchone()[0]
    return np.frombuffer(zlib.decompress(data), dtype="<f4", count=width)


def fit_preprocessor(db, work, columns, protocol_column, selected, args):
    count = sum(selected.values())
    categories = [row[0] for row in db.execute("SELECT DISTINCT protocol FROM groups WHERE training_selected=1 ORDER BY protocol")] if protocol_column else []
    estimate = count * max(1, len(columns) + len(categories)) * 8 * 6
    if estimate > args.max_fit_gib * 1024**3:
        raise MemoryError(f"Estimated fit matrices {estimate/1024**3:.2f} GiB exceed --max-fit-gib. Whole groups may exceed the requested train budget; reduce scope or explicitly raise the limit.")
    numeric = np.empty((count, len(columns)), dtype=np.float64)
    protocols, offset = [], 0
    for group, size, protocol in db.execute("SELECT group_pk,row_count,protocol FROM groups WHERE training_selected=1 ORDER BY fingerprint,guard"):
        numeric[offset:offset + size] = load_vector(work, group, len(columns))
        protocols.extend([protocol] * size)
        offset += size
    if offset != count:
        raise ValueError("Fit rows differ from selected training rows.")
    valid = [index for index in range(len(columns)) if np.isfinite(numeric[:, index]).any()]
    imputer, encoder, pieces, names = None, None, [], []
    if valid:
        imputer = SimpleImputer(strategy="median")
        pieces.append(imputer.fit_transform(numeric[:, valid]))
        names.extend(columns[index] for index in valid)
    if protocol_column:
        encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
        pieces.append(encoder.fit_transform(np.asarray(protocols, dtype=object).reshape(-1, 1)))
        names.extend(encoder.get_feature_names_out([protocol_column]).tolist())
    if not pieces:
        raise ValueError("All numeric features are missing in the training subset.")
    base = np.concatenate(pieces, axis=1)
    keep = np.flatnonzero(np.ptp(base, axis=0) > 0).tolist()
    if not keep:
        raise ValueError("No nonconstant features remain on the training subset.")
    features = [names[index] for index in keep]
    if len(set(features)) != len(features):
        raise ValueError("Encoded feature names collide with numeric feature names.")
    processor = Preprocessor(columns, valid, imputer, encoder, keep, features)
    train = processor.transform(numeric, protocols)
    processor.scaler = StandardScaler().fit(train)
    details = {"features": features, "numeric_candidates": columns,
               "dropped_all_missing_train": [name for index, name in enumerate(columns) if index not in valid],
               "dropped_constant_train": [name for index, name in enumerate(names) if index not in keep],
               "protocol_categories_train": categories, "protocol_unknown_policy": "all-zero encoding",
               "stored_features": "imputed and one-hot encoded, float32, unscaled", "fit_rows": count}
    return processor, details


def check_transformed_collisions(db, work, processor, args, output, check):
    collisions = []
    matching_groups, checked_groups = 0, 0
    query = "SELECT group_pk,split,protocol FROM groups WHERE split IN ('validation','test') OR training_selected=1"
    for batch in batches(db, query, args.chunksize):
        check()
        matrix = np.stack([load_vector(work, group, len(processor.numeric_columns)) for group, _, _ in batch])
        transformed = processor.transform(matrix, [protocol for _, _, protocol in batch])
        with work:
            for ((group, split, current_protocol), values, raw_values) in zip(batch, transformed, matrix):
                checked_groups += 1
                payload = values.copy()
                payload[payload == 0] = 0
                fingerprint, guard = vector_hash(payload.tobytes())
                previous = work.execute("SELECT group_pk,split FROM transformed WHERE fingerprint=? AND guard=?", (fingerprint, guard)).fetchone()
                if previous:
                    other, other_split = previous
                    protocol = db.execute("SELECT protocol FROM groups WHERE group_pk=?", (other,)).fetchone()[0]
                    other_values = processor.transform(load_vector(work, other, len(processor.numeric_columns)).reshape(1, -1), [protocol])[0]
                    if not np.array_equal(values, other_values):
                        raise ValueError("Transformed fingerprint collision failed equality verification.")
                    if other_split != split:
                        matching_groups += 1
                        if len(collisions) < 100:
                            other_raw = load_vector(work, other, len(processor.numeric_columns))
                            causes = []
                            if np.any(np.isnan(raw_values) != np.isnan(other_raw)):
                                causes.append("imputation")
                            if current_protocol != protocol:
                                causes.append("category_encoding")
                            numeric_kept = {processor.numeric_indices[index] for index in processor.keep_indices
                                            if index < len(processor.numeric_indices)}
                            if any(not (raw_values[index] == other_raw[index] or
                                        (np.isnan(raw_values[index]) and np.isnan(other_raw[index])))
                                   for index in range(len(raw_values)) if index not in numeric_kept):
                                causes.append("feature_removal")
                            collisions.append({"group_a": other, "split_a": other_split, "group_b": group, "split_b": split,
                                               "type": "learned_transform_projection", "possible_causes": causes})
                else:
                    work.execute("INSERT INTO transformed VALUES (?,?,?,?)", (fingerprint, guard, group, split))
    summary = {"checked_groups": checked_groups, "cross_split_matches_to_representative": matching_groups,
               "sample_limit": 100, "examples": collisions,
               "policy": "diagnostic_only; raw float32 groups remain isolated, labels and split IDs unchanged",
               "count_note": "Matches to one representative per output vector, not all pairwise row/group matches."}
    write_json(output / "transformed_collisions.json", summary)
    if matching_groups:
        print(f"Recorded {matching_groups:,} cross-split matches after learned projection; see transformed_collisions.json. Raw predictor groups remain isolated.", flush=True)
    return summary


def export_shards(db, files, hashes, spec, args, columns, protocol_column, metadata_names, processor, output, check, benchmark=None):
    (output / "features").mkdir()
    (output / "labels_metadata").mkdir()
    shard_rows, exported = [], Counter()
    for source_id, path in enumerate(files, 1):
        for frame, ids, record_indices in input_chunks(path, spec, args, hashes[path], source_id, benchmark):
            check()
            assignments = db.execute("""SELECT r.record_index,g.split,g.training_selected,
                lower(hex(g.fingerprint)) || ':' || lower(hex(g.guard)),g.label_count>1
                FROM records r LEFT JOIN groups g USING(group_pk)
                WHERE r.source_id=? AND r.record_index>=? AND r.record_index<? ORDER BY r.record_index""",
                (source_id, record_indices[0], record_indices[-1] + 1)).fetchall()
            if [row[0] for row in assignments] != record_indices:
                raise ValueError("Export records do not match original CSV offsets.")
            numeric, protocols, labels, _ = clean(frame, columns, protocol_column, spec)
            for split in SPLITS:
                positions = [index for index, (_, assigned, selected, _, _) in enumerate(assignments)
                             if assigned == split and (split != "train" or selected)]
                if not positions:
                    continue
                values = processor.transform(numeric[positions], [protocols[index] for index in positions])
                shard = len(shard_rows)
                feature_path = f"features/shard_{shard:06d}.npy"
                metadata_path = f"labels_metadata/shard_{shard:06d}.csv"
                np.save(output / feature_path, values, allow_pickle=False)
                selected_labels = [labels[index] for index in positions]
                meta = pd.DataFrame({"row_id": ids.iloc[positions].to_numpy(),
                                     "group_id": [assignments[index][3] for index in positions],
                                     "ambiguous_group": [int(assignments[index][4]) for index in positions],
                                     "record_index": [record_indices[index] for index in positions],
                                     "label": selected_labels, "label_id": [spec.labels.index(label) for label in selected_labels],
                                     "label_binary": [int(label != "BENIGN") for label in selected_labels], "split": split})
                for name in metadata_names:
                    meta[f"raw_metadata:{name}"] = frame[name].iloc[positions].to_numpy() if name in frame else ""
                meta.to_csv(output / metadata_path, index=False)
                exported[split] += len(positions)
                shard_rows.append({"shard_id": shard, "split": split, "rows": len(positions), "features": feature_path,
                                   "metadata": metadata_path, "source_file": str(path.resolve()), "source_hash": hashes[path]})
        print(f"Exported requested scope: {path.name}", flush=True)
    pd.DataFrame(shard_rows, columns=["shard_id", "split", "rows", "features", "metadata", "source_file", "source_hash"]).to_csv(output / "shards.csv", index=False)
    return exported


def validate(db, manifest, selected, exported, processor, output, spec, args, check):
    if db.execute("SELECT COUNT(*) FROM groups WHERE split IS NULL").fetchone()[0]:
        raise ValueError("Unassigned predictor groups remain.")
    if db.execute("PRAGMA foreign_key_check").fetchone() or db.execute("PRAGMA quick_check").fetchone()[0] != "ok":
        raise ValueError("Manifest database integrity check failed.")
    counts, groups = Counter(), Counter()
    group_rows, group_total, ambiguous_rows, ambiguous_groups = 0, 0, 0, 0
    subset_counts = Counter()
    query = """SELECT g.group_pk,g.row_count,g.split,g.canonical,g.training_selected,
                      COUNT(r.record_index),COUNT(DISTINCT l.canonical),MIN(l.canonical),g.label_count
               FROM groups g LEFT JOIN records r USING(group_pk) LEFT JOIN labels l USING(label_id)
               GROUP BY g.group_pk"""
    for batch in batches(db, query, args.chunksize):
        check()
        for group, expected, split, label, subset, actual, classes, observed, label_count in batch:
            if expected != actual or not actual or (subset and split != "train"):
                raise ValueError(f"Group/record/subset reconciliation failed: {group}")
            group_rows += actual
            group_total += 1
            if split not in SPLITS or classes != label_count:
                raise ValueError("Invalid group split or label count.")
            stored_histogram = dict(db.execute("SELECT canonical,row_count FROM group_labels WHERE group_pk=?", (group,)))
            if classes == 1:
                actual_histogram = {observed: actual}
                if label != observed:
                    raise ValueError("Single-label group summary does not agree with records.")
            else:
                if label is not None:
                    raise ValueError("Ambiguous group must not have a majority/replacement label.")
                ambiguous_groups += 1
                ambiguous_rows += actual
                actual_histogram = dict(db.execute("""SELECT l.canonical,COUNT(*) FROM records r
                    JOIN labels l USING(label_id) WHERE r.group_pk=? GROUP BY l.canonical""", (group,)))
            if stored_histogram != actual_histogram:
                raise ValueError("Group label histogram does not match original record labels.")
            for member_label, count in actual_histogram.items():
                counts[member_label, split] += count
                groups[member_label, split] += 1
                if subset:
                    subset_counts[member_label] += count
    if any(subset_counts[label] != selected[label] for label in spec.labels):
        raise ValueError("Training subset label counts do not match original labels.")
    quarantine = Counter()
    query = """SELECT l.canonical,CASE WHEN r.reason_codes!='' THEN r.reason_codes ELSE g.reason_codes END
        FROM records r JOIN labels l USING(label_id) LEFT JOIN groups g USING(group_pk)
        WHERE r.group_pk IS NULL"""
    for batch in batches(db, query, args.chunksize):
        check()
        quarantine.update(batch)
    invalid_rows = db.execute("SELECT COUNT(*) FROM records WHERE group_pk IS NULL").fetchone()[0]
    total = sum(item["selected_records"] for item in manifest)
    source_counts = dict(db.execute("SELECT source_id,COUNT(*) FROM records GROUP BY source_id"))
    if group_rows + invalid_rows != total or sum(source_counts.values()) != total:
        raise ValueError("Input != grouped rows + invalid quarantine rows.")
    if any(source_counts.get(index, 0) != item["selected_records"] for index, item in enumerate(manifest, 1)):
        raise ValueError("Source counts differ from input manifest.")
    if sum(quarantine.values()) != invalid_rows:
        raise ValueError("Quarantine totals do not reconcile.")
    if sum(counts.values()) + sum(quarantine.values()) != total:
        raise ValueError("Input != train + validation + test + quarantine.")
    expected_export = {split: (sum(selected.values()) if split == "train" else
                              sum(counts[label, split] for label in spec.labels)) for split in SPLITS}
    if any(exported[split] != expected_export[split] for split in SPLITS):
        raise ValueError("Exported shard counts differ from manifest/subset.")
    if db.execute("SELECT COUNT(*) FROM training_subset").fetchone()[0] != sum(selected.values()):
        raise ValueError("Fit IDs/count do not match training subset.")
    with (output / "split_support.csv").open("w", encoding="utf-8", newline="") as target:
        writer = csv.writer(target)
        writer.writerow(["label", "split", "rows", "groups", "exported_rows"])
        for label in spec.labels:
            for split in SPLITS:
                writer.writerow([label, split, counts[label, split], groups[label, split],
                                 selected[label] if split == "train" else counts[label, split]])
    with (output / "quarantine_support.csv").open("w", encoding="utf-8", newline="") as target:
        writer = csv.writer(target)
        writer.writerow(["label", "reason_codes", "rows"])
        writer.writerows((label, reasons, count) for (label, reasons), count in sorted(quarantine.items()))
    with (output / "ambiguous_groups.csv").open("w", encoding="utf-8", newline="") as target:
        writer = csv.writer(target)
        writer.writerow(["group_id", "split", "group_rows", "label_count", "label", "label_rows"])
        query = """SELECT lower(hex(g.fingerprint)) || ':' || lower(hex(g.guard)),g.split,g.row_count,
                   g.label_count,l.canonical,l.row_count FROM groups g JOIN group_labels l USING(group_pk)
                   WHERE g.label_count>1"""
        for batch in batches(db, query, args.chunksize):
            check()
            writer.writerows(batch)
    weights = {label: selected[label] for label in spec.labels}
    write_json(output / "class_weights.json", {"balanced_observed_train_classes": class_weights(weights),
               "counts_training_subset": weights, "missing_train_classes": [label for label in spec.labels if not selected[label]]})
    train_labels = {label for label in spec.labels if selected[label]}
    heldout_labels = {label for label in spec.labels if counts[label, "validation"] or counts[label, "test"]}
    if not heldout_labels <= train_labels:
        raise ValueError("Held-out label absent from training subset; closed-set evaluation is invalid.")
    return {"passed": True, "input_rows": total, "predictor_groups": group_total,
            "quarantine_rows": sum(quarantine.values()), "invalid_rows": invalid_rows,
            "ambiguous_groups": ambiguous_groups, "ambiguous_rows": ambiguous_rows,
            "ambiguous_policy": "retain_original_labels_and_keep_whole_group_in_one_split",
            "split_rows": {split: sum(counts[label, split] for label in spec.labels) for split in SPLITS},
            "exported_rows": dict(exported), "training_subset_rows": sum(selected.values()),
            "train_budget_requested": args.train_budget,
            "training_scope": "all_train" if args.train_budget == "all" else "budgeted_train_subset",
            "train_budget_delta": None if args.train_budget == "all" else sum(selected.values()) - args.train_budget,
            "fit_rows": sum(selected.values()), "feature_count": len(processor.feature_columns),
            "all_expected_classes_in_train": train_labels == set(spec.labels),
            "missing_test_classes": [label for label in spec.labels if not counts[label, "test"]],
            "checks": ["row/source reconciliation", "unique source/record IDs", "one split per predictor group",
                       "mixed-label group isolation and original label counts", "training subset belongs to train", "fit uses full training subset",
                       "exported counts", "finite features", "learned-transform matches recorded separately",
                       "manifest integrity", "closed-set over observed held-out labels"]}


def run(args, spec) -> Path:
    started = time.perf_counter()
    benchmark = load_benchmark(args.benchmark_dir, spec) if args.benchmark_dir else None
    data_dir = args.data_dir or Path("data/raw") / spec.name
    files = ([Path(item["source_file"]) for item in benchmark["manifest"]] if benchmark else
             [args.input] if args.input else sorted(data_dir.glob("*.csv")))
    if not files or (benchmark is None and any(not path.is_file() for path in files)):
        raise FileNotFoundError(f"No raw CSVs: {args.input or data_dir}")
    output = args.output_dir / spec.name / ("preprocess-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8])
    output.mkdir(parents=True, exist_ok=False)
    check = lambda: check_space(output, args.min_free_gib)
    check()
    write_json(output / "run_config.json", {**vars(args), "method": METHOD, "schema_version": SCHEMA_VERSION,
               "scope": "benchmark_subset" if benchmark or args.max_rows_per_class else
                        "all_rows_of_selected_files" if args.all_rows else "pilot_head_per_file"})
    print(f"Preprocessing raw CSVs: {output}", flush=True)
    manifest, hashes, headers, label_names = [], {}, set(), set()
    for source_index, path in enumerate(files):
        check()
        print(f"Inventory: {path.name}", flush=True)
        original = benchmark["manifest"][source_index] if benchmark else None
        header_raw = original["header_raw"] if original else pd.read_csv(path, encoding=spec.encoding, nrows=0).columns.tolist()
        header = normalize_header(header_raw)
        label_names.add(find_label_column(header))
        headers.update(header)
        hashes[path] = original["source_hash"] if original else source_hash(path)
        manifest.append({"source_file": str(path.resolve()), "source_hash": hashes[path], "encoding": spec.encoding,
                         "size_bytes": original["size_bytes"] if original else path.stat().st_size, "header_raw": header_raw, "header": header})
    if len(set(hashes.values())) != len(files):
        raise ValueError("Identical source files produce duplicate row IDs; select each source once.")
    excluded = {name.casefold() for name in (*spec.metadata_columns, *spec.excluded_columns)} | INTERNAL
    predictors = sorted(name for name in headers if name not in label_names and name.casefold() not in excluded and not name.casefold().startswith("unnamed:"))
    protocol_columns = [name for name in predictors if name.casefold() == "protocol"]
    if len(protocol_columns) > 1:
        raise ValueError("Multiple Protocol aliases found; normalize schema explicitly.")
    protocol_column = protocol_columns[0] if protocol_columns else None
    columns = [name for name in predictors if name != protocol_column]
    if not predictors:
        raise ValueError("No predictors remain after the fixed feature exclusions.")
    metadata_fields = {name.casefold() for name in (*spec.metadata_columns, "Source Port", "Destination Port", "Inbound", "SimillarHTTP")}
    metadata_names = sorted(name for name in headers if name.casefold() in metadata_fields)
    schema = {"schema_version": SCHEMA_VERSION, "method": METHOD, "dataset": spec.name, "predictors_before_fit": predictors,
              "excluded_by_fixed_policy": sorted(name for name in headers if name.casefold() in excluded or name.casefold().startswith("unnamed:")),
              "group_identity": "cleaned float32 predictor bytes + canonical Protocol; NaN and signed zero unified",
              "grouping_dtype": "float32", "output_dtype": "float32",
              "port_policy": "retain numeric ports; observed nonmissing values must be integral and in [0,65535]",
              "ambiguous_policy": "retain original labels; stratify whole groups by label histogram",
              "negative_policy": "negative Flow Duration quarantined; finite negatives in other retained columns preserved and counted",
              "protocol_column": protocol_column, "metadata_columns": metadata_names}
    if benchmark and benchmark["schema"] != schema:
        raise ValueError("Benchmark cleaning/schema differs from the current policy; select a new benchmark explicitly.")
    if args.max_rows_per_class is not None:
        benchmark = create_benchmark(files, manifest, schema, columns, protocol_column, spec, args, clean)
    if benchmark:
        manifest = benchmark["manifest"]
        write_json(output / "benchmark_reference.json", {"path": str(benchmark["path"]),
                   "sampling_config": benchmark["config"], "sampling_report": benchmark["report"],
                   "artifact_hashes": benchmark["hashes"]})
    prefix = hashlib.sha256(json.dumps(schema, sort_keys=True).encode()).digest()
    write_json(output / "source_manifest.json", manifest)
    write_json(output / "feature_schema.json", schema)
    write_json(output / "label_mapping.json", {"raw_to_canonical": spec.label_mapping,
               "label_to_id": {label: index for index, label in enumerate(spec.labels)}})
    work_path = output / "preprocess_work.sqlite"
    quality = Counter()
    with closing(sqlite3.connect(output / "split_manifest.sqlite")) as db, closing(sqlite3.connect(work_path)) as work:
        create_stores(db, work)
        for source_id, (path, item) in enumerate(zip(files, manifest), 1):
            with db:
                db.execute("INSERT INTO sources VALUES (?,?,?)", (source_id, str(path.resolve()), hashes[path]))
            count = 0
            for frame, _, record_indices in input_chunks(path, spec, args, hashes[path], source_id, benchmark):
                check()
                numeric, protocols, labels, reasons = clean(frame, columns, protocol_column, spec, quality)
                with db, work:
                    ingest(db, work, frame, numeric, protocols, labels, reasons, source_id, record_indices, prefix, args.seed)
                count += len(frame)
                print(f"{path.name}: {count:,} input rows cleaned/grouped", flush=True)
            item["selected_records"] = count
        write_json(output / "source_manifest.json", manifest)
        if not sum(item["selected_records"] for item in manifest):
            raise ValueError("No records in input scope.")
        check()
        db.execute("CREATE INDEX group_labels_by_class ON group_labels(canonical,group_pk)")
        db.execute("CREATE INDEX records_group ON records(group_pk)")
        db.commit()
        print("Assigning predictor groups and selecting the training subset...", flush=True)
        policies, quotas, selected = assign_and_select(db, args, spec, check)
        print(f"Fitting transformers on all {sum(selected.values()):,} selected train rows...", flush=True)
        processor, learned = fit_preprocessor(db, work, columns, protocol_column, selected, args)
        schema.update(learned)
        write_json(output / "feature_schema.json", schema)
        with (output / "preprocessing_artifacts.pkl").open("wb") as target:
            pickle.dump({"preprocessor": processor, "feature_columns": processor.feature_columns,
                         "label_to_id": {label: index for index, label in enumerate(spec.labels)},
                         "dataset": spec.name, "schema_version": SCHEMA_VERSION}, target)
        print("Checking cross-split collisions after the fitted transform...", flush=True)
        transformed_matches = check_transformed_collisions(db, work, processor, args, output, check)
        print("Exporting feature/metadata shards...", flush=True)
        exported = export_shards(db, files, hashes, spec, args, columns, protocol_column, metadata_names, processor, output, check, benchmark)
        if benchmark:
            load_benchmark(benchmark["path"], spec)  # Verify the immutable saved input again.
        else:
            for path in files:
                if source_hash(path) != hashes[path]:
                    raise ValueError(f"Raw input changed during preprocessing: {path}")
        print("Reconciling manifests, support and exported row counts...", flush=True)
        report = validate(db, manifest, selected, exported, processor, output, spec, args, check)
        report.update({"method": METHOD, "class_policy": policies, "training_class_quotas": quotas,
                       "grouping_dtype": "float32", "output_dtype": "float32",
                       "transformed_matches": {key: value for key, value in transformed_matches.items() if key != "examples"},
                       "scope": "benchmark_subset" if benchmark else "all_rows_of_selected_files" if args.all_rows else "pilot_head_per_file",
                       "input_file_count": len(files),
                       "median_is_approximate": False,
                       "limitations": ["Tabular predictor-group holdout, not temporal/session holdout",
                                       "Pilot heads are not representative/full-dataset results",
                                       "Finite negative values outside duration are not certified valid",
                                       "Categorical Protocol unknowns encode as zeros",
                                       "Free-space reserve is not a full capacity forecast"]})
        if benchmark:
            report["benchmark"] = {"path": str(benchmark["path"]), "population_scan": benchmark["report"],
                                   "sampling_seed": benchmark["config"]["seed"],
                                   "distribution": "class-capped benchmark; not original population distribution"}
            report["limitations"].extend(["Grouping applies only to selected benchmark rows, not the whole population",
                                           "Row sampling does not preserve temporal segments for TCN"])
    try:
        work_path.unlink()
        report["temporary_store_removed"] = True
    except OSError as error:
        report["temporary_store_removed"] = False
        report["cleanup_error"] = str(error)
    with (output / "quality_summary.csv").open("w", encoding="utf-8", newline="") as target:
        writer = csv.writer(target)
        writer.writerow(["feature", "reason", "cells"])
        writer.writerows((name, reason, count) for (name, reason), count in sorted(quality.items()))
    report["elapsed_seconds"] = time.perf_counter() - started
    write_json(output / "preprocessing_report.json", report)
    (output / "preprocessing_report.md").write_text(
        "# Preprocessing report\n\n"
        f"Scope: {report['scope']}. "
        f"Dataset: {spec.name}. Input rows: {report['input_rows']}. Quarantine: {report['quarantine_rows']}. "
        f"Training subset/fit rows: {report['fit_rows']}. Features: {report['feature_count']}.\n\n"
        "All groups were built from raw CSVs using this run's fixed cleaning policy. "
        "Mixed-label groups retain original labels and stay in one split; label histograms drive stratification. "
        "Grouping and storage use float32. Matches introduced by learned transforms are diagnostic, not automatic quarantine. "
        "Group splits use whole-group budget selection. Stored feature shards are imputed/encoded "
        "float32 and unscaled; use the saved preprocessor scaler when needed.\n\n"
        "See split_support.csv, ambiguous_groups.csv, quarantine_support.csv, transformed_collisions.json, feature_schema.json and preprocessing_report.json. "
        "Manifest views row_assignments/training_subset/quarantine_manifest preserve IDs. "
        "No temporal generalization or TCN windows are claimed. Pilot limits describe only the selected file heads.\n",
        encoding="utf-8")
    check()
    (output / "COMPLETED").write_text("Preprocessing checks passed for the recorded input scope.\n", encoding="utf-8")
    if not report["all_expected_classes_in_train"] or report["missing_test_classes"]:
        print("Recorded scope does not cover every expected class in train/test; inspect split_support.csv before using it as a multiclass benchmark.", flush=True)
    return output


def iter_processed_batches(run_dir, split, batch_size=4096, scaled=False):
    """Read feature shards without concatenating a whole split in RAM."""
    run_dir = Path(run_dir)
    if split not in SPLITS or batch_size <= 0:
        raise ValueError("Choose train/validation/test and a positive batch size.")
    if not (run_dir / "COMPLETED").is_file():
        raise ValueError("Refusing to load an incomplete preprocessing run.")
    processor = None
    if scaled:
        with (run_dir / "preprocessing_artifacts.pkl").open("rb") as source:
            processor = pickle.load(source)["preprocessor"]
    with (run_dir / "shards.csv").open(encoding="utf-8", newline="") as source:
        for shard in csv.DictReader(source):
            if shard["split"] != split:
                continue
            values = np.load(run_dir / shard["features"], mmap_mode="r", allow_pickle=False)
            try:
                offset = 0
                with pd.read_csv(run_dir / shard["metadata"], chunksize=batch_size) as reader:
                    for metadata in reader:
                        # Own each batch so callers do not retain mmap file locks.
                        matrix = np.array(values[offset:offset + len(metadata)], copy=True)
                        if len(matrix) != len(metadata):
                            raise ValueError("Shard metadata/features do not align.")
                        if scaled:
                            matrix = processor.scaled(matrix)
                        if not np.isfinite(matrix).all():
                            raise ValueError("Non-finite model input in shard.")
                        metadata["source_file"] = shard["source_file"]
                        yield matrix, metadata
                        offset += len(metadata)
                if offset != len(values) or offset != int(shard["rows"]):
                    raise ValueError("Shard row counts do not match shard manifest.")
            finally:
                values._mmap.close()
