"""End-to-end checks for the raw CSV preprocessing pipeline."""

from contextlib import closing, redirect_stdout, redirect_stderr
import io
import json
from pathlib import Path
import pickle
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zlib

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.preprocess import parse_args
from src.preprocessing import get_dataset
from src.preprocessing.pipeline import (Preprocessor, check_transformed_collisions, create_stores,
                                       clean, iter_processed_batches, run, vector_bytes)


class PreprocessPipelineTests(unittest.TestCase):
    def args(self, root, dataset="cicids2017", chunk=7, extra=()):
        return parse_args(["--dataset", dataset, "--data-dir", str(root / "raw"),
                           "--output-dir", str(root / "out"), "--all-rows", "--chunk", str(chunk),
                           "--train-budget", "16", "--min-free-gib", "0", *extra])

    def execute(self, args):
        with redirect_stdout(io.StringIO()):
            return run(args, get_dataset(args.dataset))

    def fixture(self, root, attack="Web Attack \ufffd XSS"):
        (root / "raw").mkdir()
        frames = []
        for source in range(2):
            rows = []
            for index in range(40):
                number = source * 40 + index
                rows.append({"x": number, "Flow Duration": 10, "Flow Bytes/s": number * 3 + 1,
                             "Protocol": 6 if number % 3 else 17,
                             "constant": 4, "all_missing": "", "Source Port": index,
                             "Destination Port": 80, "Inbound": source, "Fwd Header Length": -999,
                             "Timestamp": f"time-{number}", "Source IP": f"host-{source}",
                             "Label": "BENIGN" if index < 20 else attack})
            frames.append(pd.DataFrame(rows))
        duplicate = frames[0].iloc[0].to_dict()
        duplicate.update({"Source Port": 999, "Inbound": 99, "Timestamp": "another-time"})
        frames[1] = pd.concat([frames[1], pd.DataFrame([duplicate])], ignore_index=True)
        for source in range(2):
            conflict = frames[0].iloc[0].to_dict()
            conflict.update({"x": 777, "Flow Bytes/s": 7, "Label": "BENIGN" if source == 0 else attack})
            missing = frames[0].iloc[0].to_dict()
            missing.update({"x": 888, "Flow Bytes/s": "inf" if source == 0 else "", "Label": "BENIGN"})
            frames[source] = pd.concat([frames[source], pd.DataFrame([conflict, missing])], ignore_index=True)
        negative = frames[0].iloc[0].to_dict()
        negative.update({"x": 999, "Flow Duration": -1})
        invalid = frames[0].iloc[0].to_dict()
        invalid.update({"x": "bad-number"})
        frames[0] = pd.concat([frames[0], pd.DataFrame([negative, invalid])], ignore_index=True)
        for index, frame in enumerate(frames):
            frame.to_csv(root / "raw" / f"mixed{index}.csv", index=False)
        return frames

    def assignments(self, output):
        with closing(sqlite3.connect(output / "split_manifest.sqlite")) as connection:
            return pd.read_sql_query("SELECT * FROM row_assignments ORDER BY row_id", connection)

    def test_group_pipeline_and_chunk_invariance_for_both_datasets(self):
        for dataset, attack in [("cicids2017", "Web Attack \ufffd XSS"), ("cicddos2019", "WebDDoS")]:
            with self.subTest(dataset=dataset), tempfile.TemporaryDirectory(dir=Path(__file__).parent) as temporary:
                root = Path(temporary)
                frames = self.fixture(root, attack)
                original = {path: path.read_bytes() for path in (root / "raw").glob("*.csv")}
                first = self.execute(self.args(root, dataset))
                second = self.execute(self.args(root, dataset, chunk=19))
                self.assertTrue(all(path.read_bytes() == contents for path, contents in original.items()))
                one, two = self.assignments(first), self.assignments(second)
                pd.testing.assert_frame_equal(one, two)
                self.assertEqual(len(one), sum(map(len, frames)))
                self.assertEqual(one.row_id.nunique(), len(one))
                self.assertEqual(int((one.split == "quarantine").sum()), 2)
                self.assertEqual(int(one.ambiguous_group.sum()), 2)
                ambiguous = one[one.ambiguous_group == 1]
                self.assertEqual(ambiguous.group_id.nunique(), 1)
                self.assertEqual(ambiguous.label_canonical.nunique(), 2)
                self.assertNotIn("quarantine", ambiguous.split.tolist())
                self.assertIn("negative_duration", one.reason_codes.tolist())
                self.assertIn("numeric_parse_failure", one.reason_codes.tolist())
                self.assertTrue((first / "COMPLETED").exists())
                self.assertFalse((first / "preprocess_work.sqlite").exists())
                self.assertEqual(one.dropna(subset=["group_id"]).groupby("group_id").split.nunique().max(), 1)
                train = one[(one.split == "train") & (one.training_selected == 1)]
                self.assertTrue(set(train.label_canonical) == {"BENIGN", get_dataset(dataset).label_mapping[attack]})
                self.assertTrue((one.loc[one.training_selected == 1, "split"] == "train").all())
                schema = json.loads((first / "feature_schema.json").read_text())
                self.assertTrue({"Flow Bytes/s", "x", "Source Port"} <= set(schema["features"]))
                self.assertEqual(schema["grouping_dtype"], "float32")
                self.assertEqual(schema["output_dtype"], "float32")
                self.assertIn("all_missing", schema["dropped_all_missing_train"])
                self.assertIn("constant", schema["dropped_constant_train"])
                report = json.loads((first / "preprocessing_report.json").read_text())
                self.assertEqual(report["method"], "stratified-predictor-groups")
                self.assertEqual(report["fit_rows"], len(train))
                self.assertEqual(report["input_rows"], sum(report["split_rows"].values()) + report["quarantine_rows"])
                self.assertEqual(report["ambiguous_groups"], 1)
                self.assertEqual(report["ambiguous_rows"], 2)
                with (first / "preprocessing_artifacts.pkl").open("rb") as source:
                    processor = pickle.load(source)["preprocessor"]
                expected_x = [frames[int(Path(row.source_file).stem[-1])].iloc[row.record_index]["x"] for row in train.itertuples()]
                numeric_names = [processor.numeric_columns[index] for index in processor.numeric_indices]
                self.assertAlmostEqual(processor.imputer.statistics_[numeric_names.index("x")], np.median(expected_x))
                self.assertAlmostEqual(processor.scaler.mean_[schema["features"].index("x")], np.mean(expected_x))
                for split in ["train", "validation", "test"]:
                    rows = []
                    for values, metadata in iter_processed_batches(first, split, batch_size=5, scaled=True):
                        self.assertTrue(np.isfinite(values).all())
                        rows.extend(metadata.row_id)
                        self.assertIn("raw_metadata:Timestamp", metadata.columns)
                    expected_ids = train.row_id if split == "train" else one.loc[one.split == split, "row_id"]
                    self.assertEqual(set(rows), set(expected_ids))
                weights = json.loads((first / "class_weights.json").read_text())
                self.assertEqual(sum(weights["counts_training_subset"].values()), len(train))
                for label, count in train.label_canonical.value_counts().items():
                    self.assertEqual(weights["counts_training_subset"][label], count)

    def test_rare_groups_require_explicit_train_only_policy(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as temporary:
            root = Path(temporary)
            self.fixture(root)
            rare = pd.DataFrame({"x": [1001, 1002], "Flow Duration": [20, 20], "Label": ["Heartbleed", "Heartbleed"]})
            rare.to_csv(root / "raw" / "rare.csv", index=False)
            with self.assertRaisesRegex(ValueError, "Heartbleed.*only 2"):
                self.execute(self.args(root))
            self.assertFalse(list((root / "out").rglob("COMPLETED")))
            result = self.execute(self.args(root, extra=["--rare-class-policy", "train-only"]))
            assignments = self.assignments(result)
            self.assertEqual(set(assignments.loc[assignments.label_canonical == "Heartbleed", "split"]), {"train"})

    def test_train_matrix_allocation_guard(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as temporary:
            root = Path(temporary)
            self.fixture(root)
            with self.assertRaisesRegex(MemoryError, "max-fit-gib"):
                self.execute(self.args(root, extra=["--max-fit-gib", "0.00000001"]))
            self.assertFalse(list((root / "out").rglob("COMPLETED")))

    def test_failure_preserves_original_error_and_closes_databases(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as temporary:
            root = Path(temporary)
            self.fixture(root)
            with patch("src.preprocessing.pipeline.fit_preprocessor", side_effect=OSError("simulated failure")):
                with self.assertRaisesRegex(OSError, "simulated failure"):
                    self.execute(self.args(root))
            self.assertFalse(list((root / "out").rglob("COMPLETED")))
            for path in (root / "out").rglob("*.sqlite"):
                with closing(sqlite3.connect(path)) as connection:
                    self.assertEqual(connection.execute("PRAGMA quick_check").fetchone()[0], "ok")

    def test_learned_transform_collapse_is_diagnostic_not_quarantine(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as temporary:
            root = Path(temporary)
            with closing(sqlite3.connect(root / "manifest.sqlite")) as db, closing(sqlite3.connect(root / "work.sqlite")) as work:
                create_stores(db, work)
                for group, split, value in [(1, "train", 1.0), (2, "test", np.nan)]:
                    db.execute("INSERT INTO groups(group_pk,canonical,protocol,row_count,split,training_selected) VALUES (?,?,?,?,?,?)",
                               (group, "BENIGN", "", 1, split, int(split == "train")))
                    work.execute("INSERT INTO vectors VALUES (?,?)", (group, zlib.compress(vector_bytes([value]))))
                db.commit()
                work.commit()
                imputer = SimpleImputer(strategy="median").fit(np.array([[0.0], [2.0]]))
                processor = Preprocessor(["x"], [0], imputer, None, [0], ["x"])
                summary = check_transformed_collisions(db, work, processor, self.args(root), root, lambda: None)
                self.assertEqual(summary["cross_split_matches_to_representative"], 1)
                self.assertIn("imputation", summary["examples"][0]["possible_causes"])
                self.assertEqual(db.execute("SELECT COUNT(*) FROM groups WHERE split='quarantine'").fetchone()[0], 0)
                self.assertTrue((root / "transformed_collisions.json").exists())

    def test_port_domain_checks_before_float32_rounding(self):
        frame = pd.DataFrame({"Source Port": ["0", "65535", "1.00000001", "65536", "-1", "inf", ""],
                              "Label": ["BENIGN"] * 7}).astype("string")
        numeric, _, _, reasons = clean(frame, ["Source Port"], None, get_dataset("cicids2017"))
        self.assertEqual(numeric.dtype, np.float32)
        self.assertEqual([bool(reason) for reason in reasons], [False, False, True, True, True, True, False])
        self.assertTrue(all("invalid_port" in reasons[index] for index in [2, 3, 4, 5]))

    def test_float32_precision_and_ports_define_groups_before_splitting(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as temporary:
            root = Path(temporary)
            frames = self.fixture(root)
            sample = frames[0].iloc[0].to_dict()
            additions = []
            for value, label, port in [("34482.758620689645", "BENIGN", 123),
                                       ("34482.75862068965", "Web Attack \ufffd XSS", 123),
                                       ("34482.75862068965", "BENIGN", 124)]:
                row = dict(sample, x=value, Label=label)
                row["Source Port"] = port
                additions.append(row)
            pd.DataFrame(additions).to_csv(root / "raw" / "precision.csv", index=False)
            output = self.execute(self.args(root))
            assignments = self.assignments(output)
            tested = assignments[assignments.source_file.str.endswith("precision.csv")].sort_values("record_index")
            self.assertEqual(tested.iloc[0].group_id, tested.iloc[1].group_id)
            self.assertEqual(tested.iloc[0].split, tested.iloc[1].split)
            self.assertNotEqual(tested.iloc[0].group_id, tested.iloc[2].group_id)
            self.assertEqual(tested.label_canonical.tolist(), ["BENIGN", "Web Attack - XSS", "BENIGN"])

    def test_shared_rare_groups_report_infeasible_coverage(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as temporary:
            root = Path(temporary)
            (root / "raw").mkdir()
            pd.DataFrame({"x": [0, 0, 1, 1, 2],
                          "Label": ["BENIGN", "Heartbleed", "BENIGN", "Heartbleed", "BENIGN"]}).to_csv(root / "raw" / "shared.csv", index=False)
            with self.assertRaisesRegex(ValueError, "coverage constraints"):
                self.execute(self.args(root, extra=["--rare-class-policy", "train-only"]))
            self.assertFalse(list((root / "out").rglob("COMPLETED")))

    def test_float32_overflow_quarantines_instead_of_becoming_missing(self):
        frame = pd.DataFrame({"x": ["1e39", "-1e39", "inf", "1"], "Label": ["BENIGN"] * 4}).astype("string")
        _, _, _, reasons = clean(frame, ["x"], None, get_dataset("cicids2017"))
        self.assertEqual(reasons, ["float32_overflow", "float32_overflow", "", ""])

    def test_mixed_group_subset_counts_and_weights_keep_every_label(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as temporary:
            root = Path(temporary)
            frames = self.fixture(root)
            first = frames[0].iloc[0].to_dict()
            first.update({"x": 5000, "Label": "BENIGN"})
            second = dict(first, Label="Heartbleed")
            pd.DataFrame([first, second]).to_csv(root / "raw" / "shared_rare.csv", index=False)
            output = self.execute(self.args(root, extra=["--rare-class-policy", "train-only"]))
            assignments = self.assignments(output)
            shared = assignments[assignments.source_file.str.endswith("shared_rare.csv")]
            self.assertEqual(shared.group_id.nunique(), 1)
            self.assertTrue((shared.split == "train").all())
            self.assertTrue((shared.training_selected == 1).all())
            self.assertEqual(set(shared.label_canonical), {"BENIGN", "Heartbleed"})
            train = assignments[assignments.training_selected == 1]
            weights = json.loads((output / "class_weights.json").read_text())
            self.assertEqual(weights["counts_training_subset"]["Heartbleed"], 1)
            for label, count in train.label_canonical.value_counts().items():
                self.assertEqual(weights["counts_training_subset"][label], count)

    def test_file_order_does_not_change_mixed_group_assignments(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as temporary:
            root = Path(temporary)
            self.fixture(root)
            first = self.execute(self.args(root))
            (root / "raw" / "mixed0.csv").rename(root / "raw" / "z.csv")
            second = self.execute(self.args(root, chunk=13))
            columns = ["row_id", "group_id", "split", "training_selected", "ambiguous_group", "label_raw", "label_canonical"]
            pd.testing.assert_frame_equal(self.assignments(first)[columns], self.assignments(second)[columns])

    def test_unknown_labels_and_invalid_cli_are_rejected(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as temporary:
            root = Path(temporary)
            (root / "raw").mkdir()
            pd.DataFrame({"x": [1], "Label": ["unknown"]}).to_csv(root / "raw" / "bad.csv", index=False)
            with self.assertRaisesRegex(ValueError, "unknown labels"):
                self.execute(self.args(root))
            self.assertFalse(list((root / "out").rglob("COMPLETED")))
        for extra in [["--train-budget", "0"], ["--ratios", "1", "0", "0"], ["--min-free-gib", "nan"]]:
            with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                parse_args(["--dataset", "cicids2017", *extra])

    def test_hash_collision_is_verified_and_fails_closed(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as temporary:
            root = Path(temporary)
            self.fixture(root)
            with patch("src.preprocessing.pipeline.vector_hash", return_value=(b"same", b"same")):
                with self.assertRaisesRegex(ValueError, "equality verification"):
                    self.execute(self.args(root))
            self.assertFalse(list((root / "out").rglob("COMPLETED")))

    def test_direct_cli_artifact_loads_from_repository_module(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as temporary:
            root = Path(temporary).resolve()
            self.fixture(root)
            project = Path(__file__).resolve().parents[1]
            command = [sys.executable, str(project / "src" / "preprocess.py"),
                       "--dataset", "cicids2017", "--data-dir", str(root / "raw"),
                       "--output-dir", str(root / "out"), "--all-rows", "--train-budget", "16", "--min-free-gib", "0"]
            result = subprocess.run(command, cwd=project, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            completed = next((root / "out").rglob("COMPLETED"))
            # A separate process imports only the documented src.* namespace.
            reader = [sys.executable, "-c", "from src.preprocessing import iter_processed_batches; import sys; "
                      "print(sum(len(x) for x,m in iter_processed_batches(sys.argv[1], 'train', scaled=True)))", str(completed.parent)]
            loaded = subprocess.run(reader, cwd=project, capture_output=True, text=True)
            self.assertEqual(loaded.returncode, 0, loaded.stdout + loaded.stderr)
            self.assertGreater(int(loaded.stdout.strip()), 0)
            inspected = subprocess.run([sys.executable, str(project / "src" / "show_processed.py"),
                                        "--data-dir", str(completed.parent), "--split", "train", "--head", "1", "--limit", "3"],
                                       cwd=project, capture_output=True, text=True)
            self.assertEqual(inspected.returncode, 0, inspected.stdout + inspected.stderr)
            self.assertIn("Rows inspected: 3", inspected.stdout)


if __name__ == "__main__":
    unittest.main()
