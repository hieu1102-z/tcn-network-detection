"""Read the existing unscaled CSV exports without resplitting or imputing."""

import csv
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


DATASETS = ("cicids2017", "cicddos2019")
SPLIT_FILES = {"train": "train.csv", "validation": "validate.csv", "test": "tests.csv"}


def file_sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def find_project_root(start=None):
    """Accept an explicit root or search upwards from the notebook directory."""
    start = Path(start or Path.cwd()).resolve()
    if start.is_file():
        start = start.parent
    for candidate in (start, *start.parents):
        if (candidate / "src").is_dir() and (candidate / "data").is_dir():
            return candidate
    raise FileNotFoundError("Set PROJECT_ROOT to a directory containing src/ and data/.")


@dataclass
class SplitData:
    frame: pd.DataFrame
    X: pd.DataFrame
    y: np.ndarray
    diagnostics: dict


class BaselineData:
    """Validate export metadata first; read only explicitly requested splits.

    Mapping is dataset-specific, deterministic, and derived from train labels.
    CSV positions are not original raw row IDs. Test content is gated separately.
    """

    def __init__(self, project_root, dataset):
        if dataset not in DATASETS:
            raise ValueError(f"dataset must be one of {DATASETS}")
        self.root = find_project_root(project_root)
        self.dataset = dataset
        self.directory = self.root / "data" / "processed" / dataset
        manifest_path = self.directory / "export_manifest.json"
        raw_manifest = manifest_path.read_bytes()
        self.manifest_hash = hashlib.sha256(raw_manifest).hexdigest()
        self.manifest = json.loads(raw_manifest)
        manifest = self.manifest
        if manifest.get("dataset") != dataset or manifest.get("scaled") is not False:
            raise ValueError("Manifest dataset mismatch or export is not explicitly unscaled.")
        if manifest.get("label_column") != "label":
            raise ValueError("Only label is supported as target.")
        if manifest.get("training_scope") != "all_train":
            raise ValueError("This baseline track requires training_scope=all_train.")
        self.features = manifest["features"]
        if (not self.features or any(not isinstance(f, str) for f in self.features)
                or len(set(self.features)) != len(self.features) or "label" in self.features):
            raise ValueError("Invalid or duplicate manifest features.")
        train_counts = manifest["files"]["train.csv"]["label_counts"]
        self.labels = sorted(train_counts)
        if "BENIGN" not in self.labels or any(c <= 0 for c in train_counts.values()):
            raise ValueError("Train must contain BENIGN and positive support for every mapped class.")
        self.label_mapping = {label: index for index, label in enumerate(self.labels)}
        for split, filename in SPLIT_FILES.items():
            entry = manifest["files"][filename]
            counts = entry["label_counts"]
            if (entry["split"] != split or entry["rows"] <= 0
                    or entry["rows"] != sum(counts.values())
                    or any(count < 0 for count in counts.values())
                    or set(counts) - set(self.labels)):
                raise ValueError(f"Invalid manifest support: {filename}")

    def load_split(self, split, *, run_test=False):
        if split not in SPLIT_FILES:
            raise ValueError(f"Unknown split: {split}")
        if split == "test" and not run_test:
            raise ValueError("Test is locked. Set run_test=True only after validation choices are frozen.")
        path = self.directory / SPLIT_FILES[split]
        entry = self.manifest["files"][path.name]
        if path.stat().st_size != entry["size_bytes"] or file_sha256(path) != entry["sha256"]:
            raise ValueError(f"CSV size/hash does not match manifest: {path.name}")
        # pandas renames duplicate CSV headers; inspect the raw header first.
        with path.open(encoding="utf-8", newline="") as stream:
            columns = next(csv.reader(stream))
        if len(set(columns)) != len(columns):
            raise ValueError(f"Duplicate column names: {path.name}")
        if columns != self.features + ["label"]:
            raise ValueError(f"Column order/schema mismatch: {path.name}")
        frame = pd.read_csv(path, dtype={"label": "string"})
        X = frame[self.features]
        if not all(pd.api.types.is_numeric_dtype(dtype) for dtype in X.dtypes):
            raise ValueError(f"Non-numeric feature: {path.name}")
        values = X.to_numpy(dtype=np.float64)
        if frame.isna().any().any() or not np.isfinite(values).all():
            raise ValueError(f"NaN/inf found: {path.name}; repair the upstream export.")
        counts = {str(label): int(count) for label, count in frame["label"].value_counts().items()}
        expected_counts = {label: count for label, count in entry["label_counts"].items() if count}
        if len(frame) != entry["rows"] or counts != expected_counts:
            raise ValueError(f"Row count/label support mismatch: {path.name}")
        encoded = frame["label"].map(self.label_mapping)
        if encoded.isna().any():
            raise ValueError(f"Unknown target label: {path.name}")
        diagnostics = {
            "split": split, "path": str(path), "shape": list(frame.shape),
            "n_features": len(self.features), "n_classes": len(self.labels),
            "size_bytes": path.stat().st_size, "sha256": entry["sha256"],
            "dtypes": {name: str(dtype) for name, dtype in frame.dtypes.items()},
            "nan_count": 0, "inf_count": 0, "duplicate_columns": [],
            "column_order_matches": True,
        }
        return SplitData(frame, X, encoded.to_numpy(dtype=np.int64), diagnostics)

    def support_table(self, split_data):
        counts = split_data.frame["label"].value_counts().reindex(self.labels, fill_value=0)
        return pd.DataFrame({"count": counts, "ratio": counts / len(split_data.frame)}).rename_axis("label")

    def data_reference(self):
        """Manifest references only; this method never opens tests.csv."""
        return {"dataset": self.dataset, "source_run": self.manifest["source_run"],
                "manifest_path": str(self.directory / "export_manifest.json"),
                "manifest_sha256": self.manifest_hash,
                "source_hashes": self.manifest.get("source_hashes", {}),
                "files": self.manifest["files"], "training_scope": self.manifest["training_scope"]}
