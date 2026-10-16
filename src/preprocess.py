"""Preprocess CIC-DDoS2019 flow data for the TCN project.

The default run processes the same 100,000-row sample used by stage 1.  Use
``--all`` only when there is enough disk space and memory for the complete
CSV file.

The script deliberately fits every learned transformation on the training
split only.  This prevents validation/test information from leaking into the
model inputs.
"""

from __future__ import annotations

import argparse
import json
import pickle
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler


DEFAULT_INPUT = Path("data/raw/DrDoS_DNS.csv")
DEFAULT_OUTPUT = Path("data/processed")
DEFAULT_NROWS = 100_000
RANDOM_STATE = 42


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument(
        "--nrows",
        type=int,
        default=DEFAULT_NROWS,
        help="Number of rows to read; ignored when --all is used.",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Read the complete input CSV instead of the stage-1 sample.",
    )
    return parser.parse_args()


def find_label_column(columns: pd.Index) -> str:
    candidates = {
        column for column in columns if column.strip().lower() in {"label", "class", "attack"}
    }
    if not candidates:
        raise ValueError("Không tìm thấy cột nhãn (Label/Class/Attack).")
    return sorted(candidates)[0]


def select_feature_columns(df: pd.DataFrame, label_column: str) -> tuple[list[str], list[str]]:
    """Return numeric model features and columns intentionally excluded."""
    excluded: list[str] = []
    for column in df.columns:
        normalized = column.strip().lower()
        if column == label_column:
            continue
        if (
            normalized == "unnamed: 0"
            or normalized in {"flow id", "source ip", "destination ip", "timestamp", "simillarhttp"}
        ):
            excluded.append(column)

    candidates = [column for column in df.columns if column not in excluded and column != label_column]
    numeric = df[candidates].apply(pd.to_numeric, errors="coerce")
    feature_columns = numeric.columns[numeric.notna().any()].tolist()
    excluded.extend(column for column in candidates if column not in feature_columns)
    if not feature_columns:
        raise ValueError("Không còn đặc trưng số nào sau khi loại cột không phù hợp.")
    return feature_columns, excluded


def class_weights(y: np.ndarray, classes: np.ndarray) -> dict[str, float]:
    counts = np.bincount(y, minlength=len(classes))
    total = len(y)
    n_classes = len(classes)
    return {
        str(label): float(total / (n_classes * count))
        for label, count in zip(classes, counts)
        if count > 0
    }


def write_split(
    name: str,
    indices: np.ndarray,
    x: np.ndarray,
    y: np.ndarray,
    output_dir: Path,
    feature_columns: list[str],
) -> None:
    np.savez_compressed(output_dir / f"{name}.npz", X=x[indices], y=y[indices])
    split_frame = pd.DataFrame(x[indices], columns=feature_columns)
    split_frame["label_id"] = y[indices]
    split_frame.to_csv(output_dir / f"{name}.csv", index=False)


def main() -> None:
    args = parse_args()
    if not args.input.exists():
        raise FileNotFoundError(f"Không tìm thấy dữ liệu: {args.input}")

    args.output.mkdir(parents=True, exist_ok=True)
    nrows: int | None = None if args.all else args.nrows
    df = pd.read_csv(args.input, nrows=nrows, low_memory=False)
    df.columns = df.columns.str.strip()

    label_column = find_label_column(df.columns)
    df[label_column] = df[label_column].astype("string").str.strip()
    df = df.dropna(subset=[label_column]).drop_duplicates().reset_index(drop=True)

    feature_columns, excluded_columns = select_feature_columns(df, label_column)
    features = df[feature_columns].apply(pd.to_numeric, errors="coerce")
    features = features.replace([np.inf, -np.inf], np.nan)
    labels = df[label_column].astype(str)

    indices = np.arange(len(df))
    train_indices, temp_indices = train_test_split(
        indices,
        test_size=0.30,
        random_state=RANDOM_STATE,
        stratify=labels,
    )
    val_indices, test_indices = train_test_split(
        temp_indices,
        test_size=0.50,
        random_state=RANDOM_STATE,
        stratify=labels.iloc[temp_indices],
    )

    imputer = SimpleImputer(strategy="median")
    scaler = StandardScaler()
    x_train = scaler.fit_transform(imputer.fit_transform(features.iloc[train_indices]))
    x_val = scaler.transform(imputer.transform(features.iloc[val_indices]))
    x_test = scaler.transform(imputer.transform(features.iloc[test_indices]))

    encoder = LabelEncoder()
    encoder.fit(labels)
    y = encoder.transform(labels)
    x_all = np.empty((len(df), len(feature_columns)), dtype=np.float32)
    x_all[train_indices] = x_train.astype(np.float32)
    x_all[val_indices] = x_val.astype(np.float32)
    x_all[test_indices] = x_test.astype(np.float32)

    write_split("train", train_indices, x_all, y, args.output, feature_columns)
    write_split("validation", val_indices, x_all, y, args.output, feature_columns)
    write_split("test", test_indices, x_all, y, args.output, feature_columns)

    artifacts: dict[str, Any] = {
        "imputer": imputer,
        "scaler": scaler,
        "label_encoder": encoder,
        "feature_columns": feature_columns,
        "excluded_columns": excluded_columns,
        "label_column": label_column,
    }
    with (args.output / "preprocessing_artifacts.pkl").open("wb") as file:
        pickle.dump(artifacts, file)

    weights = class_weights(y[train_indices], encoder.classes_)
    metadata = {
        "input": str(args.input),
        "rows_read": len(df),
        "features": len(feature_columns),
        "label_column": label_column,
        "classes": encoder.classes_.tolist(),
        "excluded_columns": excluded_columns,
        "missing_before_imputation": int(features.isna().sum().sum()),
        "splits": {
            "train": len(train_indices),
            "validation": len(val_indices),
            "test": len(test_indices),
        },
        "class_counts_train": {
            str(label): int((y[train_indices] == class_id).sum())
            for class_id, label in enumerate(encoder.classes_)
        },
        "class_weights_train": weights,
        "random_state": RANDOM_STATE,
        "split_strategy": "stratified row split; sequence grouping must be defined before TCN training",
    }
    (args.output / "preprocessing_metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print(json.dumps(metadata, ensure_ascii=False, indent=2))
    print(f"Saved preprocessed data to: {args.output}")


if __name__ == "__main__":
    main()
