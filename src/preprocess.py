"""Preprocess one or all network-flow CSV files for the TCN project.

Each raw CSV may have a different set of columns.  This pipeline builds a
shared numeric schema, fills columns that are absent from a file with NaN,
and canonicalizes labels as follows:

* ``BENIGN`` remains ``BENIGN``;
* every other label becomes the CSV file stem, e.g. ``DrDoS_MSSQL``.

The all-files mode is streaming and does not load the complete raw dataset in
memory.  It writes processed CSV splits incrementally.
"""

from __future__ import annotations

import argparse
import json
import pickle
import sys
from pathlib import Path
from typing import Any, Iterable

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler


DEFAULT_INPUT_DIR = Path("data/raw")
DEFAULT_INPUT = DEFAULT_INPUT_DIR / "DrDoS_DNS.csv"
DEFAULT_OUTPUT = Path("data/processed")
DEFAULT_NROWS = 100_000
DEFAULT_CHUNKSIZE = 25_000
DEFAULT_SAMPLE_ROWS = 10_000
RANDOM_STATE = 42
EXCLUDED_COLUMNS = {
    "unnamed: 0",
    "flow id",
    "source ip",
    "destination ip",
    "timestamp",
    "simillarhttp",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--input-dir", type=Path, default=DEFAULT_INPUT_DIR)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument(
        "--all-files",
        action="store_true",
        help="Process every CSV file in --input-dir.",
    )
    parser.add_argument(
        "--all-rows",
        action="store_true",
        help="Read every row from each selected file.",
    )
    parser.add_argument(
        "--nrows",
        type=int,
        default=DEFAULT_NROWS,
        help="Rows per file when --all-rows is not used.",
    )
    parser.add_argument("--chunksize", type=int, default=DEFAULT_CHUNKSIZE)
    parser.add_argument(
        "--sample-rows",
        type=int,
        default=DEFAULT_SAMPLE_ROWS,
        help="Rows per file used to learn imputation/scaling parameters.",
    )
    return parser.parse_args()


def find_label_column(columns: Iterable[str]) -> str:
    candidates = [
        column
        for column in columns
        if column.strip().lower() in {"label", "class", "attack"}
    ]
    if not candidates:
        raise ValueError("Không tìm thấy cột nhãn (Label/Class/Attack).")
    return candidates[0]


def selected_files(args: argparse.Namespace) -> list[Path]:
    if args.all_files:
        files = sorted(args.input_dir.glob("*.csv"))
    else:
        files = [args.input]
    if not files:
        raise FileNotFoundError(f"Không tìm thấy file CSV trong: {args.input_dir}")
    missing = [path for path in files if not path.exists()]
    if missing:
        raise FileNotFoundError(f"Không tìm thấy dữ liệu: {missing[0]}")
    return files


def row_limit(args: argparse.Namespace) -> int | None:
    return None if args.all_rows else args.nrows


def read_header(path: Path) -> list[str]:
    header = pd.read_csv(path, nrows=0, low_memory=False)
    return header.columns.str.strip().tolist()


def canonical_labels(frame: pd.DataFrame, label_column: str, file_stem: str) -> pd.Series:
    source = frame[label_column].astype("string").str.strip()
    return source.where(source.str.upper().eq("BENIGN"), file_stem).astype(str)


def make_feature_schema(files: list[Path], args: argparse.Namespace) -> tuple[list[str], list[str]]:
    all_columns: list[str] = []
    numeric_columns: set[str] = set()
    label_columns: set[str] = set()
    limit = row_limit(args)

    for file_index, path in enumerate(files, start=1):
        print(
            f"[1/3] Scanning schema {file_index}/{len(files)}: {path.name}",
            flush=True,
        )
        columns = read_header(path)
        all_columns.extend(column for column in columns if column not in all_columns)
        label_column = find_label_column(columns)
        label_columns.add(label_column)
        sample = pd.read_csv(path, nrows=min(args.sample_rows, limit) if limit else args.sample_rows, low_memory=False)
        sample.columns = sample.columns.str.strip()
        candidates = [
            column
            for column in sample.columns
            if column != label_column and column.strip().lower() not in EXCLUDED_COLUMNS
        ]
        numeric = sample[candidates].apply(pd.to_numeric, errors="coerce")
        numeric = numeric.replace([np.inf, -np.inf], np.nan)
        numeric_columns.update(column for column in candidates if numeric[column].notna().any())

    if len(label_columns) != 1:
        raise ValueError(f"Các file có tên cột nhãn không thống nhất: {sorted(label_columns)}")

    feature_columns = [column for column in all_columns if column in numeric_columns]
    excluded = [column for column in all_columns if column not in feature_columns and column not in label_columns]
    if not feature_columns:
        raise ValueError("Không tìm thấy đặc trưng số dùng được trong các file CSV.")
    print(
        f"[1/3] Schema ready: {len(feature_columns)} numeric features, "
        f"{len(excluded)} excluded columns",
        flush=True,
    )
    return feature_columns, excluded


def split_ids(row_ids: np.ndarray) -> np.ndarray:
    """Assign rows deterministically to train/validation/test."""
    values = (row_ids.astype(np.uint64) * np.uint64(1_664_525) + np.uint64(RANDOM_STATE + 1))
    values = (values ^ (values >> np.uint64(16))) * np.uint64(1_013_904_223)
    uniform = (values % np.uint64(1_000_000)) / 1_000_000
    return np.where(uniform < 0.70, "train", np.where(uniform < 0.85, "validation", "test"))


def prepare_features(frame: pd.DataFrame, feature_columns: list[str]) -> pd.DataFrame:
    numeric = frame.reindex(columns=feature_columns)
    numeric = numeric.apply(pd.to_numeric, errors="coerce")
    return numeric.replace([np.inf, -np.inf], np.nan)


def collect_training_sample(
    files: list[Path],
    feature_columns: list[str],
    args: argparse.Namespace,
) -> pd.DataFrame:
    samples: list[pd.DataFrame] = []
    row_offset = 0
    limit = row_limit(args)
    for file_index, path in enumerate(files, start=1):
        print(
            f"[2/3] Reading training sample {file_index}/{len(files)}: {path.name}",
            flush=True,
        )
        sample_limit = min(args.sample_rows, limit) if limit else args.sample_rows
        frame = pd.read_csv(path, nrows=sample_limit, low_memory=False)
        frame.columns = frame.columns.str.strip()
        row_ids = np.arange(row_offset, row_offset + len(frame), dtype=np.uint64)
        train_mask = split_ids(row_ids) == "train"
        samples.append(prepare_features(frame.loc[train_mask], feature_columns))
        row_offset += len(frame)
    result = pd.concat(samples, ignore_index=True)
    print(f"[2/3] Training sample ready: {len(result):,} rows", flush=True)
    return result


def class_weights(counts: dict[str, int]) -> dict[str, float]:
    total = sum(counts.values())
    active = [count for count in counts.values() if count > 0]
    n_classes = len(active)
    return {
        label: float(total / (n_classes * count))
        for label, count in counts.items()
        if count > 0
    }


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    args = parse_args()
    if args.chunksize <= 0 or args.sample_rows <= 0:
        raise ValueError("--chunksize và --sample-rows phải lớn hơn 0.")

    files = selected_files(args)
    print(f"Found {len(files)} input file(s).", flush=True)
    print(f"Output directory: {args.output}", flush=True)
    args.output.mkdir(parents=True, exist_ok=True)
    feature_columns, excluded_columns = make_feature_schema(files, args)
    training_sample = collect_training_sample(files, feature_columns, args)

    imputer = SimpleImputer(strategy="median", keep_empty_features=True)
    scaler = StandardScaler()
    print("[2/3] Fitting imputer and scaler on the training sample...", flush=True)
    imputer.fit(training_sample)
    scaler.fit(imputer.transform(training_sample))
    print("[2/3] Imputer and scaler ready.", flush=True)

    label_names = ["BENIGN", *[path.stem for path in files]]
    label_names = list(dict.fromkeys(label_names))
    label_to_id = {label: index for index, label in enumerate(label_names)}
    split_paths = {
        name: args.output / f"{name}.csv"
        for name in ("train", "validation", "test")
    }
    for path in split_paths.values():
        path.unlink(missing_ok=True)

    split_counts = {name: 0 for name in split_paths}
    label_counts_train = {label: 0 for label in label_names}
    rows_by_file: dict[str, int] = {}
    row_offset = 0
    limit = row_limit(args)
    first_write = {name: True for name in split_paths}

    print("[3/3] Transforming files and writing split CSVs...", flush=True)
    for file_index, path in enumerate(files, start=1):
        rows_in_file = 0
        chunk_count = 0
        print(
            f"[3/3] File {file_index}/{len(files)} started: {path.name}",
            flush=True,
        )
        reader = pd.read_csv(path, chunksize=args.chunksize, nrows=limit, low_memory=False)
        for chunk in reader:
            chunk_count += 1
            chunk.columns = chunk.columns.str.strip()
            row_ids = np.arange(row_offset, row_offset + len(chunk), dtype=np.uint64)
            assignments = split_ids(row_ids)
            labels = canonical_labels(chunk, find_label_column(chunk.columns), path.stem)
            transformed = scaler.transform(imputer.transform(prepare_features(chunk, feature_columns)))
            transformed = pd.DataFrame(transformed.astype(np.float32), columns=feature_columns)
            transformed["label"] = labels.to_numpy()
            transformed["label_id"] = labels.map(label_to_id).astype(np.int64).to_numpy()

            for split_name, split_frame in transformed.groupby(assignments, sort=False):
                split_frame.to_csv(
                    split_paths[split_name],
                    mode="w" if first_write[split_name] else "a",
                    header=first_write[split_name],
                    index=False,
                )
                first_write[split_name] = False
                split_counts[split_name] += len(split_frame)
                if split_name == "train":
                    counts = split_frame["label"].value_counts()
                    for label, count in counts.items():
                        label_counts_train[label] += int(count)

            row_offset += len(chunk)
            rows_in_file += len(chunk)
            print(
                f"[3/3]   {path.name}: chunk {chunk_count}, "
                f"{rows_in_file:,} rows in file, total {row_offset:,} rows",
                flush=True,
            )
        rows_by_file[path.name] = rows_in_file
        print(
            f"[3/3] File {file_index}/{len(files)} completed: "
            f"{path.name} ({rows_in_file:,} rows)",
            flush=True,
        )

    artifacts: dict[str, Any] = {
        "imputer": imputer,
        "scaler": scaler,
        "feature_columns": feature_columns,
        "excluded_columns": excluded_columns,
        "label_to_id": label_to_id,
        "input_files": [str(path) for path in files],
        "label_rule": "BENIGN is kept; every other source label becomes the CSV stem",
    }
    with (args.output / "preprocessing_artifacts.pkl").open("wb") as file:
        pickle.dump(artifacts, file)

    metadata = {
        "input_files": [str(path) for path in files],
        "rows_by_file": rows_by_file,
        "total_rows": sum(rows_by_file.values()),
        "features": len(feature_columns),
        "feature_columns": feature_columns,
        "excluded_columns": excluded_columns,
        "classes": label_names,
        "label_to_id": label_to_id,
        "splits": split_counts,
        "class_counts_train": label_counts_train,
        "class_weights_train": class_weights(label_counts_train),
        "sample_rows_per_file": args.sample_rows,
        "chunksize": args.chunksize,
        "split_strategy": "deterministic 70/15/15 row split; sequence grouping must be defined before TCN training",
    }
    (args.output / "preprocessing_metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("[3/3] Saved preprocessing artifacts and metadata.", flush=True)
    print(json.dumps(metadata, ensure_ascii=False, indent=2))
    print(f"Saved processed splits to: {args.output}")


if __name__ == "__main__":
    main()
