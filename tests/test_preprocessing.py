"""Dataset mapping, class weights and preprocessing CLI defaults."""

from pathlib import Path
import sys
import unittest

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.preprocess import parse_args
from src.preprocessing import get_dataset
from src.preprocessing.common import canonical_labels, class_weights


class PreprocessingTests(unittest.TestCase):
    def test_dataset_labels(self):
        spec = get_dataset("cicids2017")
        labels = canonical_labels(pd.Series(["BENIGN", "Web Attack \ufffd XSS", "DoS Hulk"]), spec)
        self.assertEqual(labels.tolist(), ["BENIGN", "Web Attack - XSS", "DoS Hulk"])
        self.assertEqual(len(spec.labels), 15)
        self.assertEqual(len(get_dataset("cicddos2019").labels), 13)
        for unknown in [None, "", "NEW_ATTACK", "DrDoS_DNS"]:
            with self.assertRaisesRegex(ValueError, "unknown labels"):
                canonical_labels(pd.Series([unknown]), spec)

    def test_weights_report_only_observed_classes(self):
        self.assertEqual(class_weights({"BENIGN": 9, "Bot": 3, "Heartbleed": 0}), {"BENIGN": 2 / 3, "Bot": 2})

    def test_default_budget_and_split_ratios(self):
        args = parse_args(["--dataset", "cicids2017"])
        self.assertEqual(args.train_budget, 50_000)
        self.assertEqual(args.ratios, (0.70, 0.15, 0.15))


if __name__ == "__main__":
    unittest.main()
