"""Offline CSV demo. Standard-library HTTP only; model dependencies already installed."""
from __future__ import annotations

import sys
sys.dont_write_bytecode = True

import argparse
import csv
from datetime import datetime
import io
import json
import logging
import os
from pathlib import Path
import re
import shutil
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlsplit
import uuid

ROOT = Path(__file__).resolve().parent
# Keep incidental model-library caches inside the only writable application folder.
os.environ.setdefault("TORCH_HOME", str(ROOT / "runtime" / "torch"))
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "runtime" / "matplotlib"))

from catalog import discover
from preflight import Diagnostics
from live import LiveManager, SESSION_ID_PATTERN
from live_history import LiveHistory, HistoryError

MAX_BYTES = 100 * 1024 * 1024
MAX_JOBS = 5
FIELDS = ["source_row", "flow_id", "source_ip", "destination_ip", "event_time",
          "predicted_label", "score", "valid_length", "actual_label", "model_id"]


def safe_cell(value):
    """Prevent spreadsheet formulas in user-controlled metadata on CSV export."""
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


class WorkGate:
    """One model job or capture session at a time, shared by both APIs."""
    def __init__(self):
        self.lock = threading.Lock()
        self.owner = None

    def acquire(self, kind):
        with self.lock:
            if self.owner is not None:
                return False
            self.owner = (uuid.uuid4().hex, kind)
            return self.owner[0]

    def release(self, token):
        with self.lock:
            if self.owner and self.owner[0] == token:
                self.owner = None


class JobManager:
    def __init__(self, run_dir=ROOT / "runtime" / "jobs", engine=None, gate=None):
        self.run_dir = Path(run_dir)
        self.engine = engine
        self.gate = gate or WorkGate()
        self.jobs = {}
        self.lock = threading.RLock()
        self.active = None

    def reserve(self, dataset, model, filename):
        with self.lock:
            if self.active:
                raise RuntimeError("Đang xử lý một CSV. Hãy đợi lượt hiện tại kết thúc.")
            token = self.gate.acquire("csv")
            if not token:
                raise RuntimeError("Đang có phiên Live hoặc job CSV khác. Hãy dừng hoặc đợi hoàn tất.")
            while len(self.jobs) >= MAX_JOBS:
                old_id = next(iter(self.jobs))
                old = self.jobs.pop(old_id)
                shutil.rmtree(old["directory"], ignore_errors=True)
            job_id = f"{datetime.now():%Y%m%d}-{uuid.uuid4().hex[:12]}"
            directory = self.run_dir / job_id
            try:
                directory.mkdir(parents=True)
            except OSError:
                self.gate.release(token)
                raise
            self.jobs[job_id] = {"id": job_id, "status": "queued", "progress": 0,
                "stage": "Đang nhận CSV", "dataset": dataset, "model": model,
                "filename": filename, "directory": directory, "records": [], "token": token}
            self.active = job_id
            return job_id, directory / "input.csv"

    def snapshot(self, job_id):
        with self.lock:
            job = self.jobs.get(job_id)
            if job is None:
                return None
            return {k: v for k, v in job.items() if k not in {"directory", "records", "token"}}

    def fail(self, job_id, message):
        with self.lock:
            self.jobs[job_id].update(status="failed", stage="Không thể xử lý", error=message)
            self.active = None
            self.gate.release(self.jobs[job_id]["token"])

    def launch(self, job_id):
        threading.Thread(target=self._run, args=(job_id,), daemon=True).start()

    def _run(self, job_id):
        job = self.jobs[job_id]
        def progress(percent, message):
            with self.lock:
                job.update(progress=max(0, min(99, int(percent))), stage=message)
        try:
            if self.engine is None:
                from inference import InferenceEngine
                self.engine = InferenceEngine()
            with self.lock:
                job.update(status="running", stage="Đang đọc và kiểm tra CSV")
            result = self.engine.predict(job["directory"] / "input.csv", job["dataset"],
                                         job["model"], progress=progress)
            records = result["records"]
            with (job["directory"] / "predictions.csv").open("w", encoding="utf-8-sig", newline="") as out:
                writer = csv.DictWriter(out, fieldnames=FIELDS, extrasaction="ignore")
                writer.writeheader()
                writer.writerows({k: safe_cell(row.get(k, "")) for k in FIELDS} for row in records)
            with (job["directory"] / "rejected.csv").open("w", encoding="utf-8-sig", newline="") as out:
                writer = csv.DictWriter(out, fieldnames=["source_row", "reason"], extrasaction="ignore")
                writer.writeheader()
                writer.writerows(result.get("rejected", []))
            (job["directory"] / "summary.json").write_text(
                json.dumps(result["summary"], ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
            with self.lock:
                job.update(status="completed", progress=100, stage="Đã hoàn tất",
                           summary=result["summary"], records=records)
                self.active = None
                self.gate.release(job["token"])
        except ValueError as exc:
            self.fail(job_id, str(exc))
        except Exception:
            logging.exception("Inference failed for job %s", job_id)
            self.fail(job_id, "Không thể nạp hoặc chạy model. Xem cửa sổ server để biết chi tiết; không cần cài thêm thư viện.")


def sample_csv(dataset, catalog):
    """Synthetic plumbing fixture, explicitly not a measured accuracy example."""
    spec = next((d for d in catalog["datasets"] if d["id"] == dataset), None)
    if spec is None:
        raise ValueError("Dataset không hợp lệ.")
    numeric = list(spec["features"])
    columns = ["Flow ID", "Source IP", "Destination IP", "Timestamp"] + numeric
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=columns)
    writer.writeheader()
    for i in range(5):
        row = {name: 0 for name in columns}
        row.update({"Flow ID": f"synthetic-{i + 1}", "Source IP": "192.0.2.10",
            "Destination IP": "198.51.100.20",
            "Timestamp": (f"07/07/2017 10:00:0{i}" if dataset == "cicids2017"
                          else f"2018-12-01 10:00:0{i}.000000"),
            "Flow Duration": 1000000, "Source Port": 50000 + i, "Destination Port": 443,
            "Protocol": 6, "Total Fwd Packets": 2, "Total Backward Packets": 1,
            "Total Length of Fwd Packets": 120, "Total Length of Bwd Packets": 60,
            "Fwd Packet Length Mean": 60, "Bwd Packet Length Mean": 60,
            "Flow IAT Mean": 500000, "Flow IAT Std": 0, "Flow Bytes/s": 180,
            "Flow Packets/s": 3})
        writer.writerow(row)
    return buf.getvalue().encode("utf-8-sig")


class Handler(BaseHTTPRequestHandler):
    server_version = "TCNLocal/1.0"

    def send_bytes(self, status, data, content_type, filename=None):
        # Windows can reset a connection with an unread POST body, hiding the
        # useful JSON error from fetch(). Drain only bounded declared uploads.
        remaining = getattr(self, "_body_remaining", 0)
        if status >= 400 and self.command == "POST" and 0 < remaining <= MAX_BYTES:
            try:
                self.connection.settimeout(5)
                while self._body_remaining:
                    block = self.rfile.read(min(1024 * 1024, self._body_remaining))
                    if not block:
                        break
                    self._body_remaining -= len(block)
            except OSError:
                pass
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
        if filename:
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.end_headers()
        try:
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass

    def json(self, status, payload):
        self.send_bytes(status, json.dumps(payload, ensure_ascii=False, allow_nan=False).encode("utf-8"),
                        "application/json; charset=utf-8")

    def send_file(self, path, content_type, filename):
        """Stream an existing result without holding a full history file in RAM."""
        with path.open("rb") as source:
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(os.fstat(source.fileno()).st_size))
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'none'; frame-ancestors 'none'")
            self.end_headers()
            try:
                while block := source.read(64 * 1024):
                    self.wfile.write(block)
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                pass
            except OSError:
                # Headers have already been sent: close a failed transfer rather
                # than append a second JSON response to the download stream.
                self.close_connection = True

    def allowed(self):
        # Reject DNS rebinding / cross-site job submission to this local service.
        expected = f"127.0.0.1:{self.server.server_port}"
        host = self.headers.get("Host", "")
        if host not in {expected, f"localhost:{self.server.server_port}"}:
            self.json(403, {"error": "Chỉ hỗ trợ truy cập từ localhost."})
            return False
        origin = self.headers.get("Origin")
        if origin and origin not in {f"http://{host}"}:
            self.json(403, {"error": "Nguồn truy cập không hợp lệ."})
            return False
        return True

    def do_GET(self):
        if not self.allowed():
            return
        path = urlsplit(self.path)
        query = parse_qs(path.query)
        static = {"/": ("index.html", "text/html; charset=utf-8"),
                  "/app.js": ("app.js", "text/javascript; charset=utf-8"),
                  "/styles.css": ("styles.css", "text/css; charset=utf-8"),
                  "/history.js": ("history.js", "text/javascript; charset=utf-8"),
                  "/static/app.js": ("app.js", "text/javascript; charset=utf-8"),
                  "/static/history.js": ("history.js", "text/javascript; charset=utf-8"),
                  "/static/styles.css": ("styles.css", "text/css; charset=utf-8")}
        if path.path in static:
            filename, mime = static[path.path]
            self.send_bytes(200, (ROOT / "static" / filename).read_bytes(), mime)
        elif path.path == "/api/models":
            self.json(200, self.server.catalog)
        elif path.path == "/api/environment":
            environment = self.server.diagnostics.snapshot()
            environment["active_live"] = self.server.live.snapshot()
            self.json(200, environment)
        elif path.path == "/api/live":
            self.json(200, self.server.live.snapshot())
        elif path.path == "/api/interfaces":
            environment = self.server.diagnostics.snapshot()
            self.json(200, {"interfaces": environment.get("interfaces", []), "capture": environment.get("capture", {})})
        elif path.path == "/api/history/live" or re.fullmatch(
                rf"/api/history/live/({SESSION_ID_PATTERN})(?:/(results|download))?", path.path):
            self.history_get(path.path, query)
        elif match := re.fullmatch(rf"/api/live/({SESSION_ID_PATTERN})(?:/(results|download))?", path.path):
            session_id, action = match.groups()
            try:
                if action == "download":
                    kind = query.get("kind", ["predictions"])[0]
                    output = self.server.live.download_path(session_id, kind)
                    content_type = "application/x-ndjson; charset=utf-8" if kind == "health" else "text/csv; charset=utf-8"
                    self.send_bytes(200, output.read_bytes(), content_type, f"tcn_live_{output.name}")
                elif action == "results":
                    after = max(0, int(query.get("after", ["0"])[0]))
                    limit = max(1, min(500, int(query.get("limit", ["100"])[0])))
                    self.json(200, self.server.live.results(session_id, after=after, limit=limit))
                else:
                    self.json(200, self.server.live.snapshot(session_id))
            except KeyError:
                self.json(404, {"error": "Không tìm thấy phiên Live."})
            except ValueError as exc:
                self.json(400, {"error": str(exc)})
            except (RuntimeError, OSError) as exc:
                self.json(409, {"error": str(exc)})
        elif path.path == "/api/sample":
            dataset = query.get("dataset", [""])[0]
            try:
                data = sample_csv(dataset, self.server.catalog)
                self.send_bytes(200, data, "text/csv; charset=utf-8", f"synthetic_{dataset}.csv")
            except ValueError as exc:
                self.json(400, {"error": str(exc)})
        elif match := re.fullmatch(rf"/api/jobs/({SESSION_ID_PATTERN})(?:/(results|download|rejected))?", path.path):
            job_id, action = match.groups()
            with self.server.jobs.lock:
                snapshot = self.server.jobs.snapshot(job_id)
                job = self.server.jobs.jobs.get(job_id)
                # Read downloads under the same lock as lookup/retention;
                # paginated records stay alive through this local reference.
                rows = job["records"] if job else []
                filename = "predictions.csv" if action == "download" else "rejected.csv"
                data = ((job["directory"] / filename).read_bytes()
                        if job and snapshot["status"] == "completed" and action in {"download", "rejected"}
                        else None)
            if snapshot is None:
                self.json(404, {"error": "Không tìm thấy lượt chạy (chỉ giữ 5 lượt gần nhất mỗi phiên)."})
            elif action is None:
                self.json(200, snapshot)
            elif snapshot["status"] != "completed":
                self.json(409, {"error": "Lượt chạy chưa hoàn tất."})
            elif action in {"download", "rejected"}:
                self.send_bytes(200, data, "text/csv; charset=utf-8", f"tcn_{filename}")
            else:
                try:
                    page = max(1, int(query.get("page", ["1"])[0]))
                    size = max(1, min(100, int(query.get("page_size", ["25"])[0])))
                except ValueError:
                    self.json(400, {"error": "Số trang không hợp lệ."})
                    return
                unfiltered_total = len(rows)
                filters = {name: query.get(name, [""])[0].strip()
                           for name in ("source_ip", "destination_ip", "predicted_label")}
                if any(filters.values()):
                    rows = [row for row in rows if all(not value or row.get(name) == value
                                                       for name, value in filters.items())]
                payload = {"rows": rows[(page - 1)*size:page*size], "total": len(rows),
                           "unfiltered_total": unfiltered_total,
                           "page": page, "page_size": size}
                self.json(200, payload)
        else:
            self.json(404, {"error": "Không tìm thấy địa chỉ."})

    def history_get(self, path, query):
        try:
            page = query.get("page", ["1"])[0]
            size = query.get("page_size", ["25"])[0]
            if path == "/api/history/live":
                self.json(200, self.server.history.list_sessions(page=page, page_size=size))
                return
            match = re.fullmatch(rf"/api/history/live/({SESSION_ID_PATTERN})(?:/(results|download))?", path)
            session_id, action = match.groups()
            if action == "download":
                kind = query.get("kind", ["predictions"])[0]
                output = self.server.history.download_path(session_id, kind)
                content_type = "application/x-ndjson; charset=utf-8" if kind == "health" else "text/csv; charset=utf-8"
                self.send_file(output, content_type, f"tcn_live_{session_id}_{output.name}")
            elif action == "results":
                criteria = {name: query.get(name, [""])[0]
                            for name in ("source_ip", "destination_ip", "predicted_label")}
                self.json(200, self.server.history.results(session_id, page=page, page_size=size, **criteria))
            else:
                self.json(200, self.server.history.detail(session_id))
        except HistoryError as exc:
            self.json(exc.status, {"error": str(exc)})
        except OSError:
            self.json(409, {"error": "Không truy cập được kết quả Live đã lưu. Hãy kiểm tra file/quyền đọc và làm mới lịch sử."})

    def do_POST(self):
        try:
            self._body_remaining = max(0, int(self.headers.get("Content-Length", "0")))
        except ValueError:
            self._body_remaining = 0
        if not self.allowed():
            return
        path = urlsplit(self.path)
        if path.path == "/api/environment/check" or path.path == "/api/live" or re.fullmatch(rf"/api/live/{SESSION_ID_PATTERN}/stop", path.path):
            self.live_post(path.path)
            return
        if path.path != "/api/jobs":
            self.json(404, {"error": "Không tìm thấy địa chỉ."})
            return
        if self.headers.get("Content-Type", "").split(";")[0] != "application/octet-stream":
            self.json(415, {"error": "Hãy gửi nội dung CSV từ giao diện web."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if not 0 < length <= MAX_BYTES:
            self.json(413, {"error": "CSV phải có nội dung và không vượt quá 100 MB."})
            return
        query = parse_qs(path.query)
        dataset, model = query.get("dataset", [""])[0], query.get("model", [""])[0]
        spec = next((d for d in self.server.catalog["datasets"] if d["id"] == dataset), None)
        if spec is None or model not in {m["id"] for m in spec["models"]}:
            self.json(400, {"error": "Dataset hoặc model không hợp lệ."})
            return
        name = unquote(self.headers.get("X-Filename", "upload.csv"))[:200]
        model_status = self.server.diagnostics.snapshot().get("model", {})
        if not model_status.get("ready"):
            self.json(503, {"error": model_status.get("reason", "Model chưa sẵn sàng. Xem kiểm tra môi trường.")})
            return
        try:
            job_id, target = self.server.jobs.reserve(dataset, model, name)
        except (RuntimeError, OSError) as exc:
            self.json(409, {"error": str(exc)})
            return
        try:
            self.connection.settimeout(60)
            remaining = length
            with target.open("wb") as out:
                while remaining:
                    block = self.rfile.read(min(1024 * 1024, remaining))
                    if not block:
                        raise ValueError("Tải CSV chưa hoàn tất. Vui lòng chọn file và thử lại.")
                    out.write(block)
                    remaining -= len(block)
                    self._body_remaining = remaining
            self.server.jobs.launch(job_id)
            self.json(202, {"id": job_id, "status": "queued"})
        except (OSError, ValueError) as exc:
            self.server.jobs.fail(job_id, str(exc))
            self.json(400, {"error": str(exc)})

    def live_post(self, path):
        if self._body_remaining > 16384:
            self.json(413, {"error": "JSON vượt giới hạn 16 KiB."})
            return
        try:
            if self._body_remaining:
                if self.headers.get("Content-Type", "").split(";")[0] != "application/json":
                    raise ValueError("Yêu cầu Content-Type application/json.")
                self.connection.settimeout(10)
                raw = self.rfile.read(self._body_remaining)
                self._body_remaining = 0
                data = json.loads(raw)
                if not isinstance(data, dict):
                    raise ValueError("JSON phải là một object.")
            else:
                data = {}
            if path == "/api/environment/check":
                self.server.diagnostics.refresh()
                self.json(202, self.server.diagnostics.snapshot())
            elif path.endswith("/stop"):
                self.json(200, self.server.live.stop(path.split("/")[3]))
            else:
                model_status = self.server.diagnostics.snapshot().get("model", {})
                if not model_status.get("ready"):
                    self.json(503, {"error": model_status.get("reason", "Model chưa sẵn sàng.")})
                    return
                dataset, model = data.get("dataset"), data.get("model")
                if not isinstance(dataset, str) or not isinstance(model, str):
                    raise ValueError("Dataset/model phải là chuỗi.")
                spec = next((d for d in self.server.catalog["datasets"] if d["id"] == dataset), None)
                if spec is None or model not in {m["id"] for m in spec["models"]}:
                    raise ValueError("Dataset/model không hợp lệ.")
                self.json(202, self.server.live.start(dataset, model, data.get("interface_id", ""), mode=data.get("mode", "predict_experimental")))
        except KeyError:
            self.json(404, {"error": "Không tìm thấy phiên Live."})
        except (ValueError, UnicodeError) as exc:
            self.json(400, {"error": str(exc)})
        except (RuntimeError, OSError) as exc:
            self.json(409, {"error": str(exc)})


class LocalHTTPServer(ThreadingHTTPServer):
    # Windows SO_REUSEADDR can admit a second listener on the same port.
    # Keep normal Unix restart behavior, but reserve the Windows port exclusively.
    allow_reuse_address = os.name != "nt"

    def server_bind(self):
        if os.name == "nt":
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def create_server(port=8765, run_dir=ROOT / "runtime" / "jobs", engine=None, catalog=None):
    server = LocalHTTPServer(("127.0.0.1", port), Handler)
    server.catalog = catalog if catalog is not None else discover()
    gate = WorkGate()
    server.jobs = JobManager(run_dir, engine, gate)
    server.diagnostics = Diagnostics(server.server_port, injected_model=engine is not None)
    server.live = LiveManager(state_root=Path(run_dir).parent / "live", acquire=gate.acquire, release=gate.release,
                              model_check=lambda: server.diagnostics.snapshot().get("model", {}))
    def active_status(session_id):
        with server.live.lock:
            row = server.live.sessions.get(session_id)
            return row["status"] if row else None
    server.history = LiveHistory(server.live.state_root, active_status=active_status)
    return server


def main():
    parser = argparse.ArgumentParser(description="TCN offline CSV demo — không cài thêm thư viện")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        server = create_server(args.port)
    except OSError as exc:
        print(f"Không mở được localhost:{args.port}: {exc}. Dùng --port để chọn cổng khác.", file=sys.stderr)
        return 1
    print(f"TCN demo: http://127.0.0.1:{server.server_port} (PID {os.getpid()})", flush=True)
    print("Dừng bằng Ctrl+C. Mọi đầu ra nằm trong model_depoy/runtime.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        try:
            server.live.shutdown()
        finally:
            server.server_close()
    print(f"\nĐã dừng server (PID {os.getpid()}, localhost:{server.server_port}).", flush=True)


if __name__ == "__main__":
    raise SystemExit(main())
