"""Bounded, per-class bottom-k sampling before predictor grouping.

Only selected candidates are stored. Raw rows are preserved in a standalone
cache so cleaning/splitting can be repeated without scanning the population.
"""

from collections import Counter
from contextlib import closing
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
import uuid

import pandas as pd

from .common import iter_chunks, source_hash, write_json


def priority(seed, identity):
    return hashlib.sha256(f"benchmark:{seed}:{identity}".encode()).hexdigest()


def check_space(path, minimum):
    if shutil.disk_usage(path).free < minimum * 1024**3:
        raise OSError(f"Benchmark free space below --min-free-gib={minimum}: {path}")


def create_benchmark(files, manifest, schema, columns, protocol_column, spec, args, cleaner):
    root = args.output_dir / spec.name / ("benchmark-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8])
    root.mkdir(parents=True, exist_ok=False)
    check = lambda: check_space(root, args.min_free_gib)
    check()
    write_json(root / "feature_schema.json", schema)
    write_json(root / "label_mapping.json", spec.label_mapping)
    write_json(root / "source_manifest.json", manifest)
    write_json(root / "sampling_config.json", {"dataset": spec.name, "seed": args.seed,
               "max_rows_per_class": args.max_rows_per_class, "algorithm": "per-class bottom-k SHA-256 row identity",
               "population_scope": "all_rows_of_selected_files", "sample_unit": "valid raw row before grouping",
               "distribution": "class-capped benchmark; not original population distribution"})
    print(f"Selecting benchmark before grouping: {root}", flush=True)
    quality, valid_counts, invalid_counts = Counter(), Counter(), Counter()
    stored, cutoffs = Counter(), {}
    database = root / "benchmark.sqlite"
    with closing(sqlite3.connect(database)) as db:
        db.executescript("""
            PRAGMA journal_mode=DELETE; PRAGMA cache_size=-32768;
            CREATE TABLE candidates(source_id INTEGER,record_index INTEGER,identity TEXT PRIMARY KEY,
                                    canonical TEXT,priority TEXT,row_json TEXT) WITHOUT ROWID;
            CREATE INDEX candidate_rank ON candidates(canonical,priority,identity);
        """)
        for source_id, (path, item) in enumerate(zip(files, manifest), 1):
            scanned = 0
            for frame, identities, offset in iter_chunks(path, spec, args, item["source_hash"]):
                check()
                _, _, labels, reasons = cleaner(frame, columns, protocol_column, spec, quality)
                incoming = {}
                for index, (identity, label, reason) in enumerate(zip(identities, labels, reasons)):
                    if reason:
                        invalid_counts[label, reason] += 1
                        continue
                    valid_counts[label] += 1
                    key = (priority(args.seed, identity), identity)
                    if label in cutoffs and key >= cutoffs[label]:
                        continue
                    # Serialize only candidates which can enter the bounded cache.
                    row = (source_id, offset + index, identity, label, key[0],
                           json.dumps(frame.iloc[index].to_dict(), ensure_ascii=False, separators=(",", ":")))
                    incoming.setdefault(label, []).append(row)
                with db:
                    for label, rows in incoming.items():
                        db.executemany("INSERT INTO candidates VALUES (?,?,?,?,?,?)", rows)
                        excess = max(0, stored[label] + len(rows) - args.max_rows_per_class)
                        if excess:
                            db.execute("""DELETE FROM candidates WHERE identity IN (
                                SELECT identity FROM candidates WHERE canonical=?
                                ORDER BY priority DESC,identity DESC LIMIT ?)""", (label, excess))
                        stored[label] = min(args.max_rows_per_class, stored[label] + len(rows))
                        if stored[label] == args.max_rows_per_class:
                            cutoffs[label] = db.execute("""SELECT priority,identity FROM candidates WHERE canonical=?
                                ORDER BY priority DESC,identity DESC LIMIT 1""", (label,)).fetchone()
                scanned += len(frame)
                print(f"Benchmark scan {path.name}: {scanned:,} raw rows; retained candidates={sum(stored.values()):,}", flush=True)
            item["scanned_records"] = scanned
        for path, item in zip(files, manifest):
            if source_hash(path) != item["source_hash"]:
                raise ValueError(f"Raw source changed while selecting benchmark: {path}")
        check()
        db.execute("CREATE UNIQUE INDEX candidate_source_order ON candidates(source_id,record_index)")
        db.commit()
        selected_counts = Counter(dict(db.execute("SELECT canonical,COUNT(*) FROM candidates GROUP BY canonical")))
        for label in spec.labels:
            if selected_counts[label] != min(args.max_rows_per_class, valid_counts[label]):
                raise ValueError(f"Benchmark class cap/count mismatch: {label}")
        if not sum(selected_counts.values()):
            raise ValueError("No valid benchmark rows selected.")
        source_counts = dict(db.execute("SELECT source_id,COUNT(*) FROM candidates GROUP BY source_id"))
        for source_id, item in enumerate(manifest, 1):
            item["selected_records"] = source_counts.get(source_id, 0)
        scanned_total = sum(item["scanned_records"] for item in manifest)
        if sum(valid_counts.values()) + sum(invalid_counts.values()) != scanned_total:
            raise ValueError("Population scan counts do not reconcile.")
        if db.execute("PRAGMA quick_check").fetchone()[0] != "ok":
            raise ValueError("Benchmark SQLite integrity check failed.")
    write_json(root / "source_manifest.json", manifest)
    pd.DataFrame([{"label": label, "valid_population_rows": valid_counts[label], "selected_rows": selected_counts[label],
                   "valid_not_selected": valid_counts[label] - selected_counts[label]} for label in spec.labels]).to_csv(root / "sampling_support.csv", index=False)
    pd.DataFrame([{"label": label, "reason_codes": reason, "rows": count} for (label, reason), count in sorted(invalid_counts.items())],
                 columns=["label", "reason_codes", "rows"]).to_csv(root / "population_exclusions.csv", index=False)
    pd.DataFrame([{"feature": feature, "reason": reason, "cells": count} for (feature, reason), count in sorted(quality.items())],
                 columns=["feature", "reason", "cells"]).to_csv(root / "population_quality.csv", index=False)
    write_json(root / "sampling_report.json", {"population_rows": scanned_total,
               "valid_population_rows": sum(valid_counts.values()), "excluded_population_rows": sum(invalid_counts.values()),
               "benchmark_rows": sum(selected_counts.values()), "selected_by_class": dict(selected_counts),
               "grouping": "Not performed on the population; only on the retained benchmark in preprocessing.",
               "limitations": ["Sampling changes class distribution", "Does not preserve temporal segments",
                               "Duplicates/conflicts outside the selected benchmark are not exhaustively grouped",
                               "Population exclusions are counts, not a full row-level quarantine manifest"]})
    # Hash each standalone input artifact after closing SQLite, before completion.
    write_json(root / "artifact_hashes.json", {path.name: source_hash(path) for path in sorted(root.iterdir()) if path.is_file()})
    check()
    (root / "COMPLETED").write_text("Benchmark selection completed; see sampling_report.json.\n", encoding="utf-8")
    return load_benchmark(root, spec)


def load_benchmark(root, spec):
    root = Path(root).resolve()
    if not (root / "COMPLETED").is_file():
        raise ValueError("Benchmark must have a COMPLETED marker.")
    if not (root / "benchmark.sqlite").is_file() or not (root / "artifact_hashes.json").is_file():
        raise ValueError("Choose a benchmark cache directory, not a processed run directory.")
    hashes = json.loads((root / "artifact_hashes.json").read_text(encoding="utf-8"))
    required = {"benchmark.sqlite", "sampling_config.json", "source_manifest.json", "feature_schema.json", "label_mapping.json", "sampling_report.json"}
    if not required <= set(hashes):
        raise ValueError("Benchmark is missing required artifact hashes.")
    for name, expected in hashes.items():
        if Path(name).name != name or source_hash(root / name) != expected:
            raise ValueError(f"Benchmark artifact changed: {name}")
    config = json.loads((root / "sampling_config.json").read_text(encoding="utf-8"))
    mapping = json.loads((root / "label_mapping.json").read_text(encoding="utf-8"))
    if config["dataset"] != spec.name or mapping != spec.label_mapping:
        raise ValueError("Benchmark dataset/label mapping does not match current configuration.")
    return {"path": root, "hashes": hashes, "config": config,
            "manifest": json.loads((root / "source_manifest.json").read_text(encoding="utf-8")),
            "schema": json.loads((root / "feature_schema.json").read_text(encoding="utf-8")),
            "report": json.loads((root / "sampling_report.json").read_text(encoding="utf-8"))}


def input_chunks(path, spec, args, digest, source_id, benchmark=None):
    if benchmark is None:
        for frame, identities, offset in iter_chunks(path, spec, args, digest):
            yield frame, identities, list(range(offset, offset + len(frame)))
        return
    database = (benchmark["path"] / "benchmark.sqlite").as_uri() + "?mode=ro"
    with closing(sqlite3.connect(database, uri=True)) as db:
        with closing(db.execute("SELECT record_index,identity,row_json FROM candidates WHERE source_id=? ORDER BY record_index", (source_id,))) as cursor:
            while batch := cursor.fetchmany(args.chunksize):
                frame = pd.DataFrame([json.loads(row[2]) for row in batch]).astype("string")
                yield frame, pd.Series([row[1] for row in batch]), [row[0] for row in batch]
