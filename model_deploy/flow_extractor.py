"""IPv4 TCP/UDP flow features for the course-project live demo.

No payloads are retained: parse_packet returns header metadata and lengths only.
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import hashlib
import math
from pathlib import Path
import socket
import struct

CONTRACT = "legacy-captured-tail-v1"
FLOW_TIMEOUT_US = 120_000_000
NUMERIC_COLUMNS = ["Flow Duration", "Source Port", "Destination Port", "Total Fwd Packets",
                   "Total Backward Packets", "Total Length of Fwd Packets", "Total Length of Bwd Packets",
                   "Fwd Packet Length Mean", "Bwd Packet Length Mean", "Flow IAT Mean", "Flow IAT Std",
                   "Flow Bytes/s", "Flow Packets/s"]


def iso_time(value):
    seconds, micros = divmod(int(value), 1_000_000)
    return datetime.fromtimestamp(seconds, timezone.utc).replace(microsecond=micros).isoformat()


def parse_packet(data, timestamp_us, wire_length=None, local_ips=None):
    """Return only parsed headers and lengths, or {valid:False, reason:...}.

    payload_length counts captured bytes after the transport header (padding
    included), following the demo's legacy-captured-tail-v1 contract.
    """
    def reject(reason):
        return {"valid": False, "reason": reason}
    data = memoryview(data)
    if len(data) < 14:
        return reject("truncated_ethernet")
    if wire_length is not None and len(data) < wire_length:
        return reject("capture_truncated")
    ethertype = struct.unpack_from("!H", data, 12)[0]
    offset = 14
    vlan_count = 0
    while ethertype in (0x8100, 0x88A8):
        if vlan_count >= 2:
            return reject("unsupported_vlan_depth")
        if len(data) < offset + 4:
            return reject("truncated_vlan")
        ethertype = struct.unpack_from("!H", data, offset + 2)[0]
        offset += 4
        vlan_count += 1
    if ethertype != 0x0800:
        return reject("ipv6" if ethertype == 0x86DD else "unsupported_ethertype")
    if len(data) < offset + 20:
        return reject("truncated_ipv4")
    version_ihl = data[offset]
    ip_header = (version_ihl & 15) * 4
    if version_ihl >> 4 != 4 or ip_header < 20:
        return reject("malformed_ipv4")
    total = struct.unpack_from("!H", data, offset + 2)[0]
    if total < ip_header or len(data) < offset + total:
        return reject("truncated_or_malformed_ipv4")
    if struct.unpack_from("!H", data, offset + 6)[0] & 0x3FFF:
        return reject("ipv4_fragment")
    protocol = data[offset + 9]
    if protocol not in (6, 17):
        return reject("unsupported_ip_protocol")
    src_ip = socket.inet_ntoa(bytes(data[offset + 12:offset + 16]))
    dst_ip = socket.inet_ntoa(bytes(data[offset + 16:offset + 20]))
    if local_ips is not None and src_ip not in local_ips and dst_ip not in local_ips:
        return reject("outside_local_host")
    transport = offset + ip_header
    available = total - ip_header
    minimum = 20 if protocol == 6 else 8
    if available < minimum:
        return reject("truncated_transport")
    src_port, dst_port = struct.unpack_from("!HH", data, transport)
    fin = rst = False
    if protocol == 6:
        header_length = (data[transport + 12] >> 4) * 4
        if header_length < 20 or available < header_length:
            return reject("malformed_tcp_header")
        fin = bool(data[transport + 13] & 1)
        rst = bool(data[transport + 13] & 4)
    else:
        header_length = 8
        udp_length = struct.unpack_from("!H", data, transport + 4)[0]
        if udp_length < 8 or udp_length > available:
            return reject("malformed_udp_length")
        if udp_length != available:
            return reject("udp_ip_length_mismatch")
    payload_offset = transport + header_length
    return {"valid": True, "src_ip": src_ip, "dst_ip": dst_ip, "src_port": src_port,
            "dst_port": dst_port, "protocol": protocol, "timestamp_us": int(timestamp_us),
            "fin": fin, "rst": rst, "payload_length": len(data) - payload_offset,
            "ip_payload_length": offset + total - payload_offset,
            "captured_length": len(data), "wire_length": wire_length if wire_length is not None else len(data),
            "vlan_count": vlan_count, "large_packet": total > 1500}


class FlowError(ValueError):
    pass


class _Flow:
    def __init__(self, packet, sequence, orientation=None):
        self.orientation = orientation or (packet["src_ip"], packet["src_port"], packet["dst_ip"], packet["dst_port"], packet["protocol"])
        self.start = self.last = packet["timestamp_us"]
        self.sequence = sequence
        self.counts, self.lengths = [1, 0], [packet["payload_length"], 0]
        self.iat_count, self.iat_mean, self.iat_m2 = 0, 0.0, 0.0
        self.large_packets = int(packet.get("large_packet", False))
        # In the pinned reference, firstPacket is counted forward even when a
        # timeout segment preserves the previous tuple's recorded orientation.

    def add(self, packet):
        delta = packet["timestamp_us"] - self.last
        if delta < 0:
            raise FlowError("Packet timestamp đi lùi trong flow; không thể giữ đúng thứ tự xử lý.")
        self.iat_count += 1
        change = delta - self.iat_mean
        self.iat_mean += change / self.iat_count
        self.iat_m2 += change * (delta - self.iat_mean)
        self.last = packet["timestamp_us"]
        # Pinned BasicFlow uses source IP to decide direction.
        direction = 0 if packet["src_ip"] == self.orientation[0] else 1
        self.counts[direction] += 1
        self.lengths[direction] += packet["payload_length"]
        self.large_packets += int(packet.get("large_packet", False))

    def row(self, reason):
        src, sport, dst, dport, protocol = self.orientation
        duration = self.last - self.start
        n = sum(self.counts)
        identity = f"{src}:{sport}>{dst}:{dport}/{protocol}@{self.start}:{self.sequence}"
        return {"Flow ID": hashlib.sha256(identity.encode("ascii")).hexdigest()[:24],
                "Source IP": src, "Destination IP": dst, "Source Port": sport,
                "Destination Port": dport, "Protocol": protocol, "event_time": iso_time(self.start),
                "start_us": self.start, "end_us": self.last, "end_time": iso_time(self.last),
                "Flow Duration": duration, "Total Fwd Packets": self.counts[0],
                "Total Backward Packets": self.counts[1],
                "Total Length of Fwd Packets": self.lengths[0], "Total Length of Bwd Packets": self.lengths[1],
                "Fwd Packet Length Mean": self.lengths[0] / self.counts[0] if self.counts[0] else 0,
                "Bwd Packet Length Mean": self.lengths[1] / self.counts[1] if self.counts[1] else 0,
                "Flow IAT Mean": self.iat_mean if self.iat_count else float("nan"),
                "Flow IAT Std": math.sqrt(max(0.0, self.iat_m2 / (self.iat_count - 1))) if self.iat_count > 1 else 0.0 if self.iat_count else float("nan"),
                "Flow Bytes/s": sum(self.lengths) * 1_000_000 / duration if duration else float("inf") if sum(self.lengths) else float("nan"),
                "Flow Packets/s": n * 1_000_000 / duration if duration else float("inf"),
                "close_reason": reason, "feature_contract": CONTRACT,
                "large_packet_count": self.large_packets}


class FlowExtractor:
    def __init__(self, timeout_us=FLOW_TIMEOUT_US, max_states=10_000):
        self.timeout_us = int(timeout_us)
        self.max_states = int(max_states)
        self.flows = {}
        self.orientations = {}  # Timer-completed tuple orientation survives until a new segment.
        self.stats = Counter()
        self._sequence = 0
        self._latest_packet = None

    @property
    def active_count(self):
        return len(self.flows)

    @property
    def state_count(self):
        return len(self.flows) + len(self.orientations)

    @staticmethod
    def key(packet):
        a = (packet["src_ip"], packet["src_port"])
        b = (packet["dst_ip"], packet["dst_port"])
        return (min(a, b), max(a, b), packet["protocol"])

    def _new(self, key, packet, orientation=None):
        if key not in self.flows and key not in self.orientations and len(self.flows) + len(self.orientations) >= self.max_states:
            self.stats["state_limit"] += 1
            raise FlowError("Đã đạt giới hạn state flow; dừng phiên thay vì âm thầm bỏ dữ liệu.")
        self._sequence += 1
        self.flows[key] = _Flow(packet, self._sequence, orientation)
        self.orientations.pop(key, None)

    def _emit(self, flow, reason):
        if sum(flow.counts) <= 1:
            self.stats["singleton_skipped"] += 1
            return []
        self.stats["flows_emitted"] += 1
        self.stats["closed_" + reason] += 1
        return [flow.row(reason)]

    def feed(self, packet):
        if not packet.get("valid", False):
            self.stats["rejected_packets"] += 1
            self.stats[packet.get("reason", "invalid_packet")] += 1
            return []
        now = packet["timestamp_us"]
        if self._latest_packet is not None and now < self._latest_packet:
            self.stats["late_packets"] += 1
            raise FlowError("Packet timestamp đến muộn; dừng phiên để không thay đổi dự đoán đã phát.")
        self._latest_packet = now
        self.stats["accepted_packets"] += 1
        self.stats["large_packets"] += int(packet.get("large_packet", False))
        key = self.key(packet)
        current = self.flows.get(key)
        if current is None:
            self._new(key, packet, self.orientations.get(key))
            return []
        if now - current.start > self.timeout_us:
            result = self._emit(current, "timeout")
            self._new(key, packet, current.orientation)
            return result
        current.add(packet)
        if packet.get("fin", False):
            del self.flows[key]
            self.orientations.pop(key, None)
            return self._emit(current, "fin")
        return []

    def advance(self, now_us):
        rows = []
        for key, flow in list(self.flows.items()):
            if int(now_us) - flow.start > self.timeout_us:
                rows.extend(self._emit(flow, "timeout"))
                self.orientations[key] = flow.orientation
                del self.flows[key]
        return rows

    def flush(self):
        rows = []
        for flow in self.flows.values():
            rows.extend(self._emit(flow, "stop"))
        self.flows.clear()
        self.orientations.clear()
        return rows


def read_pcap(path):
    """Read classic Ethernet PCAP using stdlib only; never write raw packets.

    PCAPNG/link types outside Ethernet fail explicitly. Nanosecond captures are
    converted by flooring timestamps to the microsecond contract.
    """
    with Path(path).open("rb") as source:
        header = source.read(24)
        if len(header) != 24:
            raise FlowError("PCAP header thiếu dữ liệu.")
        formats = {b"\xd4\xc3\xb2\xa1": ("<", 1), b"\xa1\xb2\xc3\xd4": (">", 1),
                   b"\x4d\x3c\xb2\xa1": ("<", 1000), b"\xa1\xb2\x3c\x4d": (">", 1000)}
        if header[:4] not in formats:
            raise FlowError("Chỉ hỗ trợ classic PCAP cho fixture kiểm thử; chưa hỗ trợ PCAPNG.")
        endian, divisor = formats[header[:4]]
        major, minor, _, _, snaplen, link = struct.unpack(endian + "HHIIII", header[4:])
        if (major, minor) != (2, 4) or link != 1:
            raise FlowError("PCAP version/link type không được hỗ trợ (cần Ethernet v2.4).")
        if snaplen > 16 * 1024 * 1024:
            raise FlowError("PCAP snaplen quá lớn.")
        while True:
            record = source.read(16)
            if not record:
                return
            if len(record) != 16:
                raise FlowError("PCAP record header bị cắt.")
            seconds, fraction, captured, length = struct.unpack(endian + "IIII", record)
            if captured > snaplen or captured > length or captured > 16 * 1024 * 1024:
                raise FlowError("PCAP record length không hợp lệ.")
            data = source.read(captured)
            if len(data) != captured:
                raise FlowError("PCAP packet bị cắt trên đĩa.")
            yield {"data": data, "timestamp_us": seconds * 1_000_000 + fraction // divisor,
                   "wire_length": length, "captured_length": captured}
