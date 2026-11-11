"""Execute the DT notebook on isolated synthetic exports, never real datasets."""

import ast
import hashlib
import json
from pathlib import Path
import shutil
import sys
from uuid import uuid4

import nbformat
from nbclient import NotebookClient
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.baseline.artifacts import load_bundle, predict_bundle, write_json
from src.baseline.metrics import evaluate_predictions


def fixture(project_root, dataset):
    directory = project_root / "data" / "processed" / dataset
    directory.mkdir(parents=True)
    rng = np.random.default_rng(42)
    manifest = {"dataset": dataset, "source_run": "SYNTHETIC_SMOKE_ONLY", "scaled": False,
                "training_scope": "all_train", "label_column": "label",
                "features": [f"f{i}" for i in range(6)], "files": {}}
    test_content = None
    for split, filename, sizes in (("train", "train.csv", (90, 45, 8)),
                                    ("validation", "validate.csv", (18, 9, 2)),
                                    ("test", "tests.csv", (18, 9, 2))):
        labels = ("BENIGN", "attack", "rare")
        frames = []
        for label_id, (label, size) in enumerate(zip(labels, sizes)):
            frame = pd.DataFrame(rng.normal(loc=label_id * 1.5, size=(size, 6)),
                                 columns=manifest["features"])
            frame["label"] = label
            frames.append(frame)
        frame = pd.concat(frames, ignore_index=True)
        content = frame.to_csv(index=False).encode("utf-8")
        manifest["files"][filename] = {"split": split, "rows": len(frame),
            "label_counts": dict(zip(labels, sizes)), "size_bytes": len(content),
            "sha256": hashlib.sha256(content).hexdigest()}
        if split == "test":
            test_content = content  # Deliberately absent on disk for the locked scenario.
        else:
            (directory / filename).write_bytes(content)
    write_json(directory / "export_manifest.json", manifest)
    return directory, test_content


def main():
    output = ROOT / "reports" / "baseline" / "smoke" / ("dt-" + uuid4().hex[:12])
    project = output / "fixture_project"
    # Helpers, kernel working directory and results are outside the fixture project.
    helpers = output / "portable_helpers"
    helpers.mkdir(parents=True)
    for filename in ("metrics.py", "artifacts.py"):
        shutil.copy2(ROOT / "src" / "baseline" / filename, helpers / filename)
    workdir = output / "unrelated_working_directory"
    workdir.mkdir()
    artifacts = output / "saved_results"
    print("SYNTHETIC ONLY:", output, flush=True)
    fixtures = {name: fixture(project, name) for name in ("cicids2017", "cicddos2019")}
    source = ROOT / "notebooks" / "baseline" / "01_decision_tree.ipynb"
    original = nbformat.read(source, as_version=4)
    nbformat.validate(original)
    test_cell = next(cell for cell in original.cells if "test-evaluation" in cell.metadata.get("tags", []))
    assert not any(isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                   and node.func.attr in ("fit", "fit_transform", "partial_fit")
                   for node in ast.walk(ast.parse(test_cell.source))), "Test cell must not fit estimators."
    assert not (helpers / "data.py").exists()
    assert not any("PROJECT_ROOT" in cell.source for cell in original.cells)
    for number, (dataset, run_test) in enumerate(
            (("cicids2017", False), ("cicids2017", True), ("cicddos2019", False)), start=1):
        directory, test_content = fixtures[dataset]
        if run_test:
            (directory / "tests.csv").write_bytes(test_content)
        else:
            assert not (directory / "tests.csv").exists(), "Locked smoke requires a missing test file."
        notebook = nbformat.read(source, as_version=4)
        # Clear only the in-memory smoke copy; preserve the user's source outputs.
        for cell in notebook.cells:
            if cell.cell_type == "code":
                cell.outputs = []
                cell.execution_count = None
        parameters = next(cell for cell in notebook.cells if "parameters" in cell.metadata.get("tags", []))
        parameters.source += (f"\nDATA_DIR = Path({str(directory)!r})\nDATASET = {dataset!r}\n"
                              f"HELPER_DIR = Path({str(helpers)!r})\n"
                              f"ARTIFACTS_DIR = Path({str(artifacts)!r})\n"
                              f"NOTEBOOK_OUTPUT_DIR = Path({str(output / 'executed_notebooks')!r})\n"
                              f"RUN_ID = 'smoke-{number}'\nRUN_TEST = {run_test!r}\n"
                              "PREDICT_BATCH_SIZE = 11\n"
                              "TRIAL_CONFIGS = [{'max_depth': 20, 'min_samples_leaf': 5, 'class_weight': 'balanced'}]\n")
        if run_test:
            parameters.source += ("TRIAL_CONFIGS.append({'max_depth': 10, 'min_samples_leaf': 5, "
                                  "'class_weight': 'balanced'})\n")
        destination = output / f"{number}_{dataset}_{'test' if run_test else 'locked'}.ipynb"
        try:
            # python3 is the current .venv's kernelspec, independent of a user kernel alias.
            NotebookClient(notebook, timeout=120, kernel_name="python3",
                           resources={"metadata": {"path": str(workdir)}}).execute()
        finally:
            nbformat.write(notebook, destination)
        run = artifacts / dataset / "decision_tree" / f"smoke-{number}"
        expected = ["best_model.joblib", "best_metadata.json", "config.json", "environment.json",
                    "data_reference.json", "label_mapping.json", "feature_schema.json", "trials.csv",
                    "validation_metrics.json", "validation_per_class.csv", "validation_predictions.csv",
                    "validation_confusion_counts.csv", "validation_confusion_normalized.csv",
                    "train_describe.csv", "dtypes.csv", "label_support.csv", "feature_importance.csv"]
        assert all((run / name).is_file() for name in expected)
        assert list(run.rglob("*.joblib")) == [run / "best_model.joblib"]
        assert not (run / "checkpoints").exists()
        assert not (run / "dummy_reference.json").exists()
        assert not (artifacts / dataset / "dummy").exists()
        trials = pd.read_csv(run / "trials.csv")
        assert len(trials) == (2 if run_test else 1)
        assert set(trials["status"]) == {"completed"}
        best = json.loads((run / "best_metadata.json").read_text(encoding="utf-8"))
        selected = trials.loc[trials["macro_f1"].idxmax()]
        assert best["trial"] == int(selected["trial"])
        bundle = load_bundle(run / "best_model.joblib")
        assert best["artifact_format"] == "single_model_v1"
        assert bundle["metadata"] == {k: v for k, v in best.items() if k != "model_size_bytes"}
        assert best["model_size_bytes"] == (run / "best_model.joblib").stat().st_size
        # Independent fixture oracle: plain CSV reading and the known synthetic labels.
        mapping = {"BENIGN": 0, "attack": 1, "rare": 2}
        features = [f"f{i}" for i in range(6)]
        assert bundle["label_mapping"] == mapping and bundle["features"] == features
        validation = pd.read_csv(directory / "validate.csv")
        y_validation = validation["label"].map(mapping).to_numpy(dtype=np.int64)
        predictions = predict_bundle(bundle, validation[features])
        saved = pd.read_csv(run / "validation_predictions.csv")
        np.testing.assert_array_equal(predictions, saved["predicted_id"])
        np.testing.assert_array_equal(saved["true_id"], y_validation)
        np.testing.assert_array_equal(saved["csv_row_index"], np.arange(len(validation)))
        metrics = evaluate_predictions(y_validation, predictions, mapping)
        assert np.isclose(metrics["summary"]["macro_f1"], best["score"])
        status = json.loads((run / "run_status.json").read_text(encoding="utf-8"))
        assert status["status"] == "validation_completed"
        if run_test:
            for name in ("test_metrics.json", "test_predictions.csv", "test_per_class.csv", "test_protocol.json"):
                assert (run / name).is_file()
            protocol = json.loads((run / "test_protocol.json").read_text(encoding="utf-8"))
            assert protocol["refit"] is False
            assert protocol["selected_model"] == bundle["metadata"]
            test = pd.read_csv(directory / "tests.csv")
            saved_test = pd.read_csv(run / "test_predictions.csv")
            np.testing.assert_array_equal(saved_test["true_id"], test["label"].map(mapping))
            np.testing.assert_array_equal(predict_bundle(bundle, test[features]),
                                          saved_test["predicted_id"])
        else:
            assert not list(run.glob("test_*")), "Locked scenario wrote test artifacts."
            assert not (directory / "tests.csv").exists()
        images = list((run / "figures").glob("*.png"))
        assert len(images) == (6 if run_test else 4)
        assert all(path.stat().st_size > 1000 for path in images)
        print(f"PASS {number}: {dataset}, RUN_TEST={run_test}, trials={len(trials)}; {destination.name}", flush=True)
    print("PASS: three notebook executions; single model, no Dummy/checkpoints, test gate, best selection and reload verified.")
    print("Synthetic outputs retained at:", output)


if __name__ == "__main__":
    main()
