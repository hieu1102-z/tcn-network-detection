"""Offline live-session checks. No NIC is opened and no payload is persisted."""
import csv
from datetime import datetime, timedelta, timezone
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

from _bootstrap import APP
from live import LiveManager, MAX_RESULTS, TERMINAL

def packet(at, fin=False, payload=b"SECRET-CAPTURE-PAYLOAD", port=50000):
    source, destination = b"\xc0\x00\x02\x01", b"\xc6\x33\x64\x02"
    tcp = struct.pack("!HHIIBBHHH", port, 443, 1, 0, 5 << 4, 0x11 if fin else 0x10, 8192, 0, 0)
    ip = struct.pack("!BBHHHBBH4s4s", 0x45, 0, 20 + len(tcp) + len(payload), 1, 0, 64, 6, 0, source, destination)
    data = bytes(12) + b"\x08\x00" + ip + tcp + payload
    return {"data": data, "timestamp_us": at, "wire_length": len(data), "captured_length": len(data)}


class FakeHandle:
    def __init__(self, packets=(), dropped=0):
        self.packets = list(packets)
        self.dropped = dropped
        self.closed = False

    def read(self):
        return self.packets.pop(0) if self.packets else None

    def stats(self):
        return {"received": 0, "dropped": self.dropped, "interface_dropped": 0}

    def close(self):
        self.closed = True


class FakeBackend:
    def __init__(self, handle=None, available=True):
        self.handle = handle or FakeHandle()
        self.available = available
        self.opened = False

    def probe(self):
        return {"backend": "npcap", "available": self.available, "reason": "unavailable", "permission": "not_restricted"}

    def interfaces(self):
        return [{"id": "test", "name": "Offline fixture", "supported": True, "ipv4": ["192.0.2.1"]}]

    def open(self, interface_id, local_ips=None):
        self.opened = True
        return self.handle


class FakePredictor:
    def __init__(self):
        self.total = 0

    def predict(self, flows):
        result = []
        for flow in flows:
            self.total += 1
            result.append({"flow_id": flow["Flow ID"], "source_ip": flow["Source IP"],
                "destination_ip": flow["Destination IP"], "event_time": flow["event_time"],
                "end_us": flow["end_us"], "predicted_label": "BENIGN", "score": 0.9,
                "valid_length": min(self.total, 16), "model_id": "A2_tcn_attention",
                "close_reason": flow["close_reason"]})
        return result

    def predict_batch(self, flows):
        return {"predictions": [{**row, "flow_index": index} for index, row in enumerate(self.predict(flows))], "rejected": []}


class LiveTests(unittest.TestCase):
    def setUp(self):
        # Session workers are exercised with an offline Windows/Npcap fixture.
        for target, value in (("live.platform.system", "Windows"), ("live.platform.machine", "AMD64")):
            patcher = mock.patch(target, return_value=value)
            patcher.start()
            self.addCleanup(patcher.stop)
        runtime = APP / "runtime"
        runtime.mkdir(exist_ok=True)
        self.temporary = tempfile.TemporaryDirectory(prefix="live-test-", dir=runtime)
        self.addCleanup(self.temporary.cleanup)
        self.managers = []
        self.addCleanup(lambda: [manager.shutdown() for manager in self.managers])

    def manager(self, backend=None, **kwargs):
        backend = backend or FakeBackend()
        manager = LiveManager(state_root=Path(self.temporary.name), backend_factory=lambda: backend,
            engine_factory=lambda dataset, model: FakePredictor(),
            model_check=kwargs.pop("model_check", lambda: {"ready": True,
                "smoke": [{"dataset": dataset, "model": model}
                    for dataset in ("cicids2017", "cicddos2019")
                    for model in ("A0_tcn_last_ce", "A1_tcn_last", "A2_tcn_attention")]}),
            clock=lambda: 10, **kwargs)
        self.managers.append(manager)
        return manager, backend

    def wait(self, manager, session_id, condition, timeout=4):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            snapshot = manager.snapshot(session_id)
            if condition(snapshot):
                return snapshot
            time.sleep(0.01)
        self.fail("Live condition did not complete: " + str(manager.snapshot(session_id)))

    def start(self, manager):
        return manager.start("cicids2017", "A2_tcn_attention", "test")["id"]

    def test_import_does_not_load_model_packages(self):
        code = "import sys; import live; assert not any(p in sys.modules for p in ('torch','numpy','pandas','inference'))"
        result = subprocess.run([sys.executable, "-X", "utf8", "-B", "-c", code], cwd=APP,
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_model_and_permissions_fail_before_open(self):
        manager, backend = self.manager(model_check=lambda: {"ready": False, "reason": "missing model"})
        with self.assertRaisesRegex(ValueError, "missing model"):
            self.start(manager)
        self.assertFalse(backend.opened)
        unavailable, backend = self.manager(FakeBackend(available=False))
        with self.assertRaisesRegex(ValueError, "unavailable"):
            self.start(unavailable)
        self.assertFalse(backend.opened)

    def test_live_watermark_stop_flush_and_no_payload_written(self):
        manager, backend = self.manager(FakeBackend(FakeHandle([packet(1_000_000), packet(2_000_000, True)])))
        session_id = self.start(manager)
        state = self.wait(manager, session_id, lambda row: row["flow_count"] == 1)
        self.assertEqual(state["prediction_count"], 0)  # Still waiting 121-second watermark.
        manager.stop(session_id)
        state = self.wait(manager, session_id, lambda row: row["status"] in TERMINAL)
        self.assertEqual(state["status"], "completed", state)
        self.assertTrue(backend.handle.closed)
        result = manager.results(session_id)
        self.assertEqual(result["total"], 1)
        self.assertEqual(result["rows"][0]["valid_length"], 1)
        with manager.download_path(session_id).open(encoding="utf-8-sig", newline="") as stream:
            self.assertEqual(len(list(csv.DictReader(stream))), 1)
        for path in (Path(self.temporary.name) / session_id).iterdir():
            self.assertNotIn(b"SECRET-CAPTURE-PAYLOAD", path.read_bytes())
            self.assertNotIn(path.suffix, (".pcap", ".pcapng"))

    def test_idle_stop_and_shared_gate_release(self):
        released = []
        manager, backend = self.manager(acquire=lambda kind: "owned-token", release=released.append)
        session_id = self.start(manager)
        self.wait(manager, session_id, lambda row: row["status"] == "running")
        with self.assertRaises(RuntimeError):
            self.start(manager)
        manager.stop(session_id)
        state = self.wait(manager, session_id, lambda row: row["status"] in TERMINAL)
        self.assertEqual(state["status"], "completed")
        self.assertEqual(released, ["owned-token"])
        self.assertTrue(backend.handle.closed)
        blocked, _ = self.manager(acquire=lambda kind: False)
        with self.assertRaisesRegex(RuntimeError, "CSV"):
            self.start(blocked)

    def test_late_packet_and_drops_keep_capture_running(self):
        cases = [FakeHandle([packet(2_000_001), packet(1_000_000)]), FakeHandle(dropped=1)]
        for handle in cases:
            with self.subTest(handle=handle):
                manager, _ = self.manager(FakeBackend(handle))
                session_id = self.start(manager)
                state = self.wait(manager, session_id, lambda row: bool(row["warning_counts"]))
                self.assertEqual(state["status"], "running")
                self.assertFalse(state["complete"])
                self.assertFalse(handle.closed)
                manager.stop(session_id)
                state = self.wait(manager, session_id, lambda row: row["status"] in TERMINAL)
                self.assertEqual(state["status"], "completed")
                self.assertEqual(state["session_quality"], "degraded")
                self.assertTrue(handle.closed)
                self.assertTrue(manager.sessions[session_id]["queue"].empty())

    def test_queue_overflow_and_cursor_retention(self):
        manager, _ = self.manager(FakeBackend(FakeHandle([packet(1_000_000)])), queue_limit=1)
        session_id = self.start(manager)
        state = self.wait(manager, session_id, lambda row: row["rejected_packets"].get("queue_overflow") == 1)
        self.assertFalse(state["complete"])
        self.assertEqual(state["status"], "running")
        manager.stop(session_id)
        self.wait(manager, session_id, lambda row: row["status"] in TERMINAL)
        row = manager.sessions[session_id]
        for i in range(MAX_RESULTS + 5):
            row["rows"].append({"cursor": i + 1})
        row["total"] = MAX_RESULTS + 5
        page = manager.results(session_id, after=0, limit=2)
        self.assertTrue(page["truncated"])
        self.assertEqual([row["cursor"] for row in page["rows"]], [6, 7])
        self.assertTrue(all(row["session_quality"] == "degraded" for row in page["rows"]))
        with self.assertRaises(KeyError):
            manager.snapshot("../bundles")

    def test_model_and_disk_failures_release_shared_owner(self):
        for failure in ("model", "disk", "capture"):
            with self.subTest(failure=failure):
                released = []
                manager, backend = self.manager(acquire=lambda kind: "owned", release=released.append)
                if failure == "model":
                    def broken_model(*args):
                        raise ValueError("Model fixture unavailable")
                    manager.engine_factory = broken_model
                    session_id = self.start(manager)
                    self.wait(manager, session_id, lambda row: row["status"] in TERMINAL)
                    self.assertFalse(backend.opened)
                elif failure == "disk":
                    original_open = Path.open
                    def broken_disk(path, *args, **kwargs):
                        if path.name == "predictions.csv":
                            raise OSError("Disk full fixture")
                        return original_open(path, *args, **kwargs)
                    with mock.patch.object(Path, "open", broken_disk):
                        session_id = self.start(manager)
                        self.wait(manager, session_id, lambda row: row["status"] in TERMINAL)
                    self.assertTrue(backend.handle.closed)
                else:
                    backend.handle.read = mock.Mock(side_effect=OSError("Capture fixture disconnected"))
                    session_id = self.start(manager)
                    self.wait(manager, session_id, lambda row: row["status"] in TERMINAL)
                    self.assertTrue(backend.handle.closed)
                self.assertFalse(manager.snapshot(session_id)["complete"])
                self.assertEqual(released, ["owned"])

    def test_resource_sampling_and_latency_health_observation(self):
        from resource_usage import ResourceSampler, latency_summary
        samples = iter((2.0, 3.0))
        walls = iter((10.0, 12.0))
        result = ResourceSampler(process_clock=lambda: next(samples), wall_clock=lambda: next(walls)).sample()
        self.assertEqual(result["cpu_percent"], 50.0)
        self.assertIn(result["rss_kind"], {"current", "peak_fallback", "unavailable"})
        if result["rss_bytes"] is not None:
            self.assertGreater(result["rss_bytes"], 0)
        self.assertEqual(latency_summary([10, 20, 30]), {"samples": 3, "p50": 20, "p95": 29})
        manager, _ = self.manager(FakeBackend(FakeHandle([packet(1_000_000), packet(2_000_000, True)])))
        session_id = self.start(manager)
        self.wait(manager, session_id, lambda row: row["flow_count"] == 1)
        manager.stop(session_id)
        state = self.wait(manager, session_id, lambda row: row["status"] in TERMINAL)
        self.assertIsInstance(state["counters"]["cpu_percent"], (int, float))
        self.assertEqual(state["prediction_latency_ms"]["samples"], 1)
        self.assertGreaterEqual(state["end_to_end_latency_ms"]["p50"], state["prediction_latency_ms"]["p50"])
        self.assertEqual(state["inference_batch_ms"]["samples"], 1)
        with manager.download_path(session_id, "health").open(encoding="utf-8") as stream:
            last = json.loads(stream.readlines()[-1])
        self.assertIn("rss_bytes", last)
        self.assertEqual(last["end_to_end_latency_ms"]["samples"], 1)

    def test_default_and_legacy_modes_share_experimental_scope(self):
        manager, backend = self.manager()
        with mock.patch("live.platform.system", return_value="Windows"), mock.patch("live.platform.machine", return_value="AMD64"):
            for mode in ("other", None, []):
                with self.assertRaises(ValueError):
                    manager.start("cicids2017", "A2_tcn_attention", "test", mode=mode)
            with mock.patch.object(manager, "model_check", return_value={"ready": True, "smoke": []}):
                with self.assertRaisesRegex(ValueError, "smoke CPU"):
                    self.start(manager)
            self.assertFalse(backend.opened)
            with mock.patch.object(manager, "model_check", return_value={"ready": True,
                    "smoke": [{"dataset": "cicids2017", "model": "A2_tcn_attention"}]}):
                with self.assertRaisesRegex(ValueError, "smoke CPU"):
                    manager.start("cicddos2019", "A2_tcn_attention", "test")
            with self.assertRaisesRegex(ValueError, "Dataset"):
                manager.start("unknown", "A2_tcn_attention", "test")
            for dataset in ("cicids2017", "cicddos2019"):
                for model in ("A0_tcn_last_ce", "A1_tcn_last", "A2_tcn_attention"):
                    for options in ({}, {"mode": "predict"}, {"mode": "predict_experimental"}):
                        with self.subTest(dataset=dataset, model=model, options=options):
                            session_id = manager.start(dataset, model, "test", **options)["id"]
                            self.wait(manager, session_id, lambda row: row["status"] == "running")
                            manager.stop(session_id)
                            state = self.wait(manager, session_id, lambda row: row["status"] in TERMINAL)
                            self.assertEqual(state["mode"], "predict_experimental")
                            self.assertEqual((state["dataset"], state["model"]), (dataset, model))
                            self.assertNotIn("parity_verified", state)
                            self.assertEqual(state["session_quality"], "no_reported_loss")
        with mock.patch("live.platform.system", return_value="Linux"):
            for options in ({}, {"mode": "predict"}, {"mode": "predict_experimental"}):
                with self.assertRaisesRegex(ValueError, "libpcap"):
                    manager.start("cicids2017", "A2_tcn_attention", "test", **options)
        with mock.patch("live.platform.system", return_value="Windows"), mock.patch("live.platform.machine", return_value="AMD64"), mock.patch("live.struct.calcsize", return_value=4):
            with self.assertRaisesRegex(ValueError, "Windows"):
                manager.start("cicids2017", "A2_tcn_attention", "test", mode="predict_experimental")
        with mock.patch.object(backend, "probe", return_value={"available": True, "permission": "denied", "backend": "npcap", "reason": "no rights"}):
            with self.assertRaisesRegex(ValueError, "no rights"):
                manager.start("cicids2017", "A2_tcn_attention", "test", mode="predict_experimental")
        with mock.patch.object(backend, "probe", return_value={"available": True, "permission": "not_restricted", "backend": "libpcap"}):
            with self.assertRaisesRegex(ValueError, "Npcap"):
                self.start(manager)

    def test_linux_libpcap_sessions_predict_stop_and_restart_all_models(self):
        with mock.patch("live.platform.system", return_value="Linux"), mock.patch("live.platform.machine", return_value="x86_64"):
            for dataset in ("cicids2017", "cicddos2019"):
                for model in ("A0_tcn_last_ce", "A1_tcn_last", "A2_tcn_attention"):
                    backend = FakeBackend(FakeHandle([packet(1_000_000), packet(2_000_000, True)]))
                    backend.probe = lambda: {"available": True, "backend": "libpcap", "permission": "not_restricted"}
                    manager, _ = self.manager(backend)
                    manager.clock = lambda: 140
                    session_id = manager.start(dataset, model, "test")["id"]
                    state = self.wait(manager, session_id, lambda row: row["prediction_count"] == 1)
                    self.assertEqual((state["platform"], state["backend"]), ("Linux", "libpcap"))
                    manager.stop(session_id)
                    self.wait(manager, session_id, lambda row: row["status"] == "completed")
                    self.assertTrue(backend.handle.closed)
                    self.assertEqual(len(manager.results(session_id)["rows"]), 1)
                    second = manager.start(dataset, model, "test")["id"]
                    manager.stop(second)
                    self.wait(manager, second, lambda row: row["status"] == "completed")

    def test_final_quality_csv_includes_previously_emitted_rows(self):
        handle = FakeHandle([packet(1_000_000), packet(2_000_000, True)])
        manager, _ = self.manager(FakeBackend(handle))
        manager.clock = lambda: 140
        session_id = self.start(manager)
        self.wait(manager, session_id, lambda row: row["prediction_count"] == 1)
        original = manager.results(session_id)["rows"][0]
        self.assertEqual(original["session_quality"], "provisional")
        handle.dropped = 1
        state = self.wait(manager, session_id, lambda row: row["session_quality"] == "degraded")
        self.assertEqual(state["status"], "running")
        manager.stop(session_id)
        self.assertEqual(self.wait(manager, session_id, lambda row: row["status"] in TERMINAL)["status"], "completed")
        final = manager.results(session_id)["rows"][0]
        self.assertEqual(final["predicted_label"], original["predicted_label"])
        self.assertEqual(final["score"], original["score"])
        self.assertEqual(final["session_quality"], "degraded")
        for kind in ("predictions", "flows"):
            with manager.download_path(session_id, kind).open(encoding="utf-8-sig", newline="") as source:
                rows = list(csv.DictReader(source))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["session_quality"], "degraded")
            self.assertEqual(rows[0]["dataset"], "cicids2017")
            self.assertEqual(rows[0]["feature_contract"], "legacy-captured-tail-v1")

    def test_capture_tail_diagnostics_and_stop_metadata(self):
        packets = [packet(1_000_000), packet(2_000_000)]
        for item in packets:
            item["data"] += b"\x00" * 6
            item["wire_length"] += 6
        manager, _ = self.manager(FakeBackend(FakeHandle(packets)))
        session_id = self.start(manager)
        self.wait(manager, session_id, lambda row: row["parsed_packets"] == 2)
        manager.stop(session_id)
        state = self.wait(manager, session_id, lambda row: row["status"] in TERMINAL)
        self.assertEqual(state["captured_tail_packets"], 2)
        self.assertEqual(state["captured_tail_bytes"], 12)
        self.assertEqual(manager.results(session_id)["rows"][0]["close_reason"], "stop")

    def test_bounded_packet_reorder_matches_sorted_offline_features(self):
        from flow_extractor import FlowExtractor, parse_packet, NUMERIC_COLUMNS
        packets = [packet(1_000_000), packet(2_000_000, True), packet(1_500_000)]
        expected, offline = [], FlowExtractor()
        for item in sorted(packets, key=lambda item: item["timestamp_us"]):
            expected.extend(offline.feed(parse_packet(item["data"], item["timestamp_us"], item["wire_length"])))
        expected.extend(offline.flush())
        manager, _ = self.manager(FakeBackend(FakeHandle(packets)))
        session_id = self.start(manager)
        self.wait(manager, session_id, lambda row: row["flow_count"] == 1)
        manager.stop(session_id)
        state = self.wait(manager, session_id, lambda row: row["status"] in TERMINAL)
        self.assertEqual(state["status"], "completed")
        self.assertEqual(state["reordered_packets"], 1)
        self.assertEqual(state["max_reorder_us"], 500000)
        with manager.download_path(session_id, "flows").open(encoding="utf-8-sig", newline="") as source:
            actual = list(csv.DictReader(source))
        self.assertEqual(len(actual), len(expected))
        for column in NUMERIC_COLUMNS:
            self.assertAlmostEqual(float(actual[0][column]), expected[0][column], places=6, msg=column)

    def test_idle_timer_and_watermark_with_packet_reorder_buffer(self):
        manager, _ = self.manager(FakeBackend(FakeHandle([packet(1_000_000), packet(1_000_001)])))
        now = [10]
        manager.clock = lambda: now[0]
        session_id = self.start(manager)
        self.wait(manager, session_id, lambda row: row["parsed_packets"] == 2)
        self.assertEqual(manager.snapshot(session_id)["prediction_count"], 0)
        now[0] = 122.000002  # 120-second timeout + 1-second packet buffer.
        self.wait(manager, session_id, lambda row: row["prediction_count"] == 1)
        self.assertEqual(manager.results(session_id)["rows"][0]["close_reason"], "timeout")
        manager.stop(session_id)
        self.assertEqual(self.wait(manager, session_id, lambda row: row["status"] in TERMINAL)["status"], "completed")

    def test_drop_increments_preserve_predictions_and_do_not_repeat_warnings(self):
        handle = FakeHandle([packet(1_000_000), packet(2_000_000, True)])
        manager, _ = self.manager(FakeBackend(handle))
        manager.clock = lambda: 200
        session_id = self.start(manager)
        self.wait(manager, session_id, lambda row: row["prediction_count"] == 1)
        original = manager.results(session_id)["rows"][0]
        handle.dropped = 316
        state = self.wait(manager, session_id, lambda row: row["warning_counts"].get("capture_drops") == 316)
        warning = state["last_warning"]
        manager._record_drops(manager.sessions[session_id], handle.stats())
        self.assertEqual(manager.snapshot(session_id)["last_warning"], warning)
        handle.dropped = 320
        self.wait(manager, session_id, lambda row: row["warning_counts"].get("capture_drops") == 320)
        handle.packets.extend([packet(3_000_000), packet(4_000_000, True)])
        state = self.wait(manager, session_id, lambda row: row["prediction_count"] == 2)
        self.assertEqual(state["status"], "running")
        self.assertEqual(manager.results(session_id)["rows"][1]["valid_length"], 2)
        self.assertEqual(manager.results(session_id)["rows"][0]["score"], original["score"])
        manager.stop(session_id)
        state = self.wait(manager, session_id, lambda row: row["status"] in TERMINAL)
        self.assertEqual((state["status"], state["session_quality"], state["complete"]), ("completed", "degraded", False))
        self.assertEqual(state["drops"], 320)

    def test_flow_and_pending_limits_drop_new_data_without_eviction(self):
        for reason, packets in (("flow_state_limit", [packet(1_000_000), packet(2_000_000),
                packet(3_000_000, port=50001), packet(4_000_000, port=50001)]),
                ("pending_limit", [packet(1_000_000), packet(2_000_000, True), packet(3_000_000), packet(4_000_000, True)])):
            with self.subTest(reason=reason), mock.patch("live.MAX_STATES", 1):
                manager, _ = self.manager(FakeBackend(FakeHandle(packets)))
                session_id = self.start(manager)
                state = self.wait(manager, session_id, lambda row: reason in row["warning_counts"])
                self.assertEqual(state["status"], "running")
                manager.stop(session_id)
                state = self.wait(manager, session_id, lambda row: row["status"] in TERMINAL)
                self.assertEqual(state["prediction_count"], 1)
                self.assertEqual(state["status"], "completed")
                self.assertEqual(state["active_flows"], 0)

    def test_invalid_extracted_flows_are_logged_and_valid_stop_flow_is_predicted(self):
        from flow_extractor import FlowExtractor
        class MixedExtractor(FlowExtractor):
            def flush(self):
                valid = super().flush()[0]
                missing = {key: value for key, value in valid.items() if key != "Flow IAT Mean"}
                missing["Flow ID"] = "missing"
                return [missing, {**valid, "Flow ID": "zero", "Flow Duration": 0}, valid]
        manager, _ = self.manager(FakeBackend(FakeHandle([packet(1_000_000), packet(2_000_000)])))
        with mock.patch("flow_extractor.FlowExtractor", MixedExtractor):
            session_id = self.start(manager)
            self.wait(manager, session_id, lambda row: row["parsed_packets"] == 2)
            manager.stop(session_id)
            state = self.wait(manager, session_id, lambda row: row["status"] in TERMINAL)
        self.assertEqual((state["flow_count"], state["prediction_count"], state["skipped_flows"]), (3, 1, 2))
        self.assertEqual(state["session_quality"], "degraded")
        with manager.download_path(session_id, "rejected").open(encoding="utf-8-sig", newline="") as source:
            rows = list(csv.DictReader(source))
        self.assertEqual([row["flow_id"] for row in rows], ["missing", "zero"])
        self.assertEqual([row["reason"] for row in rows], ["missing_feature", "invalid_duration"])
        self.assertTrue(all(row["session_quality"] == "degraded" for row in rows))

    def test_partial_inference_results_are_matched_by_input_index(self):
        class Selective(FakePredictor):
            def predict_batch(self, flows):
                return {"predictions": [{**self.predict([flows[1]])[0], "flow_index": 1}],
                    "rejected": [{"flow_index": 0, "reason": "history_limit", "detail": "Fixture history limit"}]}
        manager, _ = self.manager(FakeBackend(FakeHandle([packet(1_000_000), packet(2_000_000, True),
            packet(3_000_000), packet(4_000_000, True)])))
        manager.engine_factory = lambda *args: Selective()
        session_id = self.start(manager)
        self.wait(manager, session_id, lambda row: row["flow_count"] == 2)
        manager.stop(session_id)
        state = self.wait(manager, session_id, lambda row: row["status"] in TERMINAL)
        self.assertEqual((state["prediction_count"], state["skipped_flows"]), (1, 1))
        self.assertEqual(manager.results(session_id)["rows"][0]["end_us"], 4_000_000)

    def test_late_completed_flow_does_not_stop_later_predictions(self):
        from flow_extractor import FlowExtractor
        class LateExtractor(FlowExtractor):
            def feed(self, parsed):
                rows = super().feed(parsed)
                if rows and rows[0]["end_us"] == 4_000_000:
                    return [{**rows[0], "Flow ID": "late-copy", "end_us": 1_000_000}, *rows]
                return rows
        handle = FakeHandle([packet(1_000_000), packet(2_000_000, True)])
        manager, _ = self.manager(FakeBackend(handle))
        manager.clock = lambda: 200
        with mock.patch("flow_extractor.FlowExtractor", LateExtractor):
            session_id = self.start(manager)
            self.wait(manager, session_id, lambda row: row["prediction_count"] == 1)
            handle.packets.extend([packet(3_000_000), packet(4_000_000, True)])
            state = self.wait(manager, session_id, lambda row: row["prediction_count"] == 2)
            self.assertEqual(state["skipped_flow_reasons"], {"late_flow": 1})
            self.assertEqual(state["status"], "running")
            manager.stop(session_id)
            self.wait(manager, session_id, lambda row: row["status"] in TERMINAL)

    def test_unexpected_inference_error_remains_fatal(self):
        manager, backend = self.manager(FakeBackend(FakeHandle([packet(1_000_000), packet(2_000_000, True)])))
        predictor = FakePredictor()
        predictor.predict_batch = mock.Mock(side_effect=RuntimeError("Unexpected model error"))
        manager.engine_factory = lambda *args: predictor
        manager.clock = lambda: 200
        session_id = self.start(manager)
        state = self.wait(manager, session_id, lambda row: row["status"] in TERMINAL)
        self.assertEqual(state["status"], "incomplete")
        self.assertEqual(state["session_quality"], "incomplete")
        self.assertTrue(backend.handle.closed)


@unittest.skipUnless(importlib.util.find_spec("torch") and importlib.util.find_spec("pandas"), "Model packages unavailable")
class StreamTests(unittest.TestCase):
    @staticmethod
    def flows(count):
        from flow_extractor import NUMERIC_COLUMNS
        base = datetime(2026, 11, 20, tzinfo=timezone.utc)
        return [{**{name: "1" for name in NUMERIC_COLUMNS}, "Flow ID": f"strict:{index}",
            "Source IP": "192.0.2.1", "Destination IP": "198.51.100.2", "Flow Duration": "1000",
            "Protocol": "6", "event_time": (base + timedelta(seconds=index)).isoformat()}
            for index in range(count)]

    def test_mixed_and_all_invalid_batches_do_not_enter_history_for_all_models(self):
        import numpy as np
        from inference import InferenceEngine, MODEL_NAMES
        from stream_inference import StreamPredictor
        engine = InferenceEngine()
        for dataset in ("cicids2017", "cicddos2019"):
            for model in MODEL_NAMES:
                with self.subTest(dataset=dataset, model=model):
                    predictor = StreamPredictor(dataset, model, engine)
                    flows = self.flows(9)
                    del flows[1]["Flow IAT Mean"]
                    flows[2]["Flow Bytes/s"] = float("nan")
                    flows[3]["Source Port"] = 70000
                    flows[4]["Flow Duration"] = 0
                    flows[5]["Source IP"] = "invalid"
                    flows[6]["Flow IAT Std"] = 1e50
                    flows[7]["Flow Bytes/s"] = "1_000"  # float() accepts this; CSV cleaning does not.
                    result = predictor.predict_batch(flows)
                    self.assertEqual([row["flow_index"] for row in result["predictions"]], [0, 8])
                    self.assertEqual(sorted(row["flow_index"] for row in result["rejected"]), list(range(1, 8)))
                    self.assertEqual([row["valid_length"] for row in result["predictions"]], [1, 2])
                    baseline = StreamPredictor(dataset, model, engine).predict([flows[0], flows[8]])
                    np.testing.assert_allclose([row["score"] for row in result["predictions"]], [row["score"] for row in baseline], atol=1e-5, rtol=1e-5)
                    with mock.patch.object(predictor.bundle["model"], "forward", side_effect=AssertionError("Must not infer invalid input")):
                        invalid = predictor.predict_batch(flows[1:8])
                    self.assertEqual((invalid["predictions"], len(invalid["rejected"])), ([], 7))
                    self.assertEqual(predictor.total, 2)
                    self.assertEqual(next(iter(predictor.states.values()))["count"], 2)

    def test_scaled_nonfinite_and_history_limit_reject_only_affected_rows(self):
        import numpy as np
        from inference import InferenceEngine
        from stream_inference import StreamPredictor
        engine = InferenceEngine()
        for dataset in ("cicids2017", "cicddos2019"):
            with self.subTest(dataset=dataset):
                predictor = StreamPredictor(dataset, "A2_tcn_attention", engine)
                scaler = predictor.bundle["scaler"]
                transform = scaler.transform
                def nonfinite(values):
                    values = transform(values)
                    values[1, 0] = np.nan
                    return values
                with mock.patch.object(scaler, "transform", side_effect=nonfinite):
                    result = predictor.predict_batch(self.flows(3))
                self.assertEqual([row["valid_length"] for row in result["predictions"]], [1, 2])
                self.assertEqual(result["rejected"][0]["reason"], "non_finite_scaled")
                bounded = StreamPredictor(dataset, "A2_tcn_attention", engine, max_states=1)
                flows = self.flows(3)
                flows[1]["Destination IP"] = "198.51.100.3"
                result = bounded.predict_batch(flows)
                self.assertEqual([row["valid_length"] for row in result["predictions"]], [1, 2])
                self.assertEqual(result["rejected"][0]["reason"], "history_limit")

    def test_broken_preprocessor_and_nonfinite_logits_are_not_swallowed(self):
        import torch
        from inference import InferenceEngine
        from stream_inference import StreamPredictor
        engine = InferenceEngine()
        predictor = StreamPredictor("cicids2017", "A2_tcn_attention", engine)
        with mock.patch.object(predictor.bundle["processor"], "transform", side_effect=RuntimeError("Broken preprocessing")):
            with self.assertRaisesRegex(RuntimeError, "Broken preprocessing"):
                predictor.predict_batch(self.flows(1))
        with mock.patch.object(predictor.bundle["model"], "forward", return_value=torch.full((1, len(predictor.bundle["mapping"])), float("nan"))):
            with self.assertRaisesRegex(ValueError, "Logits"):
                predictor.predict_batch(self.flows(1))

    def test_stream_matches_csv_across_batches_and_blocks(self):
        import numpy as np
        import pandas as pd
        from inference import InferenceEngine
        from stream_inference import StreamPredictor
        runtime = APP / "runtime"
        runtime.mkdir(exist_ok=True)
        engine = InferenceEngine()
        for dataset in ("cicids2017", "cicddos2019"):
            with self.subTest(dataset=dataset):
                predictor = StreamPredictor(dataset, "A2_tcn_attention", engine)
                base = datetime(2026, 11, 20, tzinfo=timezone.utc)
                flows = []
                for index in range(80):
                    row = {name: "1" for name in predictor.bundle["schema"]["numeric_columns"]}
                    row.update({"Flow ID": f"synthetic:{index}", "Source IP": "192.0.2.1",
                        "Destination IP": "198.51.100.2", "Flow Duration": "1000", "Protocol": "6",
                        "event_time": (base + timedelta(seconds=index)).isoformat()})
                    flows.append(row)
                with tempfile.TemporaryDirectory(prefix="stream-", dir=runtime) as temporary:
                    path = Path(temporary) / "flows.csv"
                    pd.DataFrame(flows).to_csv(path, index=False)
                    observed = []
                    def observe(module, inputs, outputs):
                        observed.append(tuple(value.detach().cpu().numpy().copy() for value in (*inputs, outputs)))
                    hook = predictor.bundle["model"].register_forward_hook(observe)
                    try:
                        expected = engine.predict(path, dataset, "A2_tcn_attention")["records"]
                        offline = tuple(np.concatenate([item[i] for item in observed]) for i in range(3))
                        observed.clear()
                        actual = []
                        for begin in range(0, len(flows), 7):
                            actual.extend(predictor.predict(flows[begin:begin + 7]))
                        online = tuple(np.concatenate([item[i] for item in observed]) for i in range(3))
                    finally:
                        hook.remove()
                    np.testing.assert_array_equal(online[0], offline[0])  # Scaled inputs/history.
                    np.testing.assert_array_equal(online[1], offline[1])  # Masks.
                    np.testing.assert_allclose(online[2], offline[2], atol=1e-5, rtol=1e-5)
                self.assertEqual([row["predicted_label"] for row in actual], [row["predicted_label"] for row in expected])
                self.assertEqual([row["valid_length"] for row in actual], [row["valid_length"] for row in expected])
                np.testing.assert_allclose([row["score"] for row in actual], [row["score"] for row in expected], atol=1e-5, rtol=1e-5)
                self.assertEqual(actual[64]["valid_length"], 1)
                late = predictor.predict_batch(flows[:1])
                self.assertEqual(late["predictions"], [])
                self.assertEqual(late["rejected"][0]["reason"], "late_flow")

    def test_interleaved_hosts_equal_timestamps_and_midnight(self):
        import pandas as pd
        from inference import InferenceEngine
        from stream_inference import StreamPredictor
        engine = InferenceEngine()
        predictor = StreamPredictor("cicids2017", "A2_tcn_attention", engine)
        base = datetime(2026, 11, 20, 23, 59, 59, tzinfo=timezone.utc)
        flows = []
        for index, host in enumerate(("198.51.100.2", "198.51.100.3", "198.51.100.2", "198.51.100.2")):
            row = {name: "1" for name in predictor.bundle["schema"]["numeric_columns"]}
            row.update({"Flow ID": f"tie:{index}", "Source IP": "192.0.2.1", "Destination IP": host,
                "Flow Duration": "1000", "Protocol": "6",
                "event_time": (base + timedelta(seconds=index // 3)).isoformat()})
            flows.append(row)
        with tempfile.TemporaryDirectory(prefix="host-ties-", dir=APP / "runtime") as temporary:
            path = Path(temporary) / "flows.csv"
            pd.DataFrame(flows).to_csv(path, index=False)
            expected = engine.predict(path, "cicids2017", "A2_tcn_attention")["records"]
            actual = [predictor.predict([flow])[0] for flow in flows]
        self.assertEqual([row["valid_length"] for row in actual], [1, 1, 2, 1])
        self.assertEqual([row["valid_length"] for row in actual], [row["valid_length"] for row in expected])
        self.assertEqual([row["predicted_label"] for row in actual], [row["predicted_label"] for row in expected])


if __name__ == "__main__":
    unittest.main()
