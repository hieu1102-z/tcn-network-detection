"""Atomic artifact writes and inference bundles; no training or epoch resumption."""

from datetime import datetime, timezone
from importlib import metadata
import json
import os
from pathlib import Path
import platform
import sys
import tempfile
from uuid import uuid4

import joblib
import numpy as np
import pandas as pd

# Artifact paths can be validated without importing the CSV loader.
DATASETS = ("cicids2017", "cicddos2019")


def _json_default(value):
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, np.ndarray):
        return value.tolist()
    raise TypeError(f"Cannot serialize {type(value).__name__}")


def _atomic_write(path, writer):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    os.close(descriptor)
    temporary = Path(name)
    try:
        writer(temporary)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)
    return path


def write_json(path, value):
    content = json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False,
                         default=_json_default) + "\n"
    return _atomic_write(path, lambda temporary: temporary.write_text(content, encoding="utf-8"))


def write_csv(path, frame):
    return _atomic_write(path, lambda temporary: frame.to_csv(temporary, index=False))


def environment_info(n_jobs=None):
    packages = {}
    for name in ("numpy", "pandas", "scipy", "scikit-learn", "xgboost", "matplotlib",
                 "seaborn", "joblib", "ipykernel", "jupyter", "tqdm"):
        try:
            packages[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            packages[name] = None
    ram_bytes = None
    if sys.platform == "win32":
        import ctypes
        class MemoryStatus(ctypes.Structure):
            _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
                (name, ctypes.c_ulonglong) for name in
                ("total_physical", "available_physical", "total_page", "available_page",
                 "total_virtual", "available_virtual", "available_extended")]
        status = MemoryStatus()
        status.length = ctypes.sizeof(status)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            ram_bytes = status.total_physical
    elif hasattr(os, "sysconf"):
        try:
            ram_bytes = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
        except (ValueError, OSError):
            pass
    return {"created_utc": datetime.now(timezone.utc).isoformat(),
            "python": sys.version, "executable": sys.executable, "platform": platform.platform(),
            "processor": platform.processor(), "logical_cpus": os.cpu_count(), "n_jobs": n_jobs,
            "ram_bytes": ram_bytes, "peak_ram_bytes": None, "peak_ram_method": "not measured",
            "packages": packages}


def create_run_directory(project_root=None, dataset=None, model=None, run_id=None, *, artifacts_dir=None):
    """Create a new run under an explicit artifacts directory or legacy project root."""
    if dataset not in DATASETS:
        raise ValueError("Unknown dataset.")
    run_id = run_id or (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:8])
    for part in (model, run_id):
        if not part or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for c in part):
            raise ValueError("Model and run ID must be safe single path components.")
    if artifacts_dir is None:
        if project_root is None:
            raise ValueError("Provide artifacts_dir or project_root.")
        artifacts_dir = Path(project_root) / "artifacts" / "baseline"
    path = Path(artifacts_dir) / dataset / model / run_id
    path.mkdir(parents=True, exist_ok=False)
    (path / "figures").mkdir()
    return path


def initialize_run(run_dir, data, config, *, n_jobs=None):
    run_dir = Path(run_dir)
    write_json(run_dir / "config.json", config)
    write_json(run_dir / "environment.json", environment_info(n_jobs))
    write_json(run_dir / "data_reference.json", data.data_reference())
    write_json(run_dir / "label_mapping.json", data.label_mapping)
    write_json(run_dir / "feature_schema.json", {"features": data.features, "label_column": "label",
                                               "input_scaled": False})


def save_bundle(path, estimator, features, label_mapping, *, metadata_extra=None):
    """Pass the full fitted Pipeline for SVM/KNN, including its train-fit scaler."""
    bundle = {"bundle_version": 1, "estimator": estimator, "features": list(features),
              "label_mapping": dict(label_mapping), "environment": environment_info(),
              "metadata": metadata_extra or {}, "purpose": "inference; not a generic resume checkpoint"}
    return _atomic_write(path, lambda temporary: joblib.dump(bundle, temporary, compress=3))


def load_bundle(path):
    """Only load trusted team artifacts: joblib/pickle loading executes code."""
    bundle = joblib.load(path)
    if bundle.get("bundle_version") != 1:
        raise ValueError("Unsupported bundle version.")
    return bundle


def predict_bundle(bundle, X):
    if not hasattr(X, "columns") or list(X.columns) != bundle["features"]:
        raise ValueError("Input feature names/order do not match the saved bundle.")
    return bundle["estimator"].predict(X)


def load_best_checkpoint(run_dir):
    """Follow committed metadata so checkpoint and criterion stay paired."""
    run_dir = Path(run_dir).resolve()
    best = json.loads((run_dir / "best_metadata.json").read_text(encoding="utf-8"))
    path = (run_dir / best["checkpoint"]).resolve()
    if not path.is_relative_to(run_dir):
        raise ValueError("Checkpoint path must remain within its run directory.")
    bundle = load_bundle(path)
    if bundle["metadata"] != {key: value for key, value in best.items() if key != "model_size_bytes"}:
        raise ValueError("Checkpoint metadata does not match best_metadata.json.")
    return bundle


def verify_reload(path, X_batch, expected_predictions):
    actual = predict_bundle(load_bundle(path), X_batch)
    np.testing.assert_array_equal(actual, expected_predictions)
    return True


def save_best_checkpoint(run_dir, estimator, features, label_mapping, score, *,
                         trial, X_check, expected_predictions, stage=None, best_iteration=None):
    """Strict improvement keeps the first tie. Verify before publishing metadata.

    Each candidate is a separate disk snapshot. best_metadata.json points to the
    matching snapshot; a stable best_model.joblib copy is also written for export.
    XGBoost callers must supply the actual selected booster/iteration explicitly.
    """
    if not np.isfinite(score) or not 0 <= score <= 1:
        raise ValueError("Validation Macro-F1 must be finite and in [0, 1].")
    run_dir = Path(run_dir)
    metadata_path = run_dir / "best_metadata.json"
    if metadata_path.exists():
        previous = json.loads(metadata_path.read_text(encoding="utf-8"))
        if score <= previous["score"]:
            return False
    candidate = run_dir / "checkpoints" / f"{uuid4().hex}.joblib"
    best = {"criterion": "validation_macro_f1", "score": float(score), "trial": trial,
            "stage": stage, "best_iteration": best_iteration,
            "checkpoint": candidate.relative_to(run_dir).as_posix(), "tie_break": "keep_first"}
    save_bundle(candidate, estimator, features, label_mapping, metadata_extra=best)
    verify_reload(candidate, X_check, expected_predictions)
    # Copy the verified snapshot, not the estimator that RF warm_start may mutate.
    import shutil
    _atomic_write(run_dir / "best_model.joblib", lambda temporary: shutil.copyfile(candidate, temporary))
    best["model_size_bytes"] = candidate.stat().st_size
    write_json(metadata_path, best)
    return True


def append_trial(run_dir, record):
    """One writer per run; failed/timeout rows may omit scores, never invent zero."""
    path = Path(run_dir) / "trials.csv"
    row = {key: json.dumps(value, default=_json_default, allow_nan=False)
           if isinstance(value, (dict, list)) else value for key, value in record.items()}
    old = pd.read_csv(path) if path.exists() else pd.DataFrame()
    write_csv(path, pd.concat([old, pd.DataFrame([row])], ignore_index=True))


def save_evaluation(run_dir, split, result, y_true, y_pred, label_mapping, *,
                    csv_row_indices=None, timing=None, run_test=False, target_row_ids=None):
    if split not in ("validation", "test") or (split == "test" and not run_test):
        raise ValueError("Only validation or explicitly unlocked test can be exported.")
    y_true, y_pred = np.asarray(y_true), np.asarray(y_pred)
    if y_true.ndim != 1 or y_true.shape != y_pred.shape or len(y_true) != result["summary"]["n_rows"]:
        raise ValueError("Evaluation/prediction shapes do not match.")
    names = {index: label for label, index in label_mapping.items()}
    positions = np.arange(len(y_true)) if csv_row_indices is None else np.asarray(csv_row_indices)
    if positions.shape != y_true.shape or len(np.unique(positions)) != len(positions):
        raise ValueError("CSV positions must match predictions and be unique.")
    predictions = pd.DataFrame({"csv_row_index": positions, "true_id": y_true, "predicted_id": y_pred,
                                "true_label": [names[i] for i in y_true],
                                "predicted_label": [names[i] for i in y_pred]})
    row_index_meaning = "zero-based CSV data row position; not original raw row ID"
    if target_row_ids is not None:
        targets = list(target_row_ids)
        if (len(targets) != len(y_true) or any(not isinstance(t, str) or not t for t in targets)
                or len(set(targets)) != len(targets)):
            raise ValueError("Target row IDs must be nonempty, unique and match predictions.")
        predictions.insert(0, "target_row_id", targets)
        row_index_meaning = "zero-based split position in common_targets order; target_row_id is raw identity"
    run_dir = Path(run_dir)
    write_json(run_dir / f"{split}_metrics.json", {**result["summary"], "timing": timing or {},
               "row_index_meaning": row_index_meaning})
    write_csv(run_dir / f"{split}_per_class.csv", result["per_class"])
    write_csv(run_dir / f"{split}_predictions.csv", predictions)
    for key in ("confusion_counts", "confusion_normalized"):
        write_csv(run_dir / f"{split}_{key}.csv", result[key].rename_axis("true_label").reset_index())
