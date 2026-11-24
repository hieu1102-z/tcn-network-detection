"""Self-contained bundle and CSV/window functional checks for the demo.

Run from repository root: .venv/Scripts/python.exe -B -X utf8 -m unittest discover -s model_depoy/tests -p test_inference.py -v
All temporary files stay inside model_depoy. No fitting or artifact writes.
"""
from pathlib import Path
import tempfile
import unittest

from _bootstrap import APP

import numpy as np
import pandas as pd

from inference import (DATASETS, MODEL_NAMES, InferenceEngine, _json, prepare_csv,
                       read_csv, build_histories, bundle_dir)


def sample_frame(n=4, dataset="cicids2017"):
    schema = _json(bundle_dir(dataset) / "feature_schema.json")
    values = {name: ["1"] * n for name in schema["numeric_columns"]}
    values.update({"Flow Duration": ["1000"] * n, "Protocol": ["6"] * n,
                   "Source IP": ["192.0.2.1"] * n, "Destination IP": ["192.0.2.2"] * n,
                   "event_time": [f"2026-11-20T10:00:{i:02d}Z" for i in range(n)]})
    return pd.DataFrame(values, dtype="string")


class InferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (APP / "runtime").mkdir(exist_ok=True)
        cls.engine = InferenceEngine()

    def test_all_six_models_predict_bundled_samples(self):
        for dataset in DATASETS:
            for model in MODEL_NAMES:
                with self.subTest(dataset=dataset, model=model):
                    bundle = self.engine.load_bundle(dataset, model)
                    result = self.engine.predict(APP / "fixtures" / f"{dataset}_sample.csv", dataset, model)
                    self.assertEqual(result["summary"]["processed_rows"], 5)
                    self.assertEqual([row["valid_length"] for row in result["records"]], [1, 2, 3, 4, 5])
                    self.assertTrue(all(row["predicted_label"] in bundle["mapping"] for row in result["records"]))
                    self.assertTrue(all(np.isfinite(row["score"]) for row in result["records"]))

    def test_window_boundaries_and_order(self):
        config = {"sequence_length": 16, "block_size": 64, "session_gap_seconds": 120, "horizon_seconds": 600}
        rows = [{"capture": "c", "destination_ip": "192.0.2.2", "source_index": i, "end_us": i * 1_000_000} for i in range(66)]
        histories = build_histories(rows, config)
        self.assertEqual(histories[0], [0])
        self.assertEqual(histories[15], list(range(16)))
        self.assertEqual(histories[63], list(range(48, 64)))
        self.assertEqual(histories[64], [64])
        # Input order can be unsorted; completion time order controls history.
        reverse = list(reversed(rows[:3]))
        self.assertEqual(build_histories(reverse, config), [[2, 1, 0], [2, 1], [2]])
        rows = [dict(rows[0]), dict(rows[1]), dict(rows[2])]
        rows[1]["destination_ip"] = "192.0.2.3"
        rows[2]["end_us"] = 121_000_000
        self.assertEqual(build_histories(rows, config), [[0], [1], [2]])
        rows = [dict(rows[0], end_us=i * 100_000_000, source_index=i) for i in range(8)]
        histories = build_histories(rows, config)
        self.assertEqual(histories[6], list(range(7)))
        self.assertEqual(histories[7], [7])

    def test_csv_prediction_labels_missing_and_invalid_rows(self):
        with tempfile.TemporaryDirectory(dir=APP / "runtime") as temporary:
            path = Path(temporary) / "capture.csv"
            frame = sample_frame()
            frame["Label"] = ["BENIGN", "new-label", "", "Bot"]
            frame.loc[3, "Source IP"] = "invalid"
            frame.to_csv(path, index=False)
            result = self.engine.predict(path, "cicids2017", "A2_tcn_attention")
            self.assertEqual(result["summary"]["processed_rows"], 3)
            self.assertEqual(result["summary"]["rejected_rows"], 1)
            self.assertEqual(result["summary"]["metrics"]["labeled_rows"], 1)
            self.assertEqual(result["summary"]["metrics"]["unknown_label_rows"], 2)
            self.assertEqual([row["valid_length"] for row in result["records"]], [1, 2, 3])
            self.assertTrue(all(np.isfinite(row["score"]) for row in result["records"]))
            frame.drop(columns="Label").to_csv(path, index=False)
            self.assertNotIn("metrics", self.engine.predict(path, "cicids2017", "A2_tcn_attention")["summary"])
            frame["Label"] = "Web Attack – XSS"
            frame.to_csv(path, index=False, encoding="cp1252")
            self.assertEqual(read_csv(path).attrs["csv_encoding"], "cp1252")

    def test_schema_and_csv_failures(self):
        with tempfile.TemporaryDirectory(dir=APP / "runtime") as temporary:
            path = Path(temporary) / "bad.csv"
            for text in ["a,a\n1,2\n", "a,b\n1,2,3\n", "a,b\n1\n", "", "a,b\n"]:
                with self.subTest(csv=text):
                    path.write_text(text, encoding="utf-8")
                    with self.assertRaises(ValueError):
                        read_csv(path)
            schema = self.engine.load_bundle("cicids2017", "A2_tcn_attention")["schema"]
            for column in ["Protocol", "Flow Bytes/s", "Source IP", "Destination IP", "event_time"]:
                with self.subTest(missing=column), self.assertRaises(ValueError):
                    prepare_csv(sample_frame().drop(columns=column), "cicids2017", schema)
            frame = sample_frame()
            frame["event_time"] = "bad-time"
            with self.assertRaises(ValueError):
                prepare_csv(frame, "cicids2017", schema)


if __name__ == "__main__":
    unittest.main()
