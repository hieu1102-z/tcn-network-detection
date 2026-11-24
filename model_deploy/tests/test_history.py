"""Persisted Live history: complete, bounded pages without ML or capture access."""
from __future__ import annotations

import csv
import hashlib
import http.client
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.parse import urlencode

from _bootstrap import APP
from live_history import LiveHistory, HistoryError


CURRENT_ID = "20261121-aaaaaaaaaaaa"
LEGACY_ID = "b" * 32
FIELDS = ["cursor", "flow_id", "source_ip", "destination_ip", "event_time", "end_us",
          "predicted_label", "score", "valid_length", "model_id", "close_reason", "dataset",
          "model", "session_status", "session_quality"]


def write_session(root, session_id=CURRENT_ID, count=5005, dataset="cicids2017", legacy=False,
                  status="completed", quality="degraded", summary=True):
    directory = Path(root) / session_id
    directory.mkdir(parents=True)
    attack = "DDoS" if dataset == "cicids2017" else "DrDoS_DNS"
    fields = FIELDS + (["parity_verified"] if legacy else [])
    with (directory / "predictions.csv").open("w", encoding="utf-8-sig", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=fields)
        writer.writeheader()
        for index in range(1, count + 1):
            row = {"cursor": index, "flow_id": f"saved-{index}",
                   "source_ip": "192.0.2.1" if index % 2 else "192.0.2.10",
                   "destination_ip": "198.51.100.1" if index % 3 else "198.51.100.10",
                   "event_time": "2026-11-21T01:00:00+00:00", "end_us": index * 1000,
                   "predicted_label": attack if index % 7 == 0 else "BENIGN", "score": ".91",
                   "valid_length": 16, "model_id": "A2_tcn_attention", "close_reason": "fin",
                   "dataset": dataset, "model": "A2_tcn_attention",
                   "session_status": status, "session_quality": quality}
            if index == count:
                row.update(source_ip="203.0.113.254", destination_ip="198.51.100.254", predicted_label=attack)
            if legacy:
                row["parity_verified"] = "False"
            writer.writerow(row)
    if summary:
        (directory / "summary.json").write_text(json.dumps({"id": session_id, "status": status,
            "dataset": dataset, "model": "A2_tcn_attention", "prediction_count": count,
            "started_at": "2026-11-21T01:00:00+00:00", "ended_at": "2026-11-21T01:03:00+00:00",
            "session_quality": quality, "complete": quality != "degraded"}), encoding="utf-8")
    for filename in ("flows.csv", "rejected_flows.csv", "health.jsonl"):
        (directory / filename).write_text("fixture\n", encoding="utf-8")
    return directory


def file_hashes(root):
    return {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in Path(root).rglob("*") if path.is_file()}


class HistoryReaderTests(unittest.TestCase):
    def setUp(self):
        (APP / "runtime").mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="history-test-", dir=APP / "runtime")
        self.root = Path(self.temp.name) / "live"
        self.history = LiveHistory(self.root)

    def tearDown(self):
        self.temp.cleanup()

    def test_all_rows_after_2000_and_final_page_with_exact_filters_both_datasets(self):
        for session_id, dataset in ((CURRENT_ID, "cicids2017"), (LEGACY_ID, "cicddos2019")):
            with self.subTest(dataset=dataset):
                write_session(self.root, session_id, dataset=dataset, legacy=session_id == LEGACY_ID)
                first = self.history.results(session_id)
                self.assertEqual((first["total"], first["unfiltered_total"], len(first["rows"])), (5005, 5005, 25))
                self.assertEqual(first["rows"][0]["flow_id"], "saved-1")
                middle = self.history.results(session_id, page=81)
                self.assertEqual(middle["rows"][0]["flow_id"], "saved-2001")
                last = self.history.results(session_id, page=51, page_size=100)
                self.assertEqual([row["flow_id"] for row in last["rows"]], [f"saved-{i}" for i in range(5001, 5006)])
                attack = "DDoS" if dataset == "cicids2017" else "DrDoS_DNS"
                filtered = self.history.results(session_id, source_ip=" 203.0.113.254 ",
                    destination_ip="198.51.100.254", predicted_label=f" {attack} ")
                self.assertEqual((filtered["total"], filtered["unfiltered_total"]), (1, 5005))
                self.assertEqual(filtered["rows"][0]["flow_id"], "saved-5005")
                self.assertEqual(filtered["labels"], sorted(["BENIGN", attack]))
                self.assertEqual(sum(filtered["distribution"].values()), 5005)
                exact = self.history.results(session_id, source_ip="192.0.2.1")
                self.assertEqual(exact["total"], 2502)
                for criteria in ({"source_ip": "192.0.2."}, {"destination_ip": "198.51.100."},
                                 {"predicted_label": attack.lower()},
                                 {"source_ip": "203.0.113.254", "destination_ip": "198.51.100.1"}):
                    self.assertEqual(self.history.results(session_id, **criteria)["total"], 0)
                cleared = self.history.results(session_id, source_ip=" ", destination_ip="", predicted_label="")
                self.assertEqual(cleared["total"], 5005)
                self.assertEqual(self.history.results(session_id, page=99999)["rows"], [])

    def test_readers_do_not_mutate_files_and_results_count_actual_rows(self):
        directory = write_session(self.root, count=30)
        summary = directory / "summary.json"
        raw = json.loads(summary.read_text())
        raw["prediction_count"] = 999
        summary.write_text(json.dumps(raw))
        before = file_hashes(self.root)
        self.assertEqual(self.history.detail(CURRENT_ID)["prediction_count"], 999)
        result = self.history.results(CURRENT_ID, page_size=25)
        self.assertEqual(result["total"], 30)
        self.assertEqual(len(result["rows"]), 25)
        self.history.list_sessions()
        for kind in ("predictions", "flows", "rejected", "health"):
            self.assertTrue(self.history.download_path(CURRENT_ID, kind).is_file())
        self.assertEqual(file_hashes(self.root), before)

    def test_metadata_fallback_for_missing_broken_or_invalid_summary(self):
        directory = write_session(self.root, count=1, summary=False, dataset="cicddos2019")
        for raw_summary in (None, "broken-json", '[]', '{"status":[],"prediction_count":0}', '{"duration":NaN}'):
            with self.subTest(summary=raw_summary):
                if raw_summary is not None:
                    (directory / "summary.json").write_text(raw_summary, encoding="utf-8")
                detail = self.history.detail(CURRENT_ID)
                self.assertEqual(detail["dataset"], "cicddos2019")
                self.assertEqual(detail["model"], "A2_tcn_attention")
                self.assertEqual(detail["status"], "unfinished")
                self.assertTrue(detail["estimated_time"])
                self.assertTrue(detail["metadata_warnings"])
                self.assertTrue(detail["readable"])
                self.assertEqual(self.history.results(CURRENT_ID)["total"], 1)

    def test_failed_incomplete_and_degraded_sessions_are_readable(self):
        for index, status in enumerate(("completed", "failed", "incomplete")):
            session_id = f"20261121-{index:012x}"
            write_session(self.root, session_id, count=1, status=status)
            detail = self.history.detail(session_id)
            self.assertTrue(detail["readable"])
            self.assertEqual(detail["status"], status)
            self.assertEqual(detail["session_quality"], "degraded")
            self.assertEqual(self.history.results(session_id)["total"], 1)

    def test_empty_missing_and_malformed_csv_are_isolated(self):
        directory = write_session(self.root, count=0)
        self.assertTrue(self.history.detail(CURRENT_ID)["readable"])
        self.assertEqual(self.history.results(CURRENT_ID)["rows"], [])
        (directory / "predictions.csv").unlink()
        self.assertFalse(self.history.detail(CURRENT_ID)["readable"])
        with self.assertRaises(HistoryError) as missing:
            self.history.results(CURRENT_ID)
        self.assertEqual(missing.exception.status, 404)
        for raw in ("", "nonsense\n", "flow_id,flow_id,predicted_label\na,b,BENIGN\n",
                    "flow_id,predicted_label\na,BENIGN,extra\n",
                    'flow_id,predicted_label\na,BENIGN\n"unfinished,BENIGN'):
            with self.subTest(csv=raw):
                (directory / "predictions.csv").write_text(raw, encoding="utf-8")
                with self.assertRaises(HistoryError) as malformed:
                    self.history.results(CURRENT_ID)
                self.assertEqual(malformed.exception.status, 422)
                self.assertEqual(self.history.list_sessions()["total"], 1)

    def test_running_or_finalizing_sessions_block_reading_downloads_but_have_metadata(self):
        directory = write_session(self.root, count=1)
        for busy in ("running", "stopping"):
            history = LiveHistory(self.root, active_status=lambda session_id: busy)
            self.assertFalse(history.detail(CURRENT_ID)["readable"])
            self.assertEqual(history.list_sessions()["sessions"][0]["status"], busy)
            for action in (lambda: history.results(CURRENT_ID), lambda: history.download_path(CURRENT_ID)):
                with self.assertRaises(HistoryError) as blocked:
                    action()
                self.assertEqual(blocked.exception.status, 409)
        (directory / "predictions.finalizing").write_text("being-finalized")
        (directory / "summary.json").unlink()
        self.assertFalse(self.history.detail(CURRENT_ID)["readable"])
        with self.assertRaises(HistoryError) as blocked:
            self.history.results(CURRENT_ID)
        self.assertEqual(blocked.exception.status, 409)

    def test_terminal_failed_or_incomplete_sessions_allow_saved_csv_with_stale_temporary_files(self):
        for index, status in enumerate(("completed", "failed", "incomplete")):
            with self.subTest(status=status):
                session_id = f"20261121-{index:012x}"
                directory = write_session(self.root, session_id, count=1, status=status)
                for temporary in ("predictions.finalizing", "flows.finalizing", "rejected_flows.finalizing"):
                    (directory / temporary).write_text("partial temporary content", encoding="utf-8")
                before = file_hashes(directory)
                # A fresh reader has no in-memory knowledge of the stopped capture.
                history = LiveHistory(self.root)
                detail = history.detail(session_id)
                self.assertTrue(detail["readable"])
                self.assertEqual(detail["status"], status)
                self.assertTrue(any(".finalizing" in warning for warning in detail["metadata_warnings"]))
                self.assertEqual(history.results(session_id)["total"], 1)
                self.assertEqual(history.download_path(session_id).read_bytes(), (directory / "predictions.csv").read_bytes())
                self.assertEqual(file_hashes(directory), before)
                # An actually active callback always wins over a stale terminal summary.
                active = LiveHistory(self.root, active_status=lambda session_id: "running")
                self.assertFalse(active.detail(session_id)["readable"])
                with self.assertRaises(HistoryError) as blocked:
                    active.results(session_id)
                self.assertEqual(blocked.exception.status, 409)

    def test_current_terminal_status_allows_stale_temporary_without_summary(self):
        directory = write_session(self.root, count=1, summary=False)
        (directory / "predictions.finalizing").write_text("stale", encoding="utf-8")
        before = file_hashes(directory)
        history = LiveHistory(self.root, active_status=lambda session_id: "incomplete")
        detail = history.detail(CURRENT_ID)
        self.assertTrue(detail["readable"])
        self.assertEqual(detail["status"], "incomplete")
        self.assertTrue(any(".finalizing" in warning for warning in detail["metadata_warnings"]))
        self.assertEqual(history.results(CURRENT_ID)["total"], 1)
        self.assertEqual(file_hashes(directory), before)

    def test_listing_sorted_paged_and_invalid_parameters(self):
        self.assertEqual(self.history.list_sessions()["total"], 0)
        for index in range(27):
            session_id = f"20261121-{index:012x}"
            directory = write_session(self.root, session_id, count=0)
            data = json.loads((directory / "summary.json").read_text())
            data["started_at"] = f"2026-11-21T01:00:{index:02d}+00:00"
            (directory / "summary.json").write_text(json.dumps(data))
        first = self.history.list_sessions()
        self.assertEqual(first["total"], 27)
        self.assertEqual(len(first["sessions"]), 25)
        self.assertEqual(first["sessions"][0]["id"], "20261121-00000000001a")
        self.assertNotIn("summary", first["sessions"][0])
        self.assertEqual(len(self.history.list_sessions(page=2)["sessions"]), 2)
        for parameters in ({"page": "bad"}, {"page": 0}, {"page_size": 2000}, {"page_size": 10}):
            with self.assertRaises(HistoryError):
                self.history.list_sessions(**parameters)
        for bad_id in ("../../secret", "..", "20261121-INVALID", "a" * 31):
            with self.assertRaises(HistoryError):
                self.history.detail(bad_id)
        with self.assertRaises(HistoryError):
            self.history.download_path("20261121-000000000000", "../summary.json")

    def test_escaped_session_and_file_symlinks_are_not_exposed(self):
        outside = Path(self.temp.name) / "outside"
        directory = write_session(outside, count=1)
        self.root.mkdir(exist_ok=True)
        try:
            (self.root / CURRENT_ID).symlink_to(directory, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("Current account cannot create filesystem symlinks")
        self.assertEqual(self.history.list_sessions()["total"], 0)
        with self.assertRaises(HistoryError):
            self.history.results(CURRENT_ID)
        (self.root / CURRENT_ID).unlink()
        inside = write_session(self.root, count=1)
        (inside / "predictions.csv").unlink()
        (inside / "predictions.csv").symlink_to(directory / "predictions.csv")
        self.assertFalse(self.history.detail(CURRENT_ID)["files"]["predictions"])
        with self.assertRaises(HistoryError):
            self.history.download_path(CURRENT_ID)

    def test_history_import_and_saved_result_read_with_site_packages_disabled(self):
        write_session(self.root, count=1)
        code = """
import sys
sys.path.insert(0, sys.argv[1])
from live_history import LiveHistory
history = LiveHistory(sys.argv[2])
assert history.results(sys.argv[3])['total'] == 1
assert not any(name in sys.modules for name in ('torch','numpy','pandas','scipy','sklearn','joblib','inference','capture_backend'))
"""
        result = subprocess.run([sys.executable, "-X", "utf8", "-B", "-S", "-c", code,
            str(APP), str(self.root), CURRENT_ID], capture_output=True, text=True, encoding="utf-8", timeout=15)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


class HistoryHTTPTests(unittest.TestCase):
    def setUp(self):
        import server
        from test_server import FakeEngine, CATALOG
        (APP / "runtime").mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="history-http-", dir=APP / "runtime")
        self.run = Path(self.temp.name) / "jobs"
        self.httpd = server.create_server(0, self.run, FakeEngine(), CATALOG)
        self.worker = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.worker.start()
        self.root = self.run.parent / "live"
        self.directory = write_session(self.root, count=5005)

    def tearDown(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.worker.join(2)
        self.temp.cleanup()

    def request(self, path):
        connection = http.client.HTTPConnection("127.0.0.1", self.httpd.server_port, timeout=10)
        try:
            connection.request("GET", path)
            response = connection.getresponse()
            return response.status, dict(response.getheaders()), response.read()
        finally:
            connection.close()

    def test_restart_empty_memory_no_model_history_routes_and_streamed_downloads(self):
        self.assertEqual(self.httpd.live.sessions, {})
        self.httpd.diagnostics.data["model"] = {"ready": False, "status": "unavailable", "reason": "Thiếu torch"}
        base = "/api/history/live"
        status, _, body = self.request(base)
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["sessions"][0]["id"], CURRENT_ID)
        status, _, body = self.request(base + "/" + CURRENT_ID)
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(body)["readable"])
        status, _, body = self.request(base + "/" + CURRENT_ID + "/results?page=51&page_size=100")
        result = json.loads(body)
        self.assertEqual(status, 200)
        self.assertEqual((result["total"], len(result["rows"])), (5005, 5))
        self.assertEqual(result["rows"][-1]["flow_id"], "saved-5005")
        query = urlencode({"source_ip": " 203.0.113.254 ", "destination_ip": "198.51.100.254", "predicted_label": "DDoS"})
        status, _, body = self.request(base + "/" + CURRENT_ID + "/results?" + query)
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["total"], 1)
        before = file_hashes(self.root)
        for kind, filename in (("predictions", "predictions.csv"), ("flows", "flows.csv"),
                               ("rejected", "rejected_flows.csv"), ("health", "health.jsonl")):
            status, headers, raw = self.request(base + "/" + CURRENT_ID + "/download?kind=" + kind)
            self.assertEqual(status, 200)
            self.assertEqual(raw, (self.directory / filename).read_bytes())
            self.assertEqual(int(headers["Content-Length"]), len(raw))
            self.assertIn("attachment", headers["Content-Disposition"])
        self.assertEqual(file_hashes(self.root), before)
        self.assertEqual(self.httpd.jobs.jobs, {})
        self.assertIsNone(self.httpd.jobs.gate.owner)
        for path in (base + "/../server.py", base + "/" + "f" * 32,
                     base + "/" + CURRENT_ID + "/download?kind=../../server.py"):
            self.assertIn(self.request(path)[0], {400, 404})
        self.assertEqual(self.request(base + "?page_size=2000")[0], 400)

    def test_current_session_and_finalization_guard_without_acquiring_gate(self):
        base = "/api/history/live/" + CURRENT_ID
        token = self.httpd.jobs.gate.acquire("live")
        self.httpd.live.sessions[CURRENT_ID] = {"status": "running"}
        try:
            status, _, body = self.request(base)
            self.assertEqual(status, 200)
            self.assertFalse(json.loads(body)["readable"])
            self.assertEqual(self.request(base + "/results")[0], 409)
            self.assertEqual(self.request(base + "/download")[0], 409)
            self.assertEqual(self.httpd.jobs.gate.owner, (token, "live"))
        finally:
            self.httpd.jobs.gate.release(token)
            self.httpd.live.sessions.clear()
        (self.directory / "predictions.finalizing").write_text("unfinished")
        (self.directory / "summary.json").unlink()
        self.assertEqual(self.request(base + "/results")[0], 409)


if __name__ == "__main__":
    unittest.main()
