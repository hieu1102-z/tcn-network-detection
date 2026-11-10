"""Synthetic-only regression checks for bounded, reusable benchmark selection."""

from contextlib import closing, redirect_stdout, redirect_stderr
import io
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.preprocess import parse_args
from src.preprocessing import get_dataset, run, iter_processed_batches


class BenchmarkSubsetTests(unittest.TestCase):
    def test_all_train_for_both_datasets(self):
        for dataset in ("cicids2017", "cicddos2019"):
            with self.subTest(dataset=dataset), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                self.fixture(root)
                if dataset == "cicids2017":
                    for path in (root / "raw").glob("*.csv"):
                        frame = pd.read_csv(path)
                        frame["Label"] = frame["Label"].replace({"DrDoS_DNS": "DoS Hulk", "WebDDoS": "Heartbleed"})
                        frame.to_csv(path, index=False)
                args = self.args(root)
                args.dataset = dataset
                args.train_budget = parse_args(["--dataset", dataset, "--train-budget", "all"]).train_budget
                output = self.execute(args)
                report = json.loads((output / "preprocessing_report.json").read_text())
                self.assertEqual(report["training_scope"], "all_train")
                self.assertIsNone(report["train_budget_delta"])
                self.assertEqual(report["train_budget_requested"], "all")
                self.assertEqual(report["fit_rows"], report["split_rows"]["train"])
                self.assertEqual(report["exported_rows"], report["split_rows"])
                with closing(sqlite3.connect(output / "split_manifest.sqlite")) as db:
                    self.assertEqual(db.execute("SELECT COUNT(*) FROM row_assignments WHERE split='train' AND training_selected=0").fetchone()[0], 0)

    def fixture(self, root):
        (root / "raw").mkdir()
        for source in range(2):
            rows = [{"x": source * 1000 + index, "Flow Duration": 1,
                     "Source Port": 100 + index, "Destination Port": 53,
                     "Protocol": 6 if index % 3 else 17,
                     "Flow Bytes/s": "inf" if index % 11 == 0 else str(index + 1),
                     "Label": "BENIGN" if index % 2 else "DrDoS_DNS"} for index in range(30)]
            if source == 0:
                rows.append(dict(rows[1], x="bad"))
            else:
                rows.extend([dict(rows[1], x=9001, Label="WebDDoS"), dict(rows[1], x=9002, Label="WebDDoS"),
                             dict(rows[1], **{"Flow Duration": -1}), dict(rows[0], **{"Source Port": 1.5})])
            pd.DataFrame(rows).to_csv(root / "raw" / f"source{source}.csv", index=False)

    def args(self, root, chunk=7):
        return parse_args(["--dataset", "cicddos2019", "--data-dir", str(root / "raw"),
                           "--output-dir", str(root / "out"), "--all-rows", "--max-rows-per-class", "10",
                           "--train-budget", "14", "--rare-class-policy", "train-only", "--chunk", str(chunk), "--min-free-gib", "0"])

    def execute(self, args):
        with redirect_stdout(io.StringIO()):
            return run(args, get_dataset(args.dataset))

    def cache(self, output):
        return Path(json.loads((output / "benchmark_reference.json").read_text())["path"])

    def identities(self, cache):
        with closing(sqlite3.connect(cache / "benchmark.sqlite")) as db:
            return db.execute("SELECT identity,canonical FROM candidates ORDER BY identity").fetchall()

    def assignments(self, output):
        with closing(sqlite3.connect(output / "split_manifest.sqlite")) as db:
            return db.execute("SELECT row_id,group_id,split FROM row_assignments ORDER BY row_id").fetchall()

    def test_caps_valid_population_and_bounded_manifests(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as temporary:
            root = Path(temporary)
            self.fixture(root)
            output = self.execute(self.args(root))
            cache = self.cache(output)
            sampling = json.loads((cache / "sampling_report.json").read_text())
            self.assertEqual(sampling["population_rows"], 65)
            self.assertEqual(sampling["valid_population_rows"], 62)
            self.assertEqual(sampling["excluded_population_rows"], 3)
            self.assertEqual(sampling["selected_by_class"], {"BENIGN": 10, "DrDoS_DNS": 10, "WebDDoS": 2})
            report = json.loads((output / "preprocessing_report.json").read_text())
            self.assertEqual(report["input_rows"], 22)
            self.assertEqual(report["scope"], "benchmark_subset")
            self.assertEqual(report["quarantine_rows"], 0)
            self.assertEqual(len(self.assignments(output)), 22)
            with closing(sqlite3.connect(cache / "benchmark.sqlite")) as db:
                self.assertGreater(db.execute("SELECT MAX(record_index) FROM candidates").fetchone()[0], 10)
            self.assertTrue((output / "COMPLETED").is_file())
            self.assertTrue((cache / "COMPLETED").is_file())
            for split in ["train", "validation", "test"]:
                rows = sum(len(values) for values, _ in iter_processed_batches(output, split, scaled=True))
                self.assertEqual(rows, report["exported_rows"].get(split, 0))

    def test_selection_is_stable_across_chunks_and_file_order(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as temporary:
            root = Path(temporary)
            self.fixture(root)
            first = self.execute(self.args(root, chunk=3))
            (root / "raw" / "source0.csv").rename(root / "raw" / "z.csv")
            second = self.execute(self.args(root, chunk=11))
            self.assertEqual(self.identities(self.cache(first)), self.identities(self.cache(second)))
            self.assertEqual(self.assignments(first), self.assignments(second))

    def test_reuse_needs_no_raw_and_preserves_splits_when_budget_changes(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as temporary:
            root = Path(temporary)
            self.fixture(root)
            first = self.execute(self.args(root))
            cache = self.cache(first)
            (root / "raw").rename(root / "unavailable_raw")
            reused = parse_args(["--dataset", "cicddos2019", "--benchmark-dir", str(cache),
                                 "--output-dir", str(root / "out"), "--train-budget", "10", "--chunk", "5",
                                 "--rare-class-policy", "train-only", "--min-free-gib", "0"])
            second = self.execute(reused)
            self.assertEqual(self.assignments(first), self.assignments(second))
            self.assertEqual(self.cache(second), cache)
            self.assertEqual(len(self.assignments(second)), 22)

    def test_modified_cache_is_rejected(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as temporary:
            root = Path(temporary)
            self.fixture(root)
            first = self.execute(self.args(root))
            cache = self.cache(first)
            with closing(sqlite3.connect(cache / "benchmark.sqlite")) as db:
                db.execute("DELETE FROM candidates WHERE identity=(SELECT identity FROM candidates LIMIT 1)")
                db.commit()
            args = parse_args(["--dataset", "cicddos2019", "--benchmark-dir", str(cache)])
            with self.assertRaisesRegex(ValueError, "artifact changed"):
                self.execute(args)

    def test_cli_requires_explicit_full_scan_and_rejects_conflicting_inputs(self):
        for flags in [["--max-rows-per-class", "10"], ["--all-rows", "--max-rows-per-class", "0"],
                      ["--benchmark-dir", "cache", "--all-rows"], ["--benchmark-dir", "cache", "--data-dir", "raw"]]:
            with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                parse_args(["--dataset", "cicddos2019", *flags])


if __name__ == "__main__":
    unittest.main()
