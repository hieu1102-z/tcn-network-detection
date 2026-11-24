"""Synthetic parser and lifecycle functional tests."""
import ctypes
import csv
import json
import math
from pathlib import Path
import socket
import struct
import tempfile
import unittest
from unittest.mock import patch

from _bootstrap import APP
from capture_backend import CaptureBackend, CaptureError, Timeval, PcapHeader
from flow_extractor import FlowExtractor, FlowError, parse_packet, read_pcap

def frame(protocol=6, payload=b"", reverse=False, flags=0x10, padding=0, vlan=False, tcp_options=b"", fragment=0):
    src, dst = ("192.0.2.1", "198.51.100.2") if not reverse else ("198.51.100.2", "192.0.2.1")
    sport, dport = (50000, 443) if not reverse else (443, 50000)
    if protocol == 6:
        assert len(tcp_options) % 4 == 0
        header = struct.pack("!HHIIBBHHH", sport, dport, 0, 0,
                             ((20 + len(tcp_options)) // 4) << 4, flags, 4096, 0, 0) + tcp_options
    elif protocol == 17:
        header = struct.pack("!HHHH", sport, dport, 8 + len(payload), 0)
    else:
        header = b"\x00" * 8
    ip = struct.pack("!BBHHHBBH4s4s", 0x45, 0, 20 + len(header) + len(payload), 0,
                     fragment, 64, protocol, 0, socket.inet_aton(src), socket.inet_aton(dst))
    ethernet = b"\x00" * 12 + (b"\x81\x00\x00\x01\x08\x00" if vlan else b"\x08\x00")
    return ethernet + ip + header + payload + b"\x00" * padding


def packet(timestamp, **options):
    return parse_packet(frame(**options), timestamp)


class CaptureTests(unittest.TestCase):
    def test_all_thirteen_features_against_independent_tcp_udp_table(self):
        # IATs [1000,3000,6000] us; fwd lengths [8,10], bwd [4,6].
        expected = {"Flow Duration": 10000, "Source Port": 50000, "Destination Port": 443,
            "Total Fwd Packets": 2, "Total Backward Packets": 2,
            "Total Length of Fwd Packets": 18, "Total Length of Bwd Packets": 10,
            "Fwd Packet Length Mean": 9, "Bwd Packet Length Mean": 5,
            "Flow IAT Mean": 10000 / 3, "Flow IAT Std": math.sqrt(19_000_000 / 3),
            "Flow Bytes/s": 2800, "Flow Packets/s": 400}
        for protocol in (6, 17):
            with self.subTest(protocol=protocol):
                extractor = FlowExtractor()
                rows = []
                for at, options in ((0, {"payload": b"AAA", "padding": 5}),
                        (1000, {"reverse": True, "payload": b"BBBB"}),
                        (4000, {"payload": b"C" * 10}),
                        (10000, {"reverse": True, "payload": b"D" * 6, "flags": 0x11})):
                    rows.extend(extractor.feed(packet(at, protocol=protocol, **options)))
                rows.extend(extractor.flush())
                self.assertEqual(len(rows), 1)
                self.assertEqual(rows[0]["Protocol"], protocol)
                for name, value in expected.items():
                    if name in {"Flow IAT Mean", "Flow IAT Std"}:
                        self.assertTrue(math.isclose(rows[0][name], value, abs_tol=1e-6, rel_tol=1e-6), name)
                    else:
                        self.assertEqual(rows[0][name], value, name)

    def test_parser_headers_padding_options_vlan(self):
        normal = parse_packet(frame(payload=b"AB", padding=6), 123)
        self.assertTrue(normal["valid"])
        self.assertEqual(normal["payload_length"], 8)
        self.assertEqual(normal["ip_payload_length"], 2)
        self.assertNotIn("data", normal)
        self.assertEqual(normal["src_port"], 50000)
        tagged = parse_packet(frame(protocol=6, payload=b"ABC", vlan=True, tcp_options=b"\x01" * 4), 123)
        self.assertEqual(tagged["payload_length"], 3)
        self.assertEqual(tagged["vlan_count"], 1)
        udp = parse_packet(frame(protocol=17, payload=b"DNS"), 123)
        self.assertEqual(udp["protocol"], 17)
        self.assertEqual(udp["payload_length"], 3)

    def test_packet_rejections_and_outer_protocol(self):
        self.assertEqual(parse_packet(b"bad", 1)["reason"], "truncated_ethernet")
        original = frame()
        self.assertEqual(parse_packet(original, 1, len(original) + 1)["reason"], "capture_truncated")
        self.assertEqual(packet(1, fragment=0x2000)["reason"], "ipv4_fragment")
        self.assertEqual(packet(1, protocol=1)["reason"], "unsupported_ip_protocol")
        self.assertEqual(parse_packet(original, 1, local_ips={"203.0.113.8"})["reason"], "outside_local_host")
        self.assertTrue(parse_packet(original, 1, local_ips={"192.0.2.1"})["valid"])
        malformed = bytearray(frame())
        malformed[14 + 20 + 12] = 0xF0
        self.assertEqual(parse_packet(malformed, 1)["reason"], "malformed_tcp_header")

    def test_bidirectional_counts_iat_and_fin(self):
        extractor = FlowExtractor()
        self.assertEqual(extractor.feed(packet(1_000_000, payload=b"123", padding=2)), [])
        self.assertEqual(extractor.feed(packet(1_001_000, reverse=True, payload=b"12")), [])
        rows = extractor.feed(packet(1_003_000, flags=0x11, padding=6))
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row["close_reason"], "fin")
        self.assertEqual(row["Total Fwd Packets"], 2)
        self.assertEqual(row["Total Backward Packets"], 1)
        self.assertEqual(row["Total Length of Fwd Packets"], 11)
        self.assertEqual(row["Total Length of Bwd Packets"], 2)
        self.assertEqual(row["Fwd Packet Length Mean"], 5.5)
        self.assertEqual(row["Flow Duration"], 3000)
        self.assertEqual(row["Flow IAT Mean"], 1500)
        self.assertAlmostEqual(row["Flow IAT Std"], math.sqrt(500000))
        self.assertAlmostEqual(row["Flow Packets/s"], 1000)
        self.assertEqual(extractor.active_count, 0)

    def test_rst_timer_singleton_and_timeout_orientation(self):
        extractor = FlowExtractor()
        extractor.feed(packet(0))
        self.assertEqual(extractor.feed(packet(1, flags=0x14)), [])
        self.assertEqual(extractor.advance(120_000_000), [])
        rows = extractor.advance(120_000_001)
        self.assertEqual(rows[0]["close_reason"], "timeout")
        self.assertEqual(extractor.active_count, 0)
        self.assertEqual(extractor.state_count, 1)
        extractor.feed(packet(121_000_000, reverse=True))
        extractor.feed(packet(121_000_001, flags=0x11))
        # Timeout starts a new segment preserving the pinned orientation, and
        # firstPacket is still forward in the pinned implementation.
        self.assertEqual(extractor.state_count, 0)
        extractor.feed(packet(122_000_000))
        self.assertEqual(extractor.flush(), [])
        self.assertEqual(extractor.stats["singleton_skipped"], 1)

    def test_zero_duration_late_and_state_limit(self):
        extractor = FlowExtractor(max_states=1)
        extractor.feed(packet(10))
        rows = extractor.feed(packet(10, flags=0x11))
        self.assertTrue(math.isinf(rows[0]["Flow Packets/s"]))
        self.assertTrue(math.isnan(rows[0]["Flow Bytes/s"]))
        self.assertEqual(rows[0]["Flow IAT Std"], 0)
        with self.assertRaises(FlowError):
            extractor.feed(packet(9))
        bounded = FlowExtractor(max_states=1)
        bounded.feed(packet(10))
        changed = packet(11)
        changed["src_port"] = 50001
        with self.assertRaises(FlowError):
            bounded.feed(changed)

    def test_no_elevation_when_windows_admin_only_or_unknown(self):
        backend = CaptureBackend()
        backend.system = "Windows"
        with patch("capture_backend.windows_admin_only", return_value=1), patch.object(backend, "_load") as loader:
            with self.assertRaises(CaptureError):
                backend.open("anything")
            loader.assert_not_called()
        with patch("capture_backend.windows_admin_only", return_value=None), patch.object(backend, "_load") as loader:
            with self.assertRaises(CaptureError):
                backend.interfaces()
            loader.assert_not_called()
        self.assertEqual(ctypes.sizeof(Timeval), 2 * ctypes.sizeof(ctypes.c_long))
        self.assertEqual(ctypes.sizeof(PcapHeader), ctypes.sizeof(Timeval) + 8)

    def test_missing_linux_library_does_not_spawn_or_create_external_tempfiles(self):
        backend = CaptureBackend()
        backend.system = "Linux"
        backend.backend = "libpcap"
        with patch("capture_backend.C.CDLL", side_effect=OSError("missing")) as loader, \
                patch("capture_backend.platform.machine", return_value="x86_64"), \
                patch("subprocess.Popen", side_effect=AssertionError("No compiler/loader commands allowed")), \
                patch("tempfile.NamedTemporaryFile", side_effect=AssertionError("No external tempfile allowed")):
            with self.assertRaises(CaptureError):
                backend._load()
            self.assertEqual([item.args[0] for item in loader.call_args_list],
                             ["libpcap.so.1", "libpcap.so.0.8", "libpcap.so"])

    def test_linux_permission_uses_effective_cap_net_raw_and_never_opens_without_it(self):
        from capture_backend import linux_capture_permission
        for text, expected in (("CapEff:\t0000000000002000\n", True),
                               ("CapEff:\t0000000000000000\n", False), ("Other:\t0\n", None)):
            with patch("capture_backend.Path.read_text", return_value=text):
                self.assertIs(linux_capture_permission(), expected)
        backend = CaptureBackend()
        backend.system, backend.backend = "Linux", "libpcap"
        for allowed in (False, None):
            with patch("capture_backend.linux_capture_permission", return_value=allowed), patch.object(backend, "_load") as loader:
                with self.assertRaises(CaptureError):
                    backend.open("eth0")
                loader.assert_not_called()

    def test_classic_pcap_reader_and_synthetic_fixture(self):
        data = frame(protocol=17, payload=b"SYNTHETIC")
        raw = (b"\xd4\xc3\xb2\xa1" + struct.pack("<HHIIII", 2, 4, 0, 0, 65535, 1)
               + struct.pack("<IIII", 100, 123, len(data), len(data)) + data)
        runtime = APP / "runtime"
        runtime.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=runtime) as temporary:
            path = Path(temporary) / "synthetic.pcap"
            path.write_bytes(raw)
            packets = list(read_pcap(path))
            self.assertEqual(len(packets), 1)
            self.assertEqual(packets[0]["timestamp_us"], 100_000_123)
            self.assertTrue(parse_packet(**{key: packets[0][key] for key in ("data", "timestamp_us", "wire_length")})["valid"])
            path.write_bytes(raw[:-1])
            with self.assertRaises(FlowError):
                list(read_pcap(path))

    def test_shipped_fixture_is_small_synthetic_regression_only(self):
        expected = json.loads((APP / "fixtures" / "synthetic_expected.json").read_text(encoding="utf-8"))
        self.assertTrue(expected["synthetic"])
        extractor = FlowExtractor()
        rows, count = [], 0
        for captured in read_pcap(APP / "fixtures" / "synthetic_tcp_udp.pcap"):
            parsed = parse_packet(captured["data"], captured["timestamp_us"], captured["wire_length"])
            rows.extend(extractor.feed(parsed))
            count += 1
        rows.extend(extractor.flush())
        self.assertEqual(count, expected["packet_count"])
        self.assertEqual(len(rows), expected["flow_count"])
        self.assertEqual(extractor.stats["singleton_skipped"], expected["singleton_skipped"])
        for row, name in zip(rows, ("tcp", "udp")):
            values = expected[name]
            self.assertEqual(row["Total Fwd Packets"], values["forward_packets"])
            self.assertEqual(row["Total Backward Packets"], values["backward_packets"])
            self.assertEqual(row["Total Length of Fwd Packets"], values["forward_bytes"])
            self.assertEqual(row["Total Length of Bwd Packets"], values["backward_bytes"])
            self.assertEqual(row["Flow Duration"], values["duration_us"])

if __name__ == "__main__":
    unittest.main()
