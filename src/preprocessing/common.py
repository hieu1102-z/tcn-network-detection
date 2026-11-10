"""Dataset contracts, raw CSV readers, identity and label utilities."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path

import pandas as pd

SPLITS = ("train", "validation", "test")


@dataclass(frozen=True)
class DatasetSpec:
    name: str
    labels: tuple[str, ...]
    label_mapping: dict[str, str]
    metadata_columns: tuple[str, ...]
    encoding: str = "utf-8-sig"
    excluded_columns: tuple[str, ...] = (
        "Inbound", "SimillarHTTP",
        "Init_Win_bytes_forward", "Init_Win_bytes_backward", "min_seg_size_forward",
        "Fwd Header Length", "Fwd Header Length.1", "Bwd Header Length",
    )


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, default=str), encoding="utf-8")


def source_hash(path: Path) -> str:
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def normalize_header(columns) -> list[str]:
    names = [str(column).strip() for column in columns]
    if len(set(names)) != len(names):
        raise ValueError("Header columns collide after stripping whitespace.")
    return names


def find_label_column(columns) -> str:
    matches = [name for name in columns if name.casefold() in {"label", "class", "attack"}]
    if len(matches) != 1:
        raise ValueError(f"Expected one Label/Class/Attack column, found: {matches}")
    return matches[0]


def canonical_labels(raw: pd.Series, spec: DatasetSpec) -> pd.Series:
    cleaned = raw.astype("string").str.strip()
    labels = cleaned.map(spec.label_mapping)
    if labels.isna().any():
        unknown = cleaned[labels.isna()].value_counts(dropna=False).to_dict()
        raise ValueError(f"{spec.name}: missing or unknown labels: {unknown}")
    return labels


def iter_chunks(path: Path, spec: DatasetSpec, args: argparse.Namespace, digest: str):
    offset = 0
    with pd.read_csv(path, encoding=spec.encoding, dtype="string", keep_default_na=False,
                     chunksize=args.chunksize, nrows=None if args.all_rows else args.nrows) as reader:
        for frame in reader:
            frame.columns = normalize_header(frame.columns)
            frame = frame.reset_index(drop=True)
            ids = pd.Series([f"{digest}:{index}" for index in range(offset, offset + len(frame))])
            yield frame, ids, offset
            offset += len(frame)


def class_weights(counts: dict[str, int]) -> dict[str, float]:
    active = {label: count for label, count in counts.items() if count > 0}
    return {label: sum(active.values()) / (len(active) * count) for label, count in active.items()}
