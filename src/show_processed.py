"""Inspect feature shards and labels from a completed preprocessing run."""

from __future__ import annotations

import argparse
from collections import Counter
from contextlib import closing
import json
from pathlib import Path
import sys

import pandas as pd

if __package__:
    from .preprocessing import iter_processed_batches
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from src.preprocessing import iter_processed_batches


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, required=True, help="Completed preprocessing run directory.")
    parser.add_argument("--split", choices=("all", "train", "validation", "test"), default="all")
    parser.add_argument("--head", type=int, default=5)
    parser.add_argument("--batch-size", type=int, default=4096)
    parser.add_argument("--limit", type=int, help="Maximum rows inspected per split.")
    parser.add_argument("--scaled", action="store_true")
    args = parser.parse_args(argv)
    if args.head < 0 or args.batch_size <= 0 or (args.limit is not None and args.limit <= 0):
        parser.error("--head must be nonnegative; --batch-size and --limit must be positive.")
    schema = json.loads((args.data_dir / "feature_schema.json").read_text(encoding="utf-8"))
    for split in ("train", "validation", "test") if args.split == "all" else (args.split,):
        counts, rows, preview = Counter(), 0, []
        with closing(iter_processed_batches(args.data_dir, split, args.batch_size, args.scaled)) as batches:
            for features, metadata in batches:
                size = min(len(features), args.limit - rows) if args.limit is not None else len(features)
                metadata = metadata.iloc[:size]
                counts.update(metadata["label"])
                if rows < args.head:
                    take = min(size, args.head - rows)
                    sample = pd.DataFrame(features[:take], columns=schema["features"])
                    sample["row_id"] = metadata.row_id.iloc[:take].to_numpy()
                    sample["label"] = metadata.label.iloc[:take].to_numpy()
                    preview.append(sample)
                rows += size
                if args.limit is not None and rows >= args.limit:
                    break
        print(f"Split: {split}\nRows inspected: {rows:,}\nFeatures: {len(schema['features'])}")
        print(f"Label counts: {dict(sorted(counts.items()))}")
        if preview:
            print(pd.concat(preview, ignore_index=True).to_string(index=False))


if __name__ == "__main__":
    main()
