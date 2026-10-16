"""Inspect the preprocessed train/validation/test files.

Examples (run from the project root)::

    python src/show_processed.py --split train
    python src/show_processed.py --split all --head 3
    python src/show_processed.py --split train --show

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


DEFAULT_DATA_DIR = Path("data/processed")
DEFAULT_FIGURE_DIR = Path("reports/figures")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--split",
        choices=("train", "validation", "test", "all"),
        default="train",
        help="Processed split to inspect (default: train).",
    )
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--head", type=int, default=5, help="Rows to print (default: 5).")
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


def inspect_split(name: str, data_dir: Path, head: int, show_stats: bool) -> pd.DataFrame:
    csv_path = data_dir / f"{name}.csv"
    npz_path = data_dir / f"{name}.npz"
    if not csv_path.exists():
        raise FileNotFoundError(f"Missing processed file: {csv_path}")

    frame = pd.read_csv(csv_path)
    print(f"\n{'=' * 72}\nSPLIT: {name.upper()}")
    print(f"CSV: {csv_path}")
    print(f"Shape: {frame.shape[0]:,} rows x {frame.shape[1]:,} columns")
    print(f"Columns ({len(frame.columns)}): {frame.columns.tolist()}")
    print("\nFirst rows:")
    print(frame.head(max(head, 0)).to_string(index=False))

    print("\nData types:")
    print(frame.dtypes.value_counts().to_string())

    if "label_id" in frame.columns:
        print("\nLabel distribution:")
        counts = frame["label_id"].value_counts().sort_index()
        percentages = (counts / len(frame) * 100).round(2)
        print(pd.DataFrame({"count": counts, "percent": percentages}).to_string())

    numeric = frame.select_dtypes(include="number")
    print(f"\nMissing values: {int(frame.isna().sum().sum())}")
    print(f"Infinite values: {int((~np.isfinite(numeric.to_numpy())).sum())}")
    print(f"Duplicate rows: {int(frame.duplicated().sum())}")

    if show_stats:
        print("\nDescriptive statistics (first 15 numeric columns):")
        print(numeric.iloc[:, :15].describe().T.to_string())

    if npz_path.exists():
        arrays = np.load(npz_path)
        print(f"\nNPZ arrays: X={arrays['X'].shape}, y={arrays['y'].shape}")
        print(f"NPZ finite values: {bool(np.isfinite(arrays['X']).all())}")

    return frame


def save_label_plot(frames: dict[str, pd.DataFrame], figure_dir: Path, show: bool) -> None:
    figure_dir.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, len(frames), figsize=(6 * len(frames), 4), squeeze=False)
    for axis, (name, frame) in zip(axes[0], frames.items()):
        if "label_id" not in frame:
            axis.set_visible(False)
            continue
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
        name: inspect_split(name, args.data_dir, args.head, not args.no_stats)
        for name in names
    }
    save_label_plot(frames, DEFAULT_FIGURE_DIR, args.show)


if __name__ == "__main__":
    main()
