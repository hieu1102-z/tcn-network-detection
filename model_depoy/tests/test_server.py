"""HTTP integration checks with a deterministic in-memory model substitute.

Run from repo root: .venv/Scripts/python.exe -B -m unittest discover -s model_depoy/tests -p test_server.py
All temporary files are created beneath model_depoy, never in model artifacts.
"""
from __future__ import annotations

import csv
import http.client
import io
import json
from pathlib import Path
import sys
import tempfile
import threading
import time
import unittest
from urllib.parse import urlencode

from _bootstrap import APP
import server


FEATURES = ["Flow Duration", "Source Port", "Destination Port", "Protocol",
            "Total Fwd Packets", "Total Backward Packets", "Total Length of Fwd Packets",
            "Total Length of Bwd Packets", "Fwd Packet Length Mean", "Bwd Packet Length Mean",
            "Flow IAT Mean", "Flow IAT Std", "Flow Bytes/s", "Flow Packets/s"]
CATALOG = {"datasets": [{"id": dataset, "name": dataset,
    "models": [{"id": "A2_tcn_attention", "name": "TCN attention", "validation_macro_f1": .9}],
    "features": FEATURES, "metadata_columns": ["Destination IP", "Timestamp"]}
    for dataset in ("cicids2017", "cicddos2019")],
    "limits": {"max_bytes": server.MAX_BYTES, "max_rows": 200000}}


class FakeEngine:
    def __init__(self):
        self.started = threading.Event()
        self.release = threading.Event()
        self.release.set()
        self.calls = []

    def predict(self, csv_path, dataset, model_id, progress):
        self.calls.append((csv_path.read_bytes(), dataset, model_id))
        self.started.set()
        self.release.wait(5)
        if csv_path.read_bytes() == b"FAIL":
            raise ValueError("CSV thiếu cột Destination IP")
        progress(50, "Đang dự đoán")
        records = [{"source_row": i + 2, "flow_id": "=1+1" if i == 0 else f"flow-{i}",
                    "source_ip": "192.0.2.1", "destination_ip": "198.51.100.1",
                    "event_time": "2017-07-07T10:00:00", "predicted_label": "BENIGN",
                    "score": .95, "valid_length": i + 1, "actual_label": ""} for i in range(3)]
        return {"records": records, "rejected": [{"source_row": 9, "reason": "Timestamp không hợp lệ"}],
            "summary": {"input_rows": 3, "processed_rows": 3,
            "rejected_rows": 0, "attack_rows": 0, "benign_rows": 3,
            "processing_seconds": .01, "distribution": {"BENIGN": 3}, "warnings": []}}


class ServerIntegrationTests(unittest.TestCase):
    def setUp(self):
        runtime = APP / "runtime"
        runtime.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="http_test_", dir=runtime)
        self.engine = FakeEngine()
        self.httpd = server.create_server(0, Path(self.temp.name), self.engine, CATALOG)
        self.worker = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.worker.start()

    def tearDown(self):
        self.engine.release.set()
        deadline = time.monotonic() + 5
        while self.httpd.jobs.active and time.monotonic() < deadline:
            time.sleep(.01)
        self.httpd.shutdown()
        self.httpd.server_close()
        self.worker.join(timeout=2)
        self.temp.cleanup()

    def request(self, method, path, data=None, headers=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.httpd.server_port, timeout=5)
        try:
            connection.request(method, path, body=data, headers=headers or {})
            response = connection.getresponse()
            body = response.read()
            return response.status, dict(response.getheaders()), body
        finally:
            connection.close()

    def submit(self, data=b"header\nvalue\n", dataset="cicids2017", model="A2_tcn_attention"):
        status, _, body = self.request("POST", f"/api/jobs?dataset={dataset}&model={model}", data,
                                     {"Content-Type": "application/octet-stream", "X-Filename": "example.csv"})
        return status, json.loads(body)

    def completed(self, job_id):
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            status, _, body = self.request("GET", f"/api/jobs/{job_id}")
            self.assertEqual(status, 200)
            job = json.loads(body)
            if job["status"] in {"completed", "failed"}:
                return job
            time.sleep(.01)
        self.fail("Job did not finish")

    def test_catalog_and_synthetic_sample(self):
        status, headers, body = self.request("GET", "/api/models")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), CATALOG)
        self.assertEqual(headers["X-Content-Type-Options"], "nosniff")
        for dataset in ("cicids2017", "cicddos2019"):
            status, headers, body = self.request("GET", f"/api/sample?dataset={dataset}")
            self.assertEqual(status, 200)
            rows = list(csv.DictReader(io.StringIO(body.decode("utf-8-sig"))))
            self.assertEqual(len(rows), 5)
            self.assertTrue(rows[0]["Flow ID"].startswith("synthetic-"))
            self.assertIn("Protocol", rows[0])
            self.assertNotIn("Label", rows[0])
            self.assertIn("attachment", headers["Content-Disposition"])

    def test_second_server_cannot_listen_on_the_same_port(self):
        duplicate = None
        try:
            with self.assertRaises(OSError):
                duplicate = server.create_server(self.httpd.server_port, Path(self.temp.name) / "duplicate", FakeEngine(), CATALOG)
        finally:
            if duplicate is not None:
                duplicate.live.shutdown()
                duplicate.server_close()

    def test_upload_poll_paginate_and_download_neutralizes_formulas(self):
        status, created = self.submit()
        self.assertEqual(status, 202)
        self.assertRegex(created["id"], r"^[0-9]{8}-[a-f0-9]{12}$")
        job = self.completed(created["id"])
        self.assertEqual(job["status"], "completed")
        self.assertEqual(job["progress"], 100)
        self.assertNotIn("directory", job)
        self.assertNotIn("records", job)
        self.assertEqual(job["summary"]["processed_rows"], 3)
        self.assertEqual(self.engine.calls[0][0], b"header\nvalue\n")
        base = f"/api/jobs/{created['id']}"
        status, _, body = self.request("GET", base + "/results?page=2&page_size=2")
        result = json.loads(body)
        self.assertEqual(status, 200)
        self.assertEqual((result["total"], result["page"], len(result["rows"])), (3, 2, 1))
        self.assertEqual(result["unfiltered_total"], 3)
        self.assertEqual(result["rows"][0]["source_row"], 4)
        status, _, body = self.request("GET", base + "/download")
        self.assertEqual(status, 200)
        rows = list(csv.DictReader(io.StringIO(body.decode("utf-8-sig"))))
        self.assertEqual(rows[0]["flow_id"], "'=1+1")
        self.assertEqual(float(rows[0]["score"]), .95)
        status, _, body = self.request("GET", base + "/rejected")
        self.assertEqual(status, 200)
        rejected = list(csv.DictReader(io.StringIO(body.decode("utf-8-sig"))))
        self.assertEqual(rejected[0]["source_row"], "9")
        self.assertEqual((Path(self.temp.name) / created["id"] / "input.csv").read_bytes(), b"header\nvalue\n")
        status, _, _ = self.request("GET", base + "/results?page=invalid")
        self.assertEqual(status, 400)

    def test_result_filters_match_exact_values_before_paging_without_changing_exports(self):
        original_predict = self.engine.predict
        for dataset, attack in (("cicids2017", "DDoS"), ("cicddos2019", "DrDoS_DNS")):
            with self.subTest(dataset=dataset):
                records = [{"source_row": i + 2, "flow_id": f"filter-{i}",
                            "source_ip": "203.0.113.1", "destination_ip": "203.0.113.2",
                            "event_time": "2026-11-21T10:00:00+00:00", "predicted_label": "BENIGN",
                            "score": .9, "valid_length": 1, "actual_label": ""} for i in range(30)]
                for index, source, destination, label in (
                        (25, "192.0.2.1", "198.51.100.1", attack),
                        (26, "192.0.2.10", "198.51.100.1", attack),
                        (27, "192.0.2.1", "198.51.100.10", attack),
                        (28, "192.0.2.1", "198.51.100.1", "BENIGN"),
                        (29, "192.0.2.1", "198.51.100.1", attack)):
                    records[index].update(source_ip=source, destination_ip=destination, predicted_label=label)

                def predict(*args, **kwargs):
                    result = original_predict(*args, **kwargs)
                    result["records"] = records
                    result["summary"].update(input_rows=30, processed_rows=30, attack_rows=4,
                                             benign_rows=26, distribution={"BENIGN": 26, attack: 4})
                    return result

                self.engine.predict = predict
                status, created = self.submit(dataset=dataset)
                self.assertEqual(status, 202)
                job = self.completed(created["id"])
                base = f"/api/jobs/{created['id']}"

                def results(**parameters):
                    status, _, body = self.request("GET", base + "/results?" + urlencode(parameters))
                    self.assertEqual(status, 200)
                    result = json.loads(body)
                    self.assertEqual(result["unfiltered_total"], 30)
                    return result

                self.assertEqual([row["flow_id"] for row in results()["rows"]],
                                 [f"filter-{i}" for i in range(25)])
                for parameters, indexes in (
                        ({"source_ip": "192.0.2.1"}, [25, 27, 28, 29]),
                        ({"destination_ip": "198.51.100.1"}, [25, 26, 28, 29]),
                        ({"predicted_label": attack}, [25, 26, 27, 29]),
                        ({"source_ip": "192.0.2.1", "destination_ip": "198.51.100.1"}, [25, 28, 29]),
                        ({"source_ip": " 192.0.2.1 ", "destination_ip": " 198.51.100.1 ",
                          "predicted_label": f" {attack} "}, [25, 29]),
                        ({"source_ip": "192.0.2"}, []),
                        ({"destination_ip": "198.51.100"}, []),
                        ({"predicted_label": attack.lower()}, []),
                        ({"source_ip": "192.0.2.1", "destination_ip": "203.0.113.2"}, []),
                        ({"source_ip": "", "destination_ip": " ", "predicted_label": ""}, list(range(25)))):
                    with self.subTest(parameters=parameters):
                        result = results(**parameters)
                        self.assertEqual([row["flow_id"] for row in result["rows"]],
                                         [f"filter-{i}" for i in indexes])
                        self.assertEqual(result["total"], 30 if not any(v.strip() for v in parameters.values())
                                         else len(indexes))
                result = results(source_ip="192.0.2.1", destination_ip="198.51.100.1",
                                 predicted_label=attack, page_size=1, page=2)
                self.assertEqual((result["total"], result["page"], result["page_size"]), (2, 2, 1))
                self.assertEqual(result["rows"][0]["flow_id"], "filter-29")
                status, _, body = self.request("GET", base + "/download?source_ip=192.0.2.1")
                self.assertEqual(status, 200)
                exported = list(csv.DictReader(io.StringIO(body.decode("utf-8-sig"))))
                self.assertEqual(len(exported), 30)
                self.assertEqual({row["flow_id"] for row in exported}, {row["flow_id"] for row in records})
                status, _, body = self.request("GET", base)
                self.assertEqual(status, 200)
                self.assertEqual(json.loads(body)["summary"], job["summary"])

    def test_invalid_dataset_model_and_content_type_do_not_create_jobs(self):
        self.assertEqual(self.submit(dataset="../artifacts")[0], 400)
        self.assertEqual(self.submit(model="not-a-model")[0], 400)
        status, _, _ = self.request("POST", "/api/jobs", b"a", {"Content-Type": "text/csv"})
        self.assertEqual(status, 415)
        self.assertEqual(self.httpd.jobs.jobs, {})

    def test_upload_size_and_empty_body_are_rejected_before_read(self):
        for size in (0, server.MAX_BYTES + 1):
            status, _, _ = self.request("POST", "/api/jobs", b"", {
                "Content-Type": "application/octet-stream", "Content-Length": str(size)})
            self.assertEqual(status, 413)
        self.assertEqual(self.httpd.jobs.jobs, {})

    def test_foreign_origin_and_host_are_forbidden(self):
        status, _, _ = self.request("GET", "/api/models", headers={"Host": "attacker.invalid"})
        self.assertEqual(status, 403)
        status, _, _ = self.request("POST", "/api/jobs", b"", {
            "Content-Type": "application/octet-stream", "Origin": "https://attacker.invalid"})
        self.assertEqual(status, 403)
        self.assertEqual(self.httpd.jobs.jobs, {})

    def test_path_traversal_and_unknown_job_are_not_served(self):
        for path in ("/../artifacts/tcn/file", "/%2e%2e/artifacts", "/server.py",
                     "/api/jobs/" + "a" * 32, "/api/jobs/../../server.py"):
            status, _, _ = self.request("GET", path)
            self.assertEqual(status, 404, path)

    def test_only_one_job_can_run_and_pending_results_are_blocked(self):
        self.engine.release.clear()
        status, created = self.submit()
        self.assertEqual(status, 202)
        self.assertTrue(self.engine.started.wait(2))
        self.assertEqual(self.submit()[0], 409)
        status, _, _ = self.request("GET", f"/api/jobs/{created['id']}/results")
        self.assertEqual(status, 409)
        self.engine.release.set()
        self.assertEqual(self.completed(created["id"])["status"], "completed")
        self.assertEqual(self.submit()[0], 202)

    def test_failed_job_reports_user_error_and_releases_slot(self):
        status, created = self.submit(b"FAIL")
        self.assertEqual(status, 202)
        job = self.completed(created["id"])
        self.assertEqual(job["status"], "failed")
        self.assertIn("Destination IP", job["error"])
        self.assertIsNone(self.httpd.jobs.active)
        status, created = self.submit()
        self.assertEqual(status, 202)
        self.assertEqual(self.completed(created["id"])["status"], "completed")

    def test_sixth_job_prunes_first_job_inside_runtime_only(self):
        ids = []
        for _ in range(6):
            status, created = self.submit()
            self.assertEqual(status, 202)
            ids.append(created["id"])
            self.completed(created["id"])
        self.assertEqual(len(self.httpd.jobs.jobs), 5)
        self.assertEqual(len(set(ids)), 6)
        self.assertIsNone(self.httpd.jobs.snapshot(ids[0]))
        self.assertFalse((Path(self.temp.name) / ids[0]).exists())
        self.assertTrue((Path(self.temp.name) / ids[-1]).exists())

    def test_safe_cell_leaves_numbers_and_neutralizes_spreadsheet_text(self):
        for text in ("=SUM(A1)", " +1", "-2+3", "@SUM(A1)", "\t=1"):
            self.assertTrue(server.safe_cell(text).startswith("'"))
        self.assertEqual(server.safe_cell(-1.5), -1.5)
        self.assertEqual(server.safe_cell("BENIGN"), "BENIGN")


if __name__ == "__main__":
    unittest.main()
