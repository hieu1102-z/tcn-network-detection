"""Preprocess raw network-flow CSVs with EDA-based cleaning and group splits."""

from __future__ import annotations

import argparse
import math
from pathlib import Path
import sys

if __package__:
    from .preprocessing import get_dataset, run
else:
    # Keep pickle module names identical for direct CLI and python -m usage.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from src.preprocessing import get_dataset, run


def train_budget(value):
    if value == "all":
        return "all"
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("Use a positive integer or all.")
    if number <= 0:
        raise argparse.ArgumentTypeError("Use a positive integer or all.")
    return number


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", required=True, choices=("cicddos2019", "cicids2017"))
    parser.add_argument("--mode", choices=("tabular", "flow-sequence", "benchmark-200k"), default="tabular")
    parser.add_argument("--config", type=Path, help="Required JSON contract for benchmark-200k.")
    parser.add_argument("--pilot", action="store_true", help="Debug benchmark-200k with relaxed evidence/class coverage; offline full runs may use documented provisional features without this flag.")
    parser.add_argument("--scratch-dir", type=Path, help="benchmark-200k: parent for a unique temporary compact index.")
    parser.add_argument("--keep-scratch", action="store_true", help="Retain this run's scratch index for debugging (including failures).")
    parser.add_argument("--estimate-only", action="store_true", help="benchmark-200k: write disk preflight without hashing/scanning raw.")
    parser.add_argument("--total-samples", type=int, default=200_000,
                        help="Flow-sequence target-window budget across all three splits, per dataset.")
    parser.add_argument("--sequence-length", type=int, default=32)
    parser.add_argument("--selection-block-windows", type=int, default=128,
                        help="Maximum consecutive target windows in one selection block.")
    parser.add_argument("--selection-bin-seconds", type=int, default=300,
                        help="Time strata used to distribute windows across each host timeline.")
    parser.add_argument("--session-gap-seconds", type=float,
                        help="Required fixed session gap for flow-sequence; record before model selection.")
    parser.add_argument("--horizon-seconds", type=float,
                        help="Required maximum window span; also used for split embargo.")
    parser.add_argument("--allow-missing-classes", action="store_true",
                        help="Allow incomplete class coverage for flow-sequence pilots only.")
    parser.add_argument("--input", type=Path, help="Process one CSV instead of the dataset directory.")
    parser.add_argument("--data-dir", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--all-rows", action="store_true")
    parser.add_argument("--nrows", type=int, default=100_000, help="Pilot limit per file; ignored with --all-rows.")
    parser.add_argument("--chunk", dest="chunksize", type=int, default=25_000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--train-budget", type=train_budget, default=50_000, help="Positive soft row budget, or all to use the entire training split.")
    parser.add_argument("--ratios", nargs=3, type=float, default=(0.70, 0.15, 0.15), metavar=("TRAIN", "VALIDATION", "TEST"))
    parser.add_argument("--rare-class-policy", choices=("error", "train-only"), default="error")
    parser.add_argument("--min-free-gib", type=float, default=1.0, help="Output-drive free-space reserve.")
    parser.add_argument("--max-fit-gib", type=float, default=1.0, help="Conservative matrix allocation limit before fitting.")
    parser.add_argument("--max-rows-per-class", type=int, help="Select a fixed benchmark from valid raw rows before grouping; requires --all-rows.")
    parser.add_argument("--benchmark-dir", type=Path, help="Reuse a completed benchmark without reading raw CSVs again.")
    args = parser.parse_args(argv)
    if args.mode == "benchmark-200k":
        if args.config is None:
            parser.error("benchmark-200k requires --config.")
        if args.benchmark_dir or args.max_rows_per_class is not None:
            parser.error("benchmark-200k requires continuous raw CSVs, not a row-sampled cache.")
        if args.total_samples <= 0:
            parser.error("--total-samples must be positive.")
        if args.allow_missing_classes:
            parser.error("Use --pilot for benchmark-200k; --allow-missing-classes is a legacy option.")
        if not args.all_rows and not args.pilot and not args.estimate_only:
            parser.error("Final benchmark requires --all-rows; use --pilot for file heads.")
    elif args.scratch_dir or args.keep_scratch or args.estimate_only:
        parser.error("--scratch-dir/--keep-scratch/--estimate-only require benchmark-200k.")
    if args.mode == "flow-sequence":
        if args.benchmark_dir or args.max_rows_per_class is not None:
            parser.error("Flow sequences must use raw continuous flow data, not row-sampled benchmarks.")
        if args.total_samples <= 0 or args.sequence_length < 2:
            parser.error("Use positive --total-samples and --sequence-length >= 2.")
        if args.selection_block_windows <= 0 or args.selection_bin_seconds <= 0:
            parser.error("Selection block size and time bin must be positive.")
        if any(x is None or not math.isfinite(x) or x <= 0 for x in
               (args.session_gap_seconds, args.horizon_seconds)):
            parser.error("Flow sequences require explicit positive --session-gap-seconds and --horizon-seconds.")
    if args.chunksize <= 0 or args.nrows <= 0:
        parser.error("--chunk and --nrows must be positive.")
    if args.input and args.data_dir:
        parser.error("Use --input or directory mode, not both.")
    if args.max_rows_per_class is not None and (args.max_rows_per_class <= 0 or not args.all_rows):
        parser.error("--max-rows-per-class must be positive and requires --all-rows.")
    if args.benchmark_dir and (args.input or args.data_dir or args.max_rows_per_class is not None or args.all_rows):
        parser.error("--benchmark-dir cannot be combined with raw input or sampling flags.")
    if not math.isfinite(args.min_free_gib) or args.min_free_gib < 0:
        parser.error("--train-budget must be positive; --min-free-gib must be finite and nonnegative.")
    if not math.isfinite(args.max_fit_gib) or args.max_fit_gib <= 0:
        parser.error("--max-fit-gib must be finite and positive.")
    if any(not math.isfinite(value) or value <= 0 for value in args.ratios) or not math.isclose(sum(args.ratios), 1, abs_tol=1e-9):
        parser.error("Three positive --ratios must sum to 1.")
    return args


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    if args.mode == "benchmark-200k":
        from src.preprocessing.benchmark_200k import run as run_benchmark
        output = run_benchmark(args, get_dataset(args.dataset))
    elif args.mode == "flow-sequence":
        from src.preprocessing.flow_sequence import run as run_flow_sequence
        output = run_flow_sequence(args, get_dataset(args.dataset))
    else:
        output = run(args, get_dataset(args.dataset))
    print(f"Saved preprocessing run: {output}", flush=True)


if __name__ == "__main__":
    main()
