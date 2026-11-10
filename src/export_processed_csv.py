"""Export a completed preprocessing run to stable, unscaled model CSVs."""

import argparse
from collections import Counter
from contextlib import closing
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
import tempfile

import numpy as np
import pandas as pd

if __package__:
    from .preprocessing import iter_processed_batches
    from .preprocessing.common import source_hash
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from src.preprocessing import iter_processed_batches
    from src.preprocessing.common import source_hash


FILES = {"train": "train.csv", "validation": "validate.csv", "test": "tests.csv"}


def export_csv(run_dir, output_dir=None, batch_size=4096):
    run_dir = Path(run_dir).resolve()
    output_dir = Path(output_dir).resolve() if output_dir else run_dir.parent
    if batch_size <= 0:
        raise ValueError("batch_size must be positive.")
    if not (run_dir / "COMPLETED").is_file():
        raise ValueError("Source run must have a COMPLETED marker.")
    report = json.loads((run_dir / "preprocessing_report.json").read_text(encoding="utf-8"))
    if report.get("passed") is not True:
        raise ValueError("Source preprocessing report did not pass.")
    schema = json.loads((run_dir / "feature_schema.json").read_text(encoding="utf-8"))
    features = schema["features"]
    if not features or len(set(features)) != len(features) or "label" in features:
        raise ValueError("Feature names must be unique and must not contain label.")
    support = pd.read_csv(run_dir / "split_support.csv")
    output_dir.mkdir(parents=True, exist_ok=True)
    # Exclusive lock prevents two exporters publishing to the same directory.
    lock_path = output_dir / ".export_csv.lock"
    with lock_path.open("x", encoding="utf-8") as lock:
        lock.write(str(run_dir))
    try:
        with tempfile.TemporaryDirectory(prefix=".csv-export-", dir=output_dir) as temporary:
            staging = Path(temporary)
            manifest = {"source_run": str(run_dir), "dataset": schema["dataset"],
                        "created_utc": datetime.now(timezone.utc).isoformat(),
                        "scaled": False, "features": features, "label_column": "label",
                        "training_scope": report.get("training_scope", "budgeted_train_subset"), "files": {},
                        "source_hashes": {name: source_hash(run_dir / name) for name in
                                          ("feature_schema.json", "shards.csv", "preprocessing_report.json", "split_support.csv")}}
            for split, filename in FILES.items():
                path = staging / filename
                columns = features + ["label"]
                counts, rows = Counter(), 0
                with path.open("w", encoding="utf-8", newline="") as target:
                    pd.DataFrame(columns=columns).to_csv(target, index=False)
                    with closing(iter_processed_batches(run_dir, split, batch_size, scaled=False)) as batches:
                        for matrix, metadata in batches:
                            if matrix.shape[1] != len(features) or metadata["label"].isna().any():
                                raise ValueError("Feature schema or labels do not match source shards.")
                            frame = pd.DataFrame(matrix, columns=features)
                            frame["label"] = metadata["label"].to_numpy()
                            # Nine significant digits round-trip finite float32 values.
                            frame.to_csv(target, index=False, header=False, float_format="%.9g")
                            counts.update(frame["label"])
                            rows += len(frame)
                    target.flush()
                    os.fsync(target.fileno())
                expected = support[support["split"] == split].groupby("label")["exported_rows"].sum()
                expected_counts = Counter({label: int(count) for label, count in expected.items() if count})
                if rows != report["exported_rows"][split] or counts != expected_counts:
                    raise ValueError(f"Source support/count mismatch: {split}")
                # Read the generated CSV back before replacing any existing output.
                verified, verified_rows = Counter(), 0
                with pd.read_csv(path, chunksize=batch_size, dtype={"label": "string"}) as reader:
                    for frame in reader:
                        if list(frame.columns) != columns or not np.isfinite(frame[features].to_numpy(dtype=np.float64)).all():
                            raise ValueError(f"Invalid generated CSV schema/features: {filename}")
                        verified.update(frame["label"])
                        verified_rows += len(frame)
                if verified_rows != rows or verified != counts:
                    raise ValueError(f"Generated CSV counts do not match: {filename}")
                manifest["files"][filename] = {"split": split, "rows": rows, "label_counts": dict(sorted(counts.items())),
                                                "size_bytes": path.stat().st_size, "sha256": source_hash(path)}
                print(f"Verified {filename}: {rows:,} rows", flush=True)
            (staging / "export_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            # Each replacement is atomic; publication of all four files is not a transaction.
            # Manifest is published last so its hashes identify the complete generation.
            for filename in [*FILES.values(), "export_manifest.json"]:
                os.replace(staging / filename, output_dir / filename)
        return output_dir
    finally:
        lock_path.unlink()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", required=True, type=Path)
    parser.add_argument("--output-dir", type=Path, help="Default: parent of the preprocessing run.")
    parser.add_argument("--batch-size", type=int, default=4096)
    args = parser.parse_args(argv)
    if args.batch_size <= 0:
        parser.error("--batch-size must be positive.")
    print(f"Saved CSV export: {export_csv(args.run_dir, args.output_dir, args.batch_size)}", flush=True)


if __name__ == "__main__":
    main()
