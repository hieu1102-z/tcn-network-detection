"""Inspect the preprocessed train/validation/test files.

Examples (run from the project root)::

    python src/show_processed.py
    python src/show_processed.py --split train --head 3
    python src/show_processed.py --data-dir data/processed --split all

The script reads CSV files so the displayed values are easy to inspect. The
NPZ files produced by the preprocessing pipeline are also checked when they
exist.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


DEFAULT_DATA_DIR = Path("data/processed_test")
DEFAULT_FIGURE_DIR = Path("reports/figures")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--split",
        choices=("train", "validation", "test", "all"),
        default="all",
        help="Processed split to inspect (default: all).",
    )
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--head", type=int, default=5, help="Rows to print (default: 5).")
    parser.add_argument(
        "--chunksize",
        type=int,
        default=25_000,
        help="Rows read per chunk (default: 25000).",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Optional maximum number of rows to inspect.",
    )
    parser.add_argument(
        "--stats-rows",
        type=int,
        default=10_000,
        help="Maximum rows used for descriptive statistics.",
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="Open the label chart in a GUI window after saving it.",
    )
    parser.add_argument(
        "--no-stats",
        action="store_true",
        help="Skip the descriptive statistics table.",
    )
    return parser.parse_args()


def inspect_split(
    name: str,
    data_dir: Path,
    head: int,
    show_stats: bool,
    chunksize: int,
    limit: int | None,
    stats_rows: int,
) -> pd.DataFrame:
    csv_path = data_dir / f"{name}.csv"
    npz_path = data_dir / f"{name}.npz"
    if not csv_path.exists():
        raise FileNotFoundError(f"Missing processed file: {csv_path}")

    if chunksize <= 0 or stats_rows <= 0:
        raise ValueError("--chunksize và --stats-rows phải lớn hơn 0.")

    head_frames: list[pd.DataFrame] = []
    stats_frames: list[pd.DataFrame] = []
    label_counts = pd.Series(dtype="int64")
    total_rows = 0
    missing_values = 0
    infinite_values = 0
    dtypes: pd.Series | None = None

    reader = pd.read_csv(csv_path, chunksize=chunksize, nrows=limit, low_memory=False)
    for chunk in reader:
        if dtypes is None:
            dtypes = chunk.dtypes
        if sum(len(frame) for frame in head_frames) < head:
            remaining = head - sum(len(frame) for frame in head_frames)
            head_frames.append(chunk.head(remaining))
        if sum(len(frame) for frame in stats_frames) < stats_rows:
            remaining = stats_rows - sum(len(frame) for frame in stats_frames)
            stats_frames.append(chunk.head(remaining))

        total_rows += len(chunk)
        missing_values += int(chunk.isna().sum().sum())
        numeric_chunk = chunk.select_dtypes(include="number")
        infinite_values += int((~np.isfinite(numeric_chunk.to_numpy())).sum())
        if "label_id" in chunk.columns:
            label_counts = label_counts.add(chunk["label_id"].value_counts(), fill_value=0)

    if dtypes is None:
        raise ValueError(f"Processed file is empty: {csv_path}")
    frame = pd.concat(head_frames, ignore_index=True)
    stats_frame = pd.concat(stats_frames, ignore_index=True)
    print(f"\n{'=' * 72}\nSPLIT: {name.upper()}")
    print(f"CSV: {csv_path}")
    print(f"Shape: {total_rows:,} rows x {len(frame.columns):,} columns")
    print(f"Columns ({len(frame.columns)}): {frame.columns.tolist()}")
    print("\nFirst rows:")
    print(frame.head(max(head, 0)).to_string(index=False))

    print("\nData types:")
    print(dtypes.value_counts().to_string())

    if "label_id" in frame.columns:
        print("\nLabel distribution:")
        counts = label_counts.sort_index().astype(int)
        percentages = (counts / total_rows * 100).round(2)
        print(pd.DataFrame({"count": counts, "percent": percentages}).to_string())

    numeric = stats_frame.select_dtypes(include="number")
    print(f"\nMissing values: {missing_values:,}")
    print(f"Infinite values: {infinite_values:,}")
    print("Duplicate rows: not calculated in streaming mode")

    if show_stats:
        print("\nDescriptive statistics (first 15 numeric columns):")
        print(numeric.iloc[:, :15].describe().T.to_string())

    if npz_path.exists():
        arrays = np.load(npz_path)
        print(f"\nNPZ arrays: X={arrays['X'].shape}, y={arrays['y'].shape}")
        print(f"NPZ finite values: {bool(np.isfinite(arrays['X']).all())}")

    return pd.DataFrame(
        {"label_id": label_counts.index, "count": label_counts.astype(int).to_numpy()}
    )


def save_label_plot(frames: dict[str, pd.DataFrame], figure_dir: Path, show: bool) -> None:
    figure_dir.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, len(frames), figsize=(6 * len(frames), 4), squeeze=False)
    for axis, (name, frame) in zip(axes[0], frames.items()):
        if "label_id" not in frame:
            axis.set_visible(False)
            continue
        if "count" in frame.columns:
            frame.set_index("label_id")["count"].sort_index().plot(kind="bar", ax=axis)
        else:
            frame["label_id"].value_counts().sort_index().plot(kind="bar", ax=axis)
        axis.set_title(f"{name} labels")
        axis.set_xlabel("label_id")
        axis.set_ylabel("rows")
        axis.tick_params(axis="x", rotation=0)

    fig.tight_layout()
    path = figure_dir / "processed_label_distribution.png"
    fig.savefig(path, dpi=150)
    print(f"\nSaved chart: {path}")
    if show:
        plt.show()
    plt.close(fig)


def main() -> None:
    args = parse_args()
    names = ("train", "validation", "test") if args.split == "all" else (args.split,)
    frames = {
        name: inspect_split(
            name,
            args.data_dir,
            args.head,
            not args.no_stats,
            args.chunksize,
            args.limit,
            args.stats_rows,
        )
        for name in names
    }
    save_label_plot(frames, DEFAULT_FIGURE_DIR, args.show)


if __name__ == "__main__":
    main()
