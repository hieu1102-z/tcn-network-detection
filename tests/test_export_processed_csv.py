"""Synthetic export regression checks; no real dataset is read."""

from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.export_processed_csv import export_csv
from src.preprocessing.common import source_hash


class ExportTests(unittest.TestCase):
    def fixture(self, root):
        run = root / "dataset" / "preprocess-fixture"
        run.mkdir(parents=True)
        (run / "COMPLETED").touch()
        (run / "feature_schema.json").write_text(json.dumps({"dataset": "fixture", "features": ["x", "y"]}))
        (run / "preprocessing_report.json").write_text(json.dumps({"passed": True, "exported_rows": dict.fromkeys(("train", "validation", "test"), 2)}))
        pd.DataFrame([{"split": split, "label": label, "exported_rows": 1} for split in ("train", "validation", "test") for label in ("BENIGN", "attack")]).to_csv(run / "split_support.csv", index=False)
        (run / "shards.csv").write_text("synthetic loader mocked\n")
        return run

    def batches(self, *args, **kwargs):
        yield np.array([[1.23456789, 1e-20], [3.4e30, -0.25]], dtype=np.float32), pd.DataFrame({"label": ["BENIGN", "attack"], "row_id": ["a", "b"]})

    def test_export_replaces_and_records_hashes_and_float32(self):
        with tempfile.TemporaryDirectory() as temporary:
            run = self.fixture(Path(temporary))
            (run.parent / "train.csv").write_text("old data")
            with patch("src.export_processed_csv.iter_processed_batches", self.batches), redirect_stdout(io.StringIO()):
                output = export_csv(run)
            manifest = json.loads((output / "export_manifest.json").read_text())
            for name in ("train.csv", "validate.csv", "tests.csv"):
                frame = pd.read_csv(output / name)
                self.assertEqual(list(frame.columns), ["x", "y", "label"])
                self.assertEqual(len(frame), 2)
                np.testing.assert_array_equal(frame[["x", "y"]].to_numpy(dtype=np.float32), next(self.batches())[0])
                self.assertEqual(manifest["files"][name]["sha256"], source_hash(output / name))
            self.assertFalse((output / ".export_csv.lock").exists())

    def test_failure_preserves_existing_csvs(self):
        with tempfile.TemporaryDirectory() as temporary:
            run = self.fixture(Path(temporary))
            for name in ("train.csv", "validate.csv", "tests.csv"):
                (run.parent / name).write_text("old data")
            def broken(*args, **kwargs):
                if args[1] == "validation":
                    raise ValueError("broken shard")
                yield from self.batches()
            with patch("src.export_processed_csv.iter_processed_batches", broken), redirect_stdout(io.StringIO()):
                with self.assertRaisesRegex(ValueError, "broken shard"):
                    export_csv(run)
            for name in ("train.csv", "validate.csv", "tests.csv"):
                self.assertEqual((run.parent / name).read_text(), "old data")
            self.assertFalse((run.parent / ".export_csv.lock").exists())
            self.assertFalse(list(run.parent.glob(".csv-export-*")))

    def test_incomplete_run_and_concurrent_export_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            run = self.fixture(Path(temporary))
            lock = run.parent / ".export_csv.lock"
            lock.touch()
            with self.assertRaises(FileExistsError):
                export_csv(run)
            self.assertTrue(lock.exists())
            (run / "COMPLETED").unlink()
            with self.assertRaisesRegex(ValueError, "COMPLETED"):
                export_csv(run)


if __name__ == "__main__":
    unittest.main()
