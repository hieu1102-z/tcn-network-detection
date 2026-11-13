"""Synthetic regression tests; never read the project's dataset CSVs."""

import csv
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.baseline.artifacts import (append_trial, create_run_directory, initialize_run,
                                    load_best_checkpoint, load_bundle, predict_bundle, save_best_checkpoint,
                                    save_evaluation, write_json)
from src.baseline.metrics import evaluate_predictions, predict_batches


class BaselineTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        (self.root / "src").mkdir()
        self.directory = self.root / "data" / "processed" / "cicids2017"
        self.directory.mkdir(parents=True)
        self.frame = pd.DataFrame({"x": [1., 2., 3., 4., 5., 6.],
                                   "z": [6., 5., 4., 3., 2., 1.],
                                   "label": ["BENIGN", "BENIGN", "attack", "attack", "rare", "rare"]})
        self.manifest = {"dataset": "cicids2017", "scaled": False, "label_column": "label",
                         "features": ["x", "z"], "training_scope": "all_train",
                         "source_run": "synthetic", "files": {}}
        for split, name in (("train", "train.csv"), ("validation", "validate.csv"), ("test", "tests.csv")):
            self.frame.to_csv(self.directory / name, index=False)
            self.manifest["files"][name] = {"split": split, "rows": 6,
                "label_counts": {"BENIGN": 2, "attack": 2, "rare": 2}}
            self.refresh(name)

    def refresh(self, name):
        path = self.directory / name
        self.manifest["files"][name].update(size_bytes=path.stat().st_size,
            sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        write_json(self.directory / "export_manifest.json", self.manifest)

    def notebook_data(self):
        """Exercise the legacy CSV track still used by the RF notebook.

        The CICIDS2017 Decision Tree notebook now uses the benchmark SQLite/NPY
        loader rather than this export_manifest/CSV protocol.
        """
        notebook = json.loads((Path(__file__).resolve().parents[1]
            / "notebooks/baseline/02_random_forest.ipynb").read_text(encoding="utf-8"))
        scope = {"DATA_DIR": self.directory, "DATASET": "cicids2017", "Path": Path,
                 "SimpleNamespace": SimpleNamespace, "csv": csv, "hashlib": hashlib,
                 "json": json, "np": np, "pd": pd}
        sources = ["".join(c["source"]) for c in notebook["cells"] if c["cell_type"] == "code"]
        manifest_code = next(s for s in sources if s.startswith("# Đọc manifest tại đây;"))
        loader_code = next(s for s in sources if s.startswith("def file_sha256("))
        exec(compile(manifest_code, "notebook_manifest", "exec"), scope)
        exec(compile(loader_code, "notebook_csv_loader", "exec"), scope)
        data = scope["data"]
        data.load_split = scope["load_split"]
        data.support_table = scope["support_table"]
        return data

    def test_loading_mapping_support_and_test_gate(self):
        data = self.notebook_data()
        train = data.load_split("train")
        self.assertEqual(data.label_mapping, {"BENIGN": 0, "attack": 1, "rare": 2})
        self.assertEqual(list(train.X), ["x", "z"])
        self.assertEqual(data.support_table(train)["count"].tolist(), [2, 2, 2])
        # Removing test still permits metadata, train and validation access.
        (self.directory / "tests.csv").unlink()
        data.data_reference()
        data.load_split("validation")
        with self.assertRaisesRegex(ValueError, "locked"):
            data.load_split("test")
        self.frame.to_csv(self.directory / "tests.csv", index=False)
        self.assertEqual(len(data.load_split("test", run_test=True).y), 6)

    def test_corrupt_hash_and_wrong_schema_are_rejected(self):
        path = self.directory / "train.csv"
        path.write_text("tampered", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "hash"):
            self.notebook_data().load_split("train")
        self.frame[["z", "x", "label"]].to_csv(path, index=False)
        self.refresh("train.csv")
        with self.assertRaisesRegex(ValueError, "schema"):
            self.notebook_data().load_split("train")
        path.write_text("x,x,label\n1,2,BENIGN\n", encoding="utf-8")
        self.refresh("train.csv")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.notebook_data().load_split("train")

    def test_nonfinite_unknown_labels_and_scaled_exports_rejected(self):
        for value in (np.nan, np.inf):
            changed = self.frame.copy()
            changed.loc[0, "x"] = value
            changed.to_csv(self.directory / "train.csv", index=False)
            self.refresh("train.csv")
            with self.assertRaisesRegex(ValueError, "NaN/inf"):
                self.notebook_data().load_split("train")
        changed = self.frame.copy()
        changed.loc[0, "label"] = "unknown"
        changed.to_csv(self.directory / "validate.csv", index=False)
        self.refresh("validate.csv")
        with self.assertRaisesRegex(ValueError, "support"):
            self.notebook_data().load_split("validation")
        self.manifest["scaled"] = True
        write_json(self.directory / "export_manifest.json", self.manifest)
        with self.assertRaisesRegex(ValueError, "unscaled"):
            self.notebook_data()

    def test_metrics_include_missing_class_and_benign_fpr(self):
        mapping = {"BENIGN": 0, "attack": 1, "rare": 2}
        result = evaluate_predictions([0, 0, 1, 1], [0, 1, 1, 1], mapping)
        self.assertAlmostEqual(result["summary"]["macro_f1"], (2 / 3 + .8) / 3)
        self.assertAlmostEqual(result["summary"]["balanced_accuracy"], .75)
        self.assertEqual(result["summary"]["fpr_benign"], .5)
        self.assertEqual(result["summary"]["missing_support_labels"], ["rare"])
        np.testing.assert_allclose(result["confusion_normalized"].iloc[0], [.5, .5, 0])
        self.assertIsNone(evaluate_predictions([1], [0], mapping)["summary"]["fpr_benign"])
        with self.assertRaises(ValueError):
            evaluate_predictions([0], [8], mapping)

    def test_pipeline_snapshot_tie_reload_and_export(self):
        data = self.notebook_data()
        train = data.load_split("train")
        run = create_run_directory(self.root, "cicids2017", "dt", "fixture")
        initialize_run(run, data, {"seed": 42, "run_test": False}, n_jobs=1)
        model = make_pipeline(StandardScaler(), DecisionTreeClassifier(random_state=42))
        model.fit(train.X, train.y)
        expected, timing = predict_batches(model, train.X, batch_size=2)
        kwargs = dict(trial=1, X_check=train.X, expected_predictions=expected)
        self.assertTrue(save_best_checkpoint(run, model, data.features, data.label_mapping, .8, **kwargs))
        self.assertFalse(save_best_checkpoint(run, model, data.features, data.label_mapping, .8, **kwargs))
        # Mutating the live model must not alter a disk snapshot.
        model.fit(train.X, np.zeros(6, dtype=int))
        bundle = load_bundle(run / "best_model.joblib")
        np.testing.assert_array_equal(predict_bundle(bundle, train.X), expected)
        np.testing.assert_array_equal(predict_bundle(load_best_checkpoint(run), train.X), expected)
        with self.assertRaisesRegex(ValueError, "feature"):
            predict_bundle(bundle, train.X[["z", "x"]])
        result = evaluate_predictions(train.y, expected, data.label_mapping)
        save_evaluation(run, "validation", result, train.y, expected, data.label_mapping, timing=timing)
        predictions = pd.read_csv(run / "validation_predictions.csv")
        self.assertEqual(predictions["csv_row_index"].tolist(), list(range(6)))
        target_ids = [f"source-sha256:{i}" for i in range(6)]
        save_evaluation(run, "validation", result, train.y, expected, data.label_mapping,
                        target_row_ids=target_ids)
        predictions = pd.read_csv(run / "validation_predictions.csv")
        self.assertEqual(predictions["target_row_id"].tolist(), target_ids)
        with self.assertRaisesRegex(ValueError, "Target row IDs"):
            save_evaluation(run, "validation", result, train.y, expected, data.label_mapping,
                            target_row_ids=["duplicate"] * 6)
        with self.assertRaises(ValueError):
            save_evaluation(run, "test", result, train.y, expected, data.label_mapping)
        append_trial(run, {"trial": 1, "status": "completed", "macro_f1": .8, "config": {"depth": 2}})
        append_trial(run, {"trial": 2, "status": "timeout"})
        log = pd.read_csv(run / "trials.csv")
        self.assertTrue(pd.isna(log.iloc[1]["macro_f1"]))
        with self.assertRaises(FileExistsError):
            create_run_directory(self.root, "cicids2017", "dt", "fixture")

    def test_failed_save_preserves_previous_checkpoint(self):
        data = self.notebook_data()
        train = data.load_split("train")
        run = create_run_directory(self.root, "cicids2017", "dt")
        model = DecisionTreeClassifier(random_state=42).fit(train.X, train.y)
        kwargs = dict(trial=1, X_check=train.X, expected_predictions=model.predict(train.X))
        save_best_checkpoint(run, model, data.features, data.label_mapping, .5, **kwargs)
        original = (run / "best_model.joblib").read_bytes()
        with patch("src.baseline.artifacts.joblib.dump", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                save_best_checkpoint(run, model, data.features, data.label_mapping, .9, **kwargs)
        self.assertEqual((run / "best_model.joblib").read_bytes(), original)
        self.assertEqual(json.loads((run / "best_metadata.json").read_text())["score"], .5)


if __name__ == "__main__":
    unittest.main()
