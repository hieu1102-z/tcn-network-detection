"""Summary refresh must use saved results and leave original experiment files intact."""

import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


SPEC = importlib.util.spec_from_file_location(
    "tcn_summary", Path(__file__).resolve().parents[1] / "src/baseline/tcn_summary.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class TCNSummaryTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.run = Path(self.temporary.name)
        self.variants = [
            {"id": "A0", "readout": "last", "loss": "ce"},
            {"id": "A1", "readout": "last", "loss": "weighted_ce"},
            {"id": "A2", "readout": "attention_last", "loss": "weighted_ce"},
        ]
        self.write_json(self.run / "config.json", {"models": self.variants})
        with (self.run / "validation_comparison.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=["model_id", "readout", "loss", "validation_macro_f1"])
            writer.writeheader()
            for i, variant in enumerate(self.variants):
                writer.writerow({"model_id": variant["id"], "readout": variant["readout"],
                                 "loss": variant["loss"], "validation_macro_f1": 0.7 + i * 0.05})
                (self.run / variant["id"]).mkdir()
        self.write_json(self.run / "run_status.json", {"status": "validation_completed"})

    @staticmethod
    def write_json(path, value):
        path.write_text(json.dumps(value), encoding="utf-8")

    def add_test_result(self, model_id, score):
        model = self.run / model_id
        (model / "best_model.pt").write_bytes(b"test fixture, never deserialize")
        digest = hashlib.sha256((model / "best_model.pt").read_bytes()).hexdigest()
        self.write_json(model / "test_protocol.json", {"checkpoint_sha256": digest})
        self.write_json(model / "test_metrics.json", {
            "macro_f1": score, "accuracy": 0.9, "weighted_f1": 0.89, "fpr_benign": 0.01})

    def snapshots(self):
        return {p.relative_to(self.run): p.read_bytes() for p in self.run.rglob("*") if p.is_file()}

    def test_before_test_keeps_pending_and_validation_deltas(self):
        rows, deltas = MODULE.refresh_tcn_summary(self.run)
        self.assertEqual([row["test_status"] for row in rows], ["not_evaluated"] * 3)
        self.assertTrue(all(row["test_macro_f1"] == "" for row in rows))
        self.assertAlmostEqual(deltas["delta_validation_macro_f1_A2_minus_A0"], 0.1)
        self.assertFalse(any(key.startswith("delta_test_") for key in deltas))

    def test_completed_refresh_is_idempotent_and_preserves_sources(self):
        for model_id, score in [("A0", 0.75), ("A1", 0.73), ("A2", 0.81)]:
            self.add_test_result(model_id, score)
        original = self.snapshots()
        rows, deltas = MODULE.refresh_tcn_summary(self.run)
        self.assertTrue(all(row["test_status"] == "completed" for row in rows))
        self.assertAlmostEqual(deltas["delta_test_macro_f1_A1_minus_A0"], -0.02)
        self.assertAlmostEqual(deltas["delta_test_macro_f1_A2_minus_A1"], 0.08)
        self.assertAlmostEqual(deltas["delta_test_macro_f1_A2_minus_A0"], 0.06)
        for path, content in original.items():
            self.assertEqual((self.run / path).read_bytes(), content)
        first_refresh = self.snapshots()
        MODULE.refresh_tcn_summary(self.run)
        self.assertEqual(first_refresh, self.snapshots())

    def test_partial_test_only_emits_available_pair(self):
        self.add_test_result("A0", 0.75)
        self.add_test_result("A1", 0.73)
        rows, deltas = MODULE.refresh_tcn_summary(self.run)
        self.assertEqual(rows[2]["test_status"], "not_evaluated")
        self.assertIn("delta_test_macro_f1_A1_minus_A0", deltas)
        self.assertNotIn("delta_test_macro_f1_A2_minus_A1", deltas)

    def test_changed_checkpoint_refuses_to_overwrite_summaries(self):
        self.add_test_result("A0", 0.75)
        MODULE.refresh_tcn_summary(self.run)
        (self.run / "A0/best_model.pt").write_bytes(b"changed")
        before = self.snapshots()
        with self.assertRaisesRegex(ValueError, "Checkpoint changed"):
            MODULE.refresh_tcn_summary(self.run)
        self.assertEqual(before, self.snapshots())

    def test_orphan_metrics_refuses_to_mark_test_complete(self):
        self.add_test_result("A0", 0.75)
        (self.run / "A0/test_protocol.json").unlink()
        before = self.snapshots()
        with self.assertRaisesRegex(ValueError, "Incomplete test artifacts"):
            MODULE.refresh_tcn_summary(self.run)
        self.assertEqual(before, self.snapshots())

    def test_invalid_metric_does_not_publish_summary(self):
        self.add_test_result("A0", float("nan"))
        before = self.snapshots()
        with self.assertRaisesRegex(ValueError, "Invalid metric"):
            MODULE.refresh_tcn_summary(self.run)
        self.assertEqual(before, self.snapshots())


if __name__ == "__main__":
    unittest.main()
