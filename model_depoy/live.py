"""Bounded local capture sessions. No packet payload is written to disk.

Importing this module does not import model libraries or open a capture handle.
"""
from collections import Counter, deque
import csv
from datetime import datetime, timezone
import heapq
import json
import math
from pathlib import Path
import platform
import queue
import re
import struct
import threading
import time
import uuid
from resource_usage import ResourceSampler, latency_summary
from flow_extractor import CONTRACT

APP = Path(__file__).resolve().parent
QUEUE_BYTES = 32 * 1024 * 1024
MAX_STATES = 10_000
MAX_RESULTS = 2_000
WATERMARK_US = 121 * 1_000_000
PACKET_REORDER_US = 1_000_000
TERMINAL = {"completed", "incomplete", "failed"}
# New folders sort by local start date; accept existing UUID-only session IDs.
SESSION_ID_PATTERN = r"(?:[0-9]{8}-[a-f0-9]{12}|[a-f0-9]{32})"
SESSION_FIELDS = ["mode", "dataset", "model", "feature_contract", "session_status", "session_quality"]
PREDICTION_FIELDS = ["cursor", "flow_id", "source_ip", "destination_ip", "event_time", "end_us",
    "predicted_label", "score", "valid_length", "model_id", "close_reason", "emitted_at", "latency_ms",
    "detection_latency_ms", "inference_batch_ms"] + SESSION_FIELDS
FLOW_FIELDS = ["Flow ID", "Source IP", "Destination IP", "event_time", "Flow Duration", "Source Port",
    "Destination Port", "Total Fwd Packets", "Total Backward Packets", "Total Length of Fwd Packets",
    "Total Length of Bwd Packets", "Fwd Packet Length Mean", "Bwd Packet Length Mean", "Flow IAT Mean",
    "Flow IAT Std", "Flow Bytes/s", "Flow Packets/s", "Protocol", "start_us", "end_us", "close_reason"] + SESSION_FIELDS
REJECTION_FIELDS = ["flow_id", "flow_index", "event_time", "reason", "detail", "rejected_at"] + SESSION_FIELDS


def _timestamp():
    return datetime.now(timezone.utc).isoformat()


def _csv_safe(value):
    if isinstance(value, float) and not math.isfinite(value):
        return ""
    return "'" + value if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")) else value


def _default_backend():
    from capture_backend import CaptureBackend
    return CaptureBackend()


def _default_engine(dataset, model):
    from stream_inference import StreamPredictor
    return StreamPredictor(dataset, model)


def _default_model_check():
    from preflight import isolated_model_check
    return isolated_model_check()


def session_metadata(row, status=None):
    status = status or row["status"]
    quality = ("incomplete" if status in {"incomplete", "failed"} else "degraded" if row.get("warning_counts")
               else "no_reported_loss" if status == "completed" else "provisional")
    return {"mode": row["mode"], "dataset": row["dataset"], "model": row["model"],
            "feature_contract": CONTRACT,
            "session_status": status, "session_quality": quality}


class LiveManager:
    def __init__(self, state_root=None, engine_factory=None, backend_factory=None,
                 acquire=None, release=None, clock=None, queue_limit=QUEUE_BYTES, model_check=None):
        self.state_root = Path(state_root) if state_root else APP / "runtime" / "live"
        self.engine_factory = engine_factory or _default_engine
        self.backend_factory = backend_factory or _default_backend
        self.model_check = model_check or _default_model_check
        self.acquire = acquire or (lambda kind: uuid.uuid4().hex)
        self.release = release or (lambda token: None)
        self.clock = clock or time.time
        self.queue_limit = queue_limit
        self.lock = threading.RLock()
        self.sessions = {}
        self.active = None

    def start(self, dataset, model, interface_id, mode="predict_experimental"):
        if not isinstance(mode, str) or mode not in {"predict", "predict_experimental"}:
            raise ValueError("Chế độ Live không hợp lệ.")
        # The old API spelling is an alias for the same course-project demo.
        mode = "predict_experimental"
        if dataset not in {"cicids2017", "cicddos2019"} or model not in {
                "A0_tcn_last_ce", "A1_tcn_last", "A2_tcn_attention"}:
            raise ValueError("Dataset hoặc model không hợp lệ.")
        if not isinstance(interface_id, str) or not interface_id or len(interface_id) > 512:
            raise ValueError("Hãy chọn một interface hợp lệ.")
        backend = self.backend_factory()
        probe = backend.probe()
        if not probe.get("available") or probe.get("permission") != "not_restricted":
            raise ValueError(probe.get("reason") or "Backend capture chưa khả dụng.")
        expected_backend = {"Windows": "npcap", "Linux": "libpcap"}.get(platform.system())
        if (not expected_backend or platform.machine().lower() not in {"amd64", "x86_64"}
                or struct.calcsize("P") != 8 or probe.get("backend") != expected_backend):
            raise ValueError("Live hỗ trợ Windows x64 / Npcap hoặc Linux x86_64 / libpcap với Python 64-bit.")
        readiness = self.model_check()
        smoke = readiness.get("smoke", [])
        if not readiness.get("ready") or not any(item.get("dataset") == dataset and item.get("model") == model for item in smoke):
            raise ValueError("Model chưa đạt smoke CPU: " + readiness.get("reason", "Chưa chạy thử model đã chọn."))
        interface = next((item for item in backend.interfaces() if item["id"] == interface_id), None)
        if not interface or not interface.get("supported", False):
            raise ValueError("Interface không được hỗ trợ hoặc không có IPv4.")
        with self.lock:
            if self.active:
                raise RuntimeError("Một phiên Live đang chạy.")
            while len(self.sessions) >= 5:
                # Disk outputs remain available to the user; only bounded UI
                # history is removed when a sixth session is created.
                old = next(iter(self.sessions))
                if self.sessions[old]["status"] not in TERMINAL:
                    raise RuntimeError("Phiên trước chưa đóng hoàn toàn.")
                del self.sessions[old]
            token = self.acquire("live")
            if not token:
                raise RuntimeError("Đang có lượt CSV hoặc Live khác; hãy đợi kết thúc.")
            try:
                started_at = datetime.now().astimezone()
                session_id = f"{started_at:%Y%m%d}-{uuid.uuid4().hex[:12]}"
                directory = self.state_root / session_id
                directory.mkdir(parents=True)
                session = {"id": session_id, "status": "starting", "dataset": dataset, "model": model,
                    "mode": mode, "feature_contract": CONTRACT,
                    "quality_note": "Chất lượng phiên phản ánh tình trạng xử lý; số drops bằng 0 chỉ mô tả thống kê backend báo được.",
                    "interface_id": interface_id, "interface": interface.get("description") or interface.get("name", interface_id),
                    "backend": probe["backend"], "platform": platform.system(), "started_at": started_at.astimezone(timezone.utc).isoformat(),
                    "reason": "Đang nạp model và mở capture", "complete": True, "directory": directory,
                    "stop_event": threading.Event(), "capture_done": threading.Event(),
                    "queue": queue.Queue(), "queue_bytes": 0, "packet_count": 0, "parsed_packets": 0,
                    "rejected_packets": Counter(), "flow_count": 0, "prediction_count": 0,
                    "skipped_flows": 0, "skipped_flow_reasons": Counter(), "warning_counts": Counter(), "last_warning": None,
                    "distribution": Counter(), "rows": deque(maxlen=MAX_RESULTS), "total": 0,
                    "pending_flows": 0, "active_flows": 0, "drops": 0, "max_queue_bytes": 0,
                    "large_packets": 0, "captured_tail_packets": 0, "captured_tail_bytes": 0,
                    "reorder_bytes": 0, "reordered_packets": 0, "max_reorder_us": 0,
                    "discarded_on_error": 0,
                    "drop_statistics": {"available": False, "zero_proves_lossless": False},
                    "token": token, "error": None, "worker_error": None, "stop_requested": False,
                    "watermark_delay_seconds": 121, "queue_lag_ms": 0.0,
                    "cpu_percent": 0.0, "rss_bytes": None, "rss_kind": "unavailable",
                    "latency_samples": deque(maxlen=MAX_RESULTS),
                    "detection_samples": deque(maxlen=MAX_RESULTS),
                    "inference_samples": deque(maxlen=MAX_RESULTS)}
                self.sessions[session_id] = session
                self.active = session_id
                worker = threading.Thread(target=self._run, args=(session, backend, interface), daemon=True)
                session["worker"] = worker
                worker.start()
                return self.snapshot(session_id)
            except Exception:
                self.release(token)
                raise

    def snapshot(self, session_id=None):
        with self.lock:
            session_id = session_id or self.active or (next(reversed(self.sessions), None))
            if session_id is None:
                return {"status": "idle", "id": None}
            if not re.fullmatch(SESSION_ID_PATTERN, session_id) or session_id not in self.sessions:
                raise KeyError("Không tìm thấy phiên Live.")
            row = self.sessions[session_id]
            exclude = {"directory", "rows", "stop_event", "capture_done", "queue", "worker", "token", "worker_error",
                       "latency_samples", "detection_samples", "inference_samples"}
            result = {key: value for key, value in row.items() if key not in exclude}
            result.update(session_metadata(row))
            result["distribution"] = dict(row["distribution"])
            result["rejected_packets"] = dict(row["rejected_packets"])
            result["warning_counts"] = dict(row["warning_counts"])
            result["skipped_flow_reasons"] = dict(row["skipped_flow_reasons"])
            result["counters"] = {name: result[name] for name in (
                "packet_count", "parsed_packets", "rejected_packets", "flow_count", "prediction_count",
                "pending_flows", "active_flows", "drops", "queue_bytes", "max_queue_bytes", "queue_lag_ms",
                "cpu_percent", "rss_bytes", "rss_kind", "skipped_flows")}
            result["counters"].update({key: row[key] for key in ("large_packets", "captured_tail_packets", "captured_tail_bytes",
                "reorder_bytes", "reordered_packets", "max_reorder_us", "discarded_on_error")})
            result["prediction_latency_ms"] = latency_summary(row["latency_samples"])
            result["end_to_end_latency_ms"] = latency_summary(row["detection_samples"])
            result["inference_batch_ms"] = latency_summary(row["inference_samples"])
            result["busy"] = self.active is not None
            return result

    def stop(self, session_id):
        with self.lock:
            self.snapshot(session_id)
            row = self.sessions[session_id]
            if row["status"] not in TERMINAL:
                row["stop_requested"] = True
                row["status"] = "stopping"
                row["reason"] = "Đang dừng capture, drain queue và flush flow"
                row["stop_event"].set()
            return self.snapshot(session_id)

    def results(self, session_id, after=0, limit=100):
        after, limit = int(after), min(500, max(1, int(limit)))
        if after < 0:
            raise ValueError("Cursor không hợp lệ.")
        with self.lock:
            self.snapshot(session_id)
            session = self.sessions[session_id]
            rows = [{**row, **session_metadata(session)} for row in session["rows"] if row["cursor"] > after][:limit]
            earliest = session["rows"][0]["cursor"] if session["rows"] else 1
            return {"rows": rows, "next_cursor": rows[-1]["cursor"] if rows else after,
                    "total": session["total"], "truncated": after < earliest - 1}

    def download_path(self, session_id, kind="predictions"):
        names = {"predictions": "predictions.csv", "flows": "flows.csv", "health": "health.jsonl", "rejected": "rejected_flows.csv"}
        if kind not in names:
            raise ValueError("Loại file không hợp lệ.")
        with self.lock:
            self.snapshot(session_id)
            row = self.sessions[session_id]
            if row["status"] not in TERMINAL:
                raise RuntimeError("Hãy dừng phiên và chờ hoàn tất trước khi tải file.")
            if kind in {"predictions", "flows", "rejected"} and row.get("csv_final_status") != row["status"]:
                raise RuntimeError("CSV chưa ghi được chất lượng cuối phiên; xem health/summary để biết lỗi.")
            path = row["directory"] / names[kind]
            if not path.is_file():
                raise ValueError("Phiên chưa tạo file này.")
            return path

    def shutdown(self, timeout=5):
        with self.lock:
            sessions = [row for row in self.sessions.values() if row["status"] not in TERMINAL]
            for row in sessions:
                self.stop(row["id"])
        deadline = time.monotonic() + timeout
        for row in sessions:
            row["worker"].join(max(0, deadline - time.monotonic()))

    def _incomplete(self, row, reason):
        with self.lock:
            row["complete"] = False
            row["worker_error"] = reason
            row["stop_event"].set()

    def _warn(self, row, reason, detail, count=1):
        with self.lock:
            row["complete"] = False
            row["warning_counts"][reason] += count
            row["last_warning"] = {"reason": reason, "message": detail, "count": count, "observed_at": _timestamp()}
            if row["status"] == "running":
                row["reason"] = "Đang capture — có cảnh báo dữ liệu"

    def _skip_packet(self, row, reason, detail):
        with self.lock:
            row["rejected_packets"][reason] += 1
            self._warn(row, reason, detail)

    def _record_drops(self, row, stats):
        with self.lock:
            previous = row["drops"]
            current = int(stats.get("dropped", 0)) + int(stats.get("interface_dropped", 0))
            row["drops"] = current
            row["drop_statistics"] = {"available": True, "zero_proves_lossless": False, **stats}
            if current > previous:
                self._warn(row, "capture_drops", f"Capture báo thêm {current - previous} packet mất (tổng {current}); tiếp tục xử lý flow còn dùng được.", current - previous)

    def _capture(self, row, handle):
        try:
            while not row["stop_event"].is_set():
                packet = handle.read()
                if packet is None:
                    row["stop_event"].wait(0.01)
                    continue
                size = len(packet["data"])
                with self.lock:
                    row["packet_count"] += 1
                    if row["queue_bytes"] + row["reorder_bytes"] + size > self.queue_limit:
                        self._skip_packet(row, "queue_overflow", "Queue đầy; bỏ packet mới")
                        continue
                    row["queue_bytes"] += size
                    row["max_queue_bytes"] = max(row["max_queue_bytes"], row["queue_bytes"] + row["reorder_bytes"])
                    row["queue"].put((packet, size, time.monotonic()))
        except Exception as exc:
            self._incomplete(row, "Lỗi đọc capture: " + str(exc))
        finally:
            row["capture_done"].set()

    def _run(self, row, backend, interface):
        handle = producer = None
        outputs = []
        resources = ResourceSampler()
        terminal_status = "failed"
        try:
            from flow_extractor import FlowExtractor, parse_packet
            from stream_inference import validate_live_flow
            predictor = self.engine_factory(row["dataset"], row["model"])
            extractor = FlowExtractor(max_states=MAX_STATES)
            handle = backend.open(row["interface_id"], local_ips=interface.get("ipv4", interface.get("ipv4_addresses", [])))
            for name in ("flows.csv", "predictions.csv", "health.jsonl", "rejected_flows.csv"):
                outputs.append((row["directory"] / name).open("w", newline="", encoding="utf-8-sig" if name.endswith(".csv") else "utf-8"))
            flow_out, pred_out, health_out, rejected_out = outputs
            flow_writer = csv.DictWriter(flow_out, fieldnames=FLOW_FIELDS, extrasaction="ignore")
            pred_writer = csv.DictWriter(pred_out, fieldnames=PREDICTION_FIELDS, extrasaction="ignore")
            rejected_writer = csv.DictWriter(rejected_out, fieldnames=REJECTION_FIELDS, extrasaction="ignore")
            flow_writer.writeheader()
            pred_writer.writeheader()
            rejected_writer.writeheader()
            pending = []
            serial = 0
            last_emitted = None
            last_packet = None
            packet_buffer = []  # Parsed metadata only, never payload bytes.
            packet_serial = 0
            last_processed_packet = None
            next_health = time.monotonic()

            def reject_flow(flow, reason, detail):
                with self.lock:
                    row["skipped_flows"] += 1
                    row["skipped_flow_reasons"][reason] += 1
                    self._warn(row, reason, detail)
                    rejected_writer.writerow({k: _csv_safe({"flow_id": flow.get("Flow ID", ""),
                        "flow_index": flow.get("_live_index", ""), "event_time": flow.get("event_time", ""),
                        "reason": reason, "detail": detail, "rejected_at": _timestamp(), **session_metadata(row)}.get(k, "")) for k in REJECTION_FIELDS})
                rejected_out.flush()

            def ordered_packets(cutoff, flush=False):
                nonlocal last_processed_packet
                while packet_buffer and (flush or packet_buffer[0][0] <= cutoff):
                    timestamp, _, parsed, size = heapq.heappop(packet_buffer)
                    with self.lock:
                        row["reorder_bytes"] -= size
                    if last_processed_packet is not None and timestamp < last_processed_packet:
                        self._skip_packet(row, "late_packet", "Packet quá muộn sau bộ đệm sắp thứ tự")
                        continue
                    last_processed_packet = timestamp
                    key = extractor.key(parsed)
                    if key not in extractor.flows and key not in extractor.orientations and extractor.state_count >= extractor.max_states:
                        self._skip_packet(row, "flow_state_limit", "Đạt giới hạn state flow; bỏ packet cần state mới")
                        continue
                    add_flows(extractor.feed(parsed))

            def add_flows(flows):
                nonlocal serial
                for flow in flows:
                    row["flow_count"] += 1
                    flow["_live_index"] = row["flow_count"]
                    flow_writer.writerow({k: _csv_safe({**flow, **session_metadata(row)}.get(k, "")) for k in FLOW_FIELDS})
                    error = validate_live_flow(flow)
                    if error:
                        reject_flow(flow, *error)
                        continue
                    try:
                        end_us = int(flow["end_us"])
                    except (KeyError, TypeError, ValueError, OverflowError):
                        reject_flow(flow, "invalid_metadata", "Thiếu thời điểm kết thúc flow hợp lệ")
                        continue
                    if last_emitted is not None and end_us < last_emitted:
                        reject_flow(flow, "late_flow", "Flow quá muộn so với kết quả đã phát")
                        continue
                    if len(pending) >= MAX_STATES:
                        reject_flow(flow, "pending_limit", "Flow chờ đã đầy; bỏ flow mới")
                        continue
                    serial += 1
                    heapq.heappush(pending, (end_us, serial, flow))
                row["pending_flows"] = len(pending)

            def emit(now_us, flush=False):
                nonlocal last_emitted
                while pending and (flush or pending[0][0] <= now_us - WATERMARK_US):
                    batch = []
                    while pending and len(batch) < 256 and (flush or pending[0][0] <= now_us - WATERMARK_US):
                        end_us, _, flow = heapq.heappop(pending)
                        if last_emitted is not None and end_us < last_emitted:
                            reject_flow(flow, "late_flow", "Flow muộn hơn thứ tự đã phát")
                            continue
                        last_emitted = end_us
                        batch.append(flow)
                    if not batch:
                        continue
                    inference_start = time.monotonic()
                    outcome = predictor.predict_batch(batch)
                    predictions, rejected = outcome["predictions"], outcome["rejected"]
                    inference_ms = (time.monotonic() - inference_start) * 1000
                    indexes = [item["flow_index"] for item in predictions + rejected]
                    if len(indexes) != len(batch) or set(indexes) != set(range(len(batch))):
                        raise ValueError("Suy luận không trả đủ kết quả/lý do loại cho từng flow.")
                    for item in rejected:
                        reject_flow(batch[item["flow_index"]], item["reason"], item["detail"])
                    with self.lock:
                        row["inference_samples"].append(inference_ms)
                        for prediction in predictions:
                            flow = batch[prediction["flow_index"]]
                            row["total"] += 1
                            prediction = dict(prediction)
                            prediction.pop("flow_index")
                            # Use the clock at actual emission, including model
                            # work, not merely the previous packet timestamp.
                            emitted_us = max(now_us, int(self.clock() * 1_000_000))
                            latency_ms = max(0.0, (emitted_us - int(prediction["end_us"])) / 1000)
                            detection_ms = max(0.0, (emitted_us - int(flow.get("start_us", prediction["end_us"]))) / 1000)
                            prediction.update(cursor=row["total"], emitted_at=_timestamp(),
                                latency_ms=round(latency_ms, 3), detection_latency_ms=round(detection_ms, 3),
                                inference_batch_ms=round(inference_ms, 3))
                            prediction.update(session_metadata(row))
                            row["latency_samples"].append(latency_ms)
                            row["detection_samples"].append(detection_ms)
                            pred_writer.writerow({k: _csv_safe(prediction.get(k, "")) for k in PREDICTION_FIELDS})
                            row["rows"].append(prediction)
                            row["distribution"][prediction["predicted_label"]] += 1
                        row["prediction_count"] = row["total"]
                        row["pending_flows"] = len(pending)
                    pred_out.flush()

            with self.lock:
                if not row["stop_requested"]:
                    row["status"] = "running"
                    row["reason"] = "Đang capture; dự đoán chờ flow hoàn tất và watermark 121 giây"
            producer = threading.Thread(target=self._capture, args=(row, handle), daemon=True)
            producer.start()
            while not row["capture_done"].is_set() or not row["queue"].empty():
                try:
                    packet, size, enqueued = row["queue"].get(timeout=0.1)
                    with self.lock:
                        row["queue_bytes"] -= size
                        row["queue_lag_ms"] = round((time.monotonic() - enqueued) * 1000, 3)
                    timestamp = int(packet["timestamp_us"])
                    parsed = parse_packet(packet["data"], timestamp, packet.get("wire_length"),
                                          local_ips=interface.get("ipv4", interface.get("ipv4_addresses", [])))
                    if parsed.get("valid"):
                        delay = max(0, (last_packet or timestamp) - timestamp)
                        if delay > PACKET_REORDER_US or (last_processed_packet is not None and timestamp < last_processed_packet):
                            self._skip_packet(row, "late_packet", f"Bỏ packet quá muộn ({delay} us), vượt bộ đệm 1 giây")
                        else:
                            row["reordered_packets"] += int(delay > 0)
                            row["max_reorder_us"] = max(row["max_reorder_us"], delay)
                            last_packet = max(last_packet if last_packet is not None else timestamp, timestamp)
                            row["parsed_packets"] += 1
                            row["large_packets"] += int(parsed.get("large_packet", False))
                            tail = max(0, parsed["payload_length"] - parsed["ip_payload_length"])
                            row["captured_tail_packets"] += int(tail > 0)
                            row["captured_tail_bytes"] += tail
                            with self.lock:
                                combined = row["queue_bytes"] + row["reorder_bytes"] + size
                                if combined > self.queue_limit:
                                    self._skip_packet(row, "queue_overflow", "Queue và bộ đệm đầy; bỏ packet mới")
                                else:
                                    packet_serial += 1
                                    row["reorder_bytes"] += size
                                    row["max_queue_bytes"] = max(row["max_queue_bytes"], combined)
                                    heapq.heappush(packet_buffer, (timestamp, packet_serial, parsed, size))
                    else:
                        self._skip_packet(row, parsed.get("reason", "unsupported"), "Bỏ packet không đủ dữ liệu hoặc ngoài phạm vi hỗ trợ")
                    now_us = max(timestamp, last_packet or timestamp)
                except queue.Empty:
                    # A short native buffer delay must not close a flow before
                    # its just-captured packet reaches our queue.
                    now_us = int(self.clock() * 1_000_000)
                cutoff = now_us - PACKET_REORDER_US
                ordered_packets(cutoff)
                add_flows(extractor.advance(cutoff))
                emit(now_us)
                row["active_flows"] = getattr(extractor, "active_count", 0)
                if time.monotonic() >= next_health:
                    with self.lock:
                        row.update(resources.sample())
                    stats = handle.stats()
                    self._record_drops(row, stats)
                    health_out.write(json.dumps({"observed_at": _timestamp(), **self.snapshot(row["id"])}, ensure_ascii=False, allow_nan=False) + "\n")
                    health_out.flush()
                    flow_out.flush()
                    next_health = time.monotonic() + 1
                if row["worker_error"]:
                    # Queue already read from the driver is drained; stop capture
                    # immediately and retain the reason in the final snapshot.
                    row["stop_event"].set()
            if row["worker_error"]:
                row["complete"] = False
            final_stats = handle.stats()
            self._record_drops(row, final_stats)
            ordered_packets(0, flush=True)
            add_flows(extractor.flush())
            emit(int(self.clock() * 1_000_000), flush=True)
            with self.lock:
                terminal_status = "incomplete" if row["worker_error"] else "completed"
                row["status"] = "stopping"
                row["reason"] = row["worker_error"] or "Đã đóng capture, drain queue và flush flow"
        except Exception as exc:
            with self.lock:
                terminal_status = "incomplete" if row["packet_count"] else "failed"
                row.update(status="stopping", complete=False,
                           reason=str(exc), error=str(exc))
                row["stop_event"].set()
        finally:
            row["stop_event"].set()
            if producer is not None:
                producer.join(2)
                if producer.is_alive():
                    terminal_status = "incomplete"
                    row.update(complete=False, reason="Reader chưa dừng sạch sẽ")
            if handle is not None:
                try:
                    handle.close()
                except Exception as exc:
                    terminal_status = "incomplete"
                    row.update(complete=False, error=str(exc), reason="Không đóng được capture sạch sẽ")
            while True:
                try:
                    row["queue"].get_nowait()
                    row["discarded_on_error"] += 1
                except queue.Empty:
                    break
            for output in outputs:
                try:
                    output.flush()
                    output.close()
                except OSError as exc:
                    terminal_status = "incomplete"
                    row.update(complete=False, error=str(exc), reason="Lỗi ghi file kết quả")
            # Stamp the final session quality on every exported row, including
            # rows emitted before a later drop/error. Prediction values stay intact.
            try:
                for name, fields in (("flows.csv", FLOW_FIELDS), ("predictions.csv", PREDICTION_FIELDS), ("rejected_flows.csv", REJECTION_FIELDS)):
                    path = row["directory"] / name
                    if not path.is_file():
                        continue
                    temporary = path.with_suffix(".finalizing")
                    with path.open(encoding="utf-8-sig", newline="") as source, temporary.open("w", encoding="utf-8-sig", newline="") as target:
                        reader = csv.DictReader(source)
                        writer = csv.DictWriter(target, fieldnames=fields, extrasaction="ignore")
                        writer.writeheader()
                        for record in reader:
                            record.update(session_metadata(row, terminal_status))
                            writer.writerow(record)
                    temporary.replace(path)
                row["csv_final_status"] = terminal_status
            except OSError as exc:
                terminal_status = "incomplete"
                row.update(complete=False, error=str(exc), reason="Không hoàn tất được CSV chất lượng phiên")
            with self.lock:
                row.update(resources.sample())
                row["ended_at"] = _timestamp()
                row["queue_bytes"] = 0
                row["reorder_bytes"] = 0
                row["active_flows"] = 0
                row["pending_flows"] = 0
                self.active = None
                self.release(row["token"])
                # Publish a terminal state only after capture/file cleanup and
                # ownership release, so downloads cannot race unfinished CSVs.
                row["status"] = terminal_status
                try:
                    snapshot = self.snapshot(row["id"])
                    (row["directory"] / "summary.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
                    with (row["directory"] / "health.jsonl").open("a", encoding="utf-8") as final_health:
                        final_health.write(json.dumps({"observed_at": _timestamp(), **snapshot}, ensure_ascii=False, allow_nan=False) + "\n")
                except OSError:
                    row.update(status="incomplete", complete=False, reason="Không ghi được summary/health cuối phiên")
