"""No-dependency diagnostics, source-free packaging, and HTTP capability gates."""
import http.client
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch
import zipfile

from _bootstrap import APP


class RuntimeTests(unittest.TestCase):
    def test_server_import_without_site_packages_or_model_imports(self):
        code = """
import sys
sys.path.insert(0, sys.argv[1])
import server, preflight, capture_backend, live, catalog
assert not any(name in sys.modules for name in ('torch','numpy','pandas','scipy','sklearn','joblib','inference'))
assert len(catalog.discover()['datasets']) == 2
print('stdlib startup OK')
"""
        result = subprocess.run([sys.executable, "-X", "utf8", "-B", "-S", "-c", code, str(APP)],
                                cwd=APP.parent, capture_output=True, text=True, encoding="utf-8", timeout=20)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_missing_model_dependencies_are_reported_without_install(self):
        import preflight
        with patch.object(preflight.importlib.metadata, "version", side_effect=preflight.importlib.metadata.PackageNotFoundError("missing")):
            report = preflight.model_worker()
        self.assertFalse(report["ready"])
        self.assertEqual(report["status"], "unavailable")
        self.assertEqual(len(report["packages"]), 6)

    def test_other_versions_are_not_silently_certified(self):
        import preflight
        with patch.object(preflight.importlib.metadata, "version", return_value="0.0.0"), patch.object(preflight.importlib, "import_module"):
            report = preflight.model_worker()
        self.assertFalse(report["ready"])
        self.assertEqual(report["status"], "unverified_versions")

    def test_zip_excludes_personal_runtime_and_preserves_bundle_bytes(self):
        from package_portable import build
        runtime = APP / "runtime"
        runtime.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="zip-test-", dir=runtime) as temp:
            result = build(Path(temp) / "portable.zip")
            with zipfile.ZipFile(result["archive"]) as archive:
                names = archive.namelist()
                self.assertTrue(all(name.startswith("model_depoy/") for name in names))
                self.assertFalse(any(set(name.split("/")) & {"runtime", "dist", ".venv", "__pycache__"} for name in names))
                for relative in ("bundles/cicids2017/A2_tcn_attention/best_model.pt", "bundles/cicddos2019/preprocessor.pkl"):
                    self.assertEqual(archive.read("model_depoy/" + relative), (APP / relative).read_bytes())
                self.assertIn("model_depoy/start.sh", names)
                self.assertNotIn("model_depoy/feature_validation.json", names)
                self.assertIn("model_depoy/docs/README.md", names)
                self.assertIn("model_depoy/docs/DEPLOYMENT.md", names)
                self.assertIn("model_depoy/tests/test_capture.py", names)
                self.assertIn("model_depoy/tests/test_frontend.js", names)
                self.assertIn("model_depoy/tests/_bootstrap.py", names)
                self.assertFalse(any(name.count("/") == 1 and (name.endswith(".md") or name.split("/")[-1].startswith("test_")) for name in names))

    def test_http_model_missing_keeps_web_and_metadata(self):
        import server
        from test_server import CATALOG, FakeEngine
        with tempfile.TemporaryDirectory(prefix="runtime-http-", dir=APP / "runtime") as temp:
            httpd = server.create_server(0, Path(temp), FakeEngine(), CATALOG)
            httpd.diagnostics.data["model"] = {"ready": False, "status": "unavailable", "reason": "Thiếu torch"}
            worker = threading.Thread(target=httpd.serve_forever, daemon=True)
            worker.start()
            def request(method, path, body=None, content_type=None):
                connection = http.client.HTTPConnection("127.0.0.1", httpd.server_port, timeout=10)
                try:
                    headers = {"Content-Type": content_type} if content_type else {}
                    connection.request(method, path, body=body, headers=headers)
                    response = connection.getresponse()
                    return response.status, response.read()
                finally:
                    connection.close()
            try:
                self.assertEqual(request("GET", "/")[0], 200)
                self.assertEqual(request("GET", "/api/models")[0], 200)
                code, raw = request("GET", "/api/environment")
                self.assertFalse(json.loads(raw)["model"]["ready"])
                self.assertEqual(request("GET", "/api/interfaces")[0], 200)
                self.assertEqual(request("POST", "/api/jobs?dataset=cicids2017&model=A2_tcn_attention", b"x", "application/octet-stream")[0], 503)
                self.assertEqual(request("POST", "/api/live", json.dumps({"dataset": "cicids2017", "model": "A2_tcn_attention", "interface_id": "eth0"}), "application/json")[0], 503)
                self.assertIsNone(httpd.jobs.active)
            finally:
                httpd.shutdown()
                httpd.server_close()
                worker.join(2)

    def test_shared_work_gate_excludes_csv_and_live(self):
        from server import WorkGate
        gate = WorkGate()
        token = gate.acquire("live")
        self.assertTrue(token)
        self.assertFalse(gate.acquire("csv"))
        gate.release("wrong-token")
        self.assertFalse(gate.acquire("csv"))
        gate.release(token)
        self.assertTrue(gate.acquire("csv"))

    def test_experimental_http_lifecycle_and_download_metadata(self):
        self._assert_live_http("cicids2017")

    def test_cicddos_http_lifecycle_and_download_metadata(self):
        self._assert_live_http("cicddos2019")

    def test_degraded_http_capture_keeps_running_and_exports_rejections(self):
        for dataset in ("cicids2017", "cicddos2019"):
            with self.subTest(dataset=dataset):
                self._assert_live_http(dataset, degraded=True)

    def _assert_live_http(self, dataset, degraded=False):
        import csv
        import io
        import time
        import server
        from test_server import CATALOG, FakeEngine
        from test_live import FakeBackend, FakeHandle, FakePredictor, packet
        with tempfile.TemporaryDirectory(prefix="experimental-http-", dir=APP / "runtime") as temp:
            httpd = server.create_server(0, Path(temp) / "jobs", FakeEngine(), CATALOG)
            httpd.diagnostics.data["model"] = {"ready": True, "smoke": [{"dataset": dataset, "model": "A2_tcn_attention"}]}
            packets = [packet(1_000_000), packet(2_000_000, True)]
            if degraded:
                packets.extend([packet(3_000_000), packet(3_000_000, True)])
            backend = FakeBackend(FakeHandle(packets, dropped=316 if degraded else 0))
            httpd.live.backend_factory = lambda: backend
            loaded = []
            def make_predictor(selected_dataset, selected_model):
                loaded.append((selected_dataset, selected_model))
                return FakePredictor()
            httpd.live.engine_factory = make_predictor
            worker = threading.Thread(target=httpd.serve_forever, daemon=True)
            worker.start()
            def request(method, path, data=None, binary=False):
                connection = http.client.HTTPConnection("127.0.0.1", httpd.server_port, timeout=10)
                try:
                    connection.request(method, path, data if binary else json.dumps(data) if data is not None else None,
                                       {"Content-Type": "application/octet-stream" if binary else "application/json"} if data is not None else {})
                    response = connection.getresponse()
                    return response.status, response.read()
                finally:
                    connection.close()
            payload = {"dataset": dataset, "model": "A2_tcn_attention", "interface_id": "test"}
            try:
                with patch("live.platform.system", return_value="Windows"), patch("live.platform.machine", return_value="AMD64"):
                    code, raw = request("GET", "/api/environment")
                    self.assertEqual(code, 200)
                    self.assertNotIn("parity", json.loads(raw))
                    code, raw = request("POST", "/api/live", payload)
                    self.assertEqual(code, 202, raw)
                    session_id = json.loads(raw)["id"]
                    self.assertRegex(session_id, r"^[0-9]{8}-[a-f0-9]{12}$")
                    from datetime import datetime
                    self.assertEqual(session_id[:8], datetime.fromisoformat(json.loads(raw)["started_at"]).astimezone().strftime("%Y%m%d"))
                    self.assertEqual(request("GET", f"/api/live/{session_id}")[0], 200)
                    deadline = time.monotonic() + 5
                    while time.monotonic() < deadline and httpd.live.snapshot(session_id)["prediction_count"] == 0:
                        time.sleep(.01)
                    self.assertEqual(httpd.live.snapshot(session_id)["prediction_count"], 1)
                    if degraded:
                        deadline = time.monotonic() + 5
                        while time.monotonic() < deadline and not httpd.live.snapshot(session_id)["skipped_flows"]:
                            time.sleep(.01)
                        state = httpd.live.snapshot(session_id)
                        self.assertEqual((state["status"], state["session_quality"], state["drops"]), ("running", "degraded", 316))
                    self.assertEqual(request("GET", f"/api/live/{session_id}/download?kind=rejected")[0], 409)
                    self.assertEqual(request("POST", f"/api/jobs?dataset={dataset}&model=A2_tcn_attention", b"header\nvalue\n", binary=True)[0], 409)
                    self.assertEqual(request("POST", f"/api/live/{session_id}/stop", {})[0], 200)
                    deadline = time.monotonic() + 5
                    while time.monotonic() < deadline and httpd.live.snapshot(session_id)["status"] not in {"completed", "failed", "incomplete"}:
                        time.sleep(.01)
                    code, raw = request("GET", f"/api/live/{session_id}/results")
                    self.assertEqual(code, 200)
                    record = json.loads(raw)["rows"][0]
                    self.assertEqual(record["mode"], "predict_experimental")
                    self.assertEqual(record["dataset"], dataset)
                    self.assertEqual(loaded, [(dataset, "A2_tcn_attention")])
                    self.assertNotIn("parity_verified", record)
                    for kind in ("predictions", "flows"):
                        code, raw = request("GET", f"/api/live/{session_id}/download?kind={kind}")
                        self.assertEqual(code, 200, raw)
                        rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
                        self.assertEqual(rows[0]["session_quality"], "degraded" if degraded else "no_reported_loss")
                        self.assertEqual(rows[0]["mode"], "predict_experimental")
                        self.assertEqual(rows[0]["dataset"], dataset)
                        self.assertNotIn("parity_verified", rows[0])
                    code, raw = request("GET", f"/api/live/{session_id}/download?kind=rejected")
                    self.assertEqual(code, 200, raw)
                    rejected_rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
                    self.assertEqual(len(rejected_rows), 1 if degraded else 0)
                    if degraded:
                        self.assertEqual(rejected_rows[0]["reason"], "invalid_duration")
                        self.assertEqual(rejected_rows[0]["dataset"], dataset)
                        self.assertEqual(rejected_rows[0]["session_status"], "completed")
                        self.assertEqual(rejected_rows[0]["session_quality"], "degraded")
                    self.assertEqual(request("GET", f"/api/live/{session_id}/download?kind=unknown")[0], 400)
                    code, raw = request("POST", "/api/live", {**payload, "mode": "predict"})
                    self.assertEqual(code, 202, raw)
                    self.assertEqual(json.loads(raw)["mode"], "predict_experimental")
                    self.assertNotEqual(json.loads(raw)["id"], session_id)
            finally:
                httpd.live.shutdown()
                httpd.shutdown()
                httpd.server_close()
                worker.join(2)


if __name__ == "__main__":
    unittest.main()
