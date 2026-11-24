"""Refresh TCN summary tables from saved artifacts without loading models or data."""

import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import tempfile


TEST_FIELDS = {
    "test_macro_f1": "macro_f1",
    "test_accuracy": "accuracy",
    "test_weighted_f1": "weighted_f1",
    "test_fpr_benign": "fpr_benign",
}
SUMMARY_FIELDS = ["test_status", *TEST_FIELDS]
PAIRS = [
    ("A1_minus_A0", ("last", "weighted_ce"), ("last", "ce")),
    ("A2_minus_A1", ("attention_last", "weighted_ce"), ("last", "weighted_ce")),
    ("A2_minus_A0", ("attention_last", "weighted_ce"), ("last", "ce")),
]


def _read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _score(value, name):
    if isinstance(value, bool):
        raise ValueError(f"Invalid metric {name}: {value!r}")
    number = float(value)
    if not math.isfinite(number) or not 0 <= number <= 1:
        raise ValueError(f"Invalid metric {name}: {value!r}")
    return number


def _atomic_write(path, write):
    descriptor, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="") as stream:
            write(stream)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def refresh_tcn_summary(run_dir):
    """Validate saved test/checkpoint pairs and rewrite comparison + ablation only.

    Uses config.json from the selected run, never the current notebook settings.
    Missing test pairs stay not_evaluated; incomplete or mismatched pairs fail
    before either summary is written. No PyTorch, preprocessing or inference.
    """
    run_dir = Path(run_dir).expanduser().resolve()
    variants = _read_json(run_dir / "config.json")["models"]
    configured = {}
    variant_keys = set()
    for variant in variants:
        model_id = variant["id"]
        key = (variant["readout"], variant["loss"])
        if (not model_id or any(c not in
                "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for c in model_id)
                or model_id in configured or key in variant_keys):
            raise ValueError(f"Invalid or duplicate model configuration: {model_id!r}")
        configured[model_id] = variant
        variant_keys.add(key)
    if not configured:
        raise ValueError("No models configured.")

    with (run_dir / "validation_comparison.csv").open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fields = list(reader.fieldnames or [])
        validation_rows = list(reader)
    if not {"model_id", "readout", "loss", "validation_macro_f1"}.issubset(fields):
        raise ValueError("Validation comparison is missing required columns.")
    if not validation_rows:
        raise ValueError("No completed validation models to summarize.")
    by_id = {}
    for row in validation_rows:
        model_id = row["model_id"]
        if model_id not in configured or model_id in by_id:
            raise ValueError(f"Unknown or duplicate validation model: {model_id!r}")
        variant = configured[model_id]
        if (row["readout"], row["loss"]) != (variant["readout"], variant["loss"]):
            raise ValueError(f"Readout/loss differs from saved config: {model_id}")
        row["validation_macro_f1"] = _score(row["validation_macro_f1"], f"{model_id}.validation_macro_f1")
        by_id[model_id] = row

    rows = []
    for model_id in configured:
        if model_id not in by_id:
            continue
        row = {key: value for key, value in by_id[model_id].items() if key not in SUMMARY_FIELDS}
        row.update(test_status="not_evaluated", **{key: "" for key in TEST_FIELDS})
        model_dir = run_dir / model_id
        protocol_path = model_dir / "test_protocol.json"
        metrics_path = model_dir / "test_metrics.json"
        if protocol_path.is_file() != metrics_path.is_file():
            raise ValueError(f"Incomplete test artifacts (need protocol and metrics): {model_id}")
        if protocol_path.is_file():
            protocol = _read_json(protocol_path)
            with (model_dir / "best_model.pt").open("rb") as stream:
                checkpoint_hash = hashlib.file_digest(stream, "sha256").hexdigest()
            if protocol.get("checkpoint_sha256") != checkpoint_hash:
                raise ValueError(f"Checkpoint changed after test: {model_id}")
            summary = _read_json(metrics_path)
            for column, metric in TEST_FIELDS.items():
                row[column] = _score(summary[metric], f"{model_id}.{metric}")
            row["test_status"] = "completed"
        rows.append(row)

    by_variant = {(row["readout"], row["loss"]): row for row in rows}
    deltas = {"scope": "A1-A0: class weighting; A2-A1: attention with weighted CE; "
              "A2-A0: readout and loss both change; available pairs only; one seed"}
    for name, left, right in PAIRS:
        if left in by_variant and right in by_variant:
            a, b = by_variant[left], by_variant[right]
            deltas[f"delta_validation_macro_f1_{name}"] = (
                float(a["validation_macro_f1"]) - float(b["validation_macro_f1"]))
            if a["test_status"] == b["test_status"] == "completed":
                deltas[f"delta_test_macro_f1_{name}"] = a["test_macro_f1"] - b["test_macro_f1"]

    # Validate everything above before replacing either derived summary.
    output_fields = [field for field in fields if field not in SUMMARY_FIELDS] + SUMMARY_FIELDS

    def write_table(stream):
        writer = csv.DictWriter(stream, fieldnames=output_fields)
        writer.writeheader()
        writer.writerows(rows)

    delta_content = json.dumps(deltas, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    _atomic_write(run_dir / "comparison.csv", write_table)
    _atomic_write(run_dir / "ablation_deltas.json", lambda stream: stream.write(delta_content))
    return rows, deltas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dirs", nargs="+", type=Path, help="Existing TCN run directories")
    args = parser.parse_args()
    for run_dir in args.run_dirs:
        rows, _ = refresh_tcn_summary(run_dir)
        completed = sum(row["test_status"] == "completed" for row in rows)
        print(f"{run_dir}: refreshed comparison.csv and ablation_deltas.json; "
              f"{completed}/{len(rows)} models tested. No training or inference.")


if __name__ == "__main__":
    main()
