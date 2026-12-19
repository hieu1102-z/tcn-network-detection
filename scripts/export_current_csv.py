"""Export the current benchmark as train, validate, and test CSVs per dataset."""

import argparse
from collections import Counter
from contextlib import closing
import csv
from hashlib import file_digest
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
if not __package__:
    sys.path.insert(0, str(ROOT))

from src.baseline.benchmark_data import iter_flow_batches


DATASETS = ("cicids2017", "cicddos2019")
SPLIT_FILES = {"train": "train.csv", "validation": "validate.csv", "test": "test.csv"}
TARGET_COLUMNS = ("window_id", "split", "label_id", "target_row_id")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_flows(run_dir, output_dir, features, labels, source_run_id):
    counts = Counter()
    for split, filename in SPLIT_FILES.items():
        with (
            (output_dir / filename).open("w", encoding="utf-8-sig", newline="") as output,
            (run_dir / "common_targets.csv").open(encoding="utf-8-sig", newline="") as source,
            closing(iter_flow_batches(run_dir, split)) as batches,
        ):
            writer = csv.writer(output)
            writer.writerow([*TARGET_COLUMNS, "label", "source_run_id", *features])
            targets = (row for row in csv.DictReader(source) if row["split"] == split)
            flows = (
                flow for matrix, label_ids, target_ids in batches
                for flow in zip(matrix, label_ids, target_ids, strict=True)
            )
            for target, (values, label_id, target_id) in zip(targets, flows, strict=True):
                if int(target["label_id"]) != label_id or target["target_row_id"] != target_id:
                    raise ValueError(f"Target mismatch in {split}, window {target['window_id']}")
                label = labels[int(label_id)]
                writer.writerow([
                    *(target[column] for column in TARGET_COLUMNS), label, source_run_id,
                    # Nine significant digits preserve float32 values on readback.
                    *(format(value, ".9g") for value in values),
                ])
                counts[split, label] += 1
    return counts


def export_dataset(dataset, run_dir, output_dir):
    source_file = run_dir / "CURRENT_SOURCE.json"
    source_snapshot = source_file.read_bytes()
    source = json.loads(source_snapshot)
    source_run_id = source["source_run_id"]
    with (run_dir / "common_targets.csv").open("rb") as targets:
        if file_digest(targets, "sha256").hexdigest() != source["source_files_sha256"]["common_targets.csv"]:
            raise ValueError("common_targets.csv checksum differs from CURRENT_SOURCE.json")
    features = read_json(run_dir / "feature_schema.json")["features"]
    labels = read_json(run_dir / "label_mapping.json")["label_to_id"]
    labels_by_id = {label_id: label for label, label_id in labels.items()}
    with (run_dir / "reports" / "split_support.csv").open(encoding="utf-8-sig", newline="") as source:
        expected = Counter({
            (row["split"], row["label"]): int(row["rows"]) for row in csv.DictReader(source)
        })

    output_dir.mkdir(parents=True, exist_ok=True)
    lock = output_dir / f".{dataset}_csv.lock"
    lock.touch(exist_ok=False)
    try:
        with TemporaryDirectory(prefix=f".{dataset}_csv-", dir=output_dir) as temporary:
            staging = Path(temporary)
            summary = staging / f"{dataset}_split_summary.csv"
            counts = write_flows(run_dir, staging, features, labels_by_id, source_run_id)
            if counts != expected:
                raise ValueError("Row counts differ from reports/split_support.csv")

            with summary.open("w", encoding="utf-8-sig", newline="") as output:
                writer = csv.writer(output)
                writer.writerow(["dataset", "source_run_id", "split", "label_id", "label", "rows", "percent_of_split"])
                for split in SPLIT_FILES:
                    total = sum(counts[split, label] for label in labels)
                    for label_id, label in sorted(labels_by_id.items()):
                        rows = counts[split, label]
                        percent = f"{100 * rows / total:.4f}" if total else ""
                        writer.writerow([dataset, source_run_id, split, label_id, label, rows, percent])

            if source_file.read_bytes() != source_snapshot:
                raise ValueError("Current changed during export. Run the script again.")
            split_dir = output_dir / dataset
            split_dir.mkdir(exist_ok=True)
            for filename in SPLIT_FILES.values():
                (staging / filename).replace(split_dir / filename)
            summary.replace(output_dir / summary.name)
    finally:
        lock.unlink()
    return counts.total()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", choices=("all", *DATASETS), default="all",
                        help="Current dataset to export. Default: all.")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data" / "report_csv",
                        help="Parent of the dataset folders. Default: data/report_csv.")
    args = parser.parse_args()
    datasets = DATASETS if args.dataset == "all" else (args.dataset,)
    output_dir = args.output_dir.resolve()
    for dataset in datasets:
        run_dir = ROOT / "data" / "processed" / dataset / "current"
        try:
            rows = export_dataset(dataset, run_dir, output_dir)
        except (OSError, ValueError) as error:
            parser.exit(1, f"{dataset}: {error}\n")
        print(f"{dataset}: exported {rows:,} flows to {output_dir / dataset}", flush=True)


if __name__ == "__main__":
    main()
