"""Read-only native pcap adapter. Standard library only; never installs/elevates.

No device is opened by probe() or interfaces(). open() is an explicit action.
"""
from __future__ import annotations

import ctypes as C
import ipaddress
import os
from pathlib import Path
import platform
import socket
import struct
import threading


class CaptureError(RuntimeError):
    pass


class Timeval(C.Structure):
    # Windows long is 32-bit; native Linux x86_64 long is 64-bit.
    _fields_ = [("tv_sec", C.c_long), ("tv_usec", C.c_long)]


class PcapHeader(C.Structure):
    _fields_ = [("ts", Timeval), ("caplen", C.c_uint32), ("length", C.c_uint32)]


class PcapAddress(C.Structure):
    pass


PcapAddress._fields_ = [("next", C.POINTER(PcapAddress)), ("addr", C.c_void_p),
                       ("netmask", C.c_void_p), ("broadaddr", C.c_void_p), ("dstaddr", C.c_void_p)]


class PcapInterface(C.Structure):
    pass


PcapInterface._fields_ = [("next", C.POINTER(PcapInterface)), ("name", C.c_char_p),
                         ("description", C.c_char_p), ("addresses", C.POINTER(PcapAddress)),
                         ("flags", C.c_uint32)]


class BpfProgram(C.Structure):
    _fields_ = [("length", C.c_uint), ("instructions", C.c_void_p)]


def _text(value):
    return value.decode("utf-8", errors="replace") if value else ""


def windows_admin_only():
    """Read configuration before any API that could invoke NpcapHelper/UAC."""
    try:
        import winreg
        flags = winreg.KEY_READ | getattr(winreg, "KEY_WOW64_64KEY", 0)
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                            r"SYSTEM\CurrentControlSet\Services\npcap\Parameters", 0, flags) as key:
            value, _ = winreg.QueryValueEx(key, "AdminOnly")
            return int(value)
    except (OSError, ValueError, ImportError):
        return None


def linux_capture_permission():
    try:
        status = Path("/proc/self/status").read_text(encoding="ascii")
        bits = next(line.split()[1] for line in status.splitlines() if line.startswith("CapEff:"))
        return bool(int(bits, 16) & (1 << 13))  # CAP_NET_RAW
    except (OSError, StopIteration, ValueError):
        return None


class CaptureBackend:
    def __init__(self):
        self.system = platform.system()
        self.backend = "npcap" if self.system == "Windows" else "libpcap" if self.system == "Linux" else "unsupported"
        self._lib = None
        self._dll_context = None

    def _permission(self):
        if self.system == "Windows":
            setting = windows_admin_only()
            if setting is None:
                return "unknown", "Không đọc được cấu hình AdminOnly; không mở capture để tránh yêu cầu nâng quyền."
            if setting != 0:
                return "denied", "Npcap bật AdminOnly; ứng dụng không yêu cầu UAC hoặc tự nâng quyền."
            return "not_restricted", "Npcap không bật AdminOnly; quyền mở interface sẽ được kiểm tra khi Start."
        if self.system == "Linux":
            permitted = linux_capture_permission()
            if permitted is True:
                return "not_restricted", "Tiến trình hiện có CAP_NET_RAW; quyền mở interface được kiểm tra khi Start."
            if permitted is False:
                return "denied", "Tiến trình không có CAP_NET_RAW để capture; ứng dụng không thay đổi capability hoặc dùng sudo."
            return "unknown", "Không xác định được quyền capture Linux; không tự cấp quyền."
        return "denied", "Chỉ hỗ trợ Windows x64 và Linux x86_64."

    def _load(self):
        if self._lib is not None:
            return self._lib
        if C.sizeof(C.c_void_p) != 8 or platform.machine().lower() not in {"amd64", "x86_64"}:
            raise CaptureError("Backend chỉ được hỗ trợ cho hệ điều hành/Python x64.")
        try:
            if self.system == "Windows":
                directory = Path(os.environ.get("WINDIR", r"C:\Windows")) / "System32" / "Npcap"
                path = directory / "wpcap.dll"
                if not path.is_file():
                    raise CaptureError("Không có Npcap hệ thống; không tải hoặc copy DLL từ máy khác.")
                if hasattr(os, "add_dll_directory"):
                    self._dll_context = os.add_dll_directory(str(directory))
                lib = C.CDLL(str(path))  # libpcap ABI is cdecl, not WinDLL/stdcall.
            elif self.system == "Linux":
                # find_library() may invoke gcc and create a temporary file
                # outside the app when a library is absent. Native loader
                # lookup alone is read-only and honors installed linker paths.
                lib = None
                for soname in ("libpcap.so.1", "libpcap.so.0.8", "libpcap.so"):
                    try:
                        lib = C.CDLL(soname)
                        break
                    except OSError:
                        continue
                if lib is None:
                    raise CaptureError("Không tìm thấy libpcap đã cài trên máy Linux.")
            else:
                raise CaptureError("Hệ điều hành chưa được hỗ trợ.")
            signatures = {
                "pcap_lib_version": ([], C.c_char_p),
                "pcap_findalldevs": ([C.POINTER(C.POINTER(PcapInterface)), C.c_char_p], C.c_int),
                "pcap_freealldevs": ([C.POINTER(PcapInterface)], None),
                "pcap_open_live": ([C.c_char_p, C.c_int, C.c_int, C.c_int, C.c_char_p], C.c_void_p),
                "pcap_setnonblock": ([C.c_void_p, C.c_int, C.c_char_p], C.c_int),
                "pcap_datalink": ([C.c_void_p], C.c_int),
                "pcap_next_ex": ([C.c_void_p, C.POINTER(C.POINTER(PcapHeader)), C.POINTER(C.POINTER(C.c_ubyte))], C.c_int),
                "pcap_geterr": ([C.c_void_p], C.c_char_p),
                "pcap_stats": ([C.c_void_p, C.c_void_p], C.c_int),
                "pcap_close": ([C.c_void_p], None),
                "pcap_compile": ([C.c_void_p, C.POINTER(BpfProgram), C.c_char_p, C.c_int, C.c_uint32], C.c_int),
                "pcap_setfilter": ([C.c_void_p, C.POINTER(BpfProgram)], C.c_int),
                "pcap_freecode": ([C.POINTER(BpfProgram)], None),
            }
            for name, (args, result) in signatures.items():
                method = getattr(lib, name)
                method.argtypes, method.restype = args, result
            self._lib = lib
            return lib
        except (OSError, AttributeError) as exc:
            raise CaptureError(f"Không nạp được API {self.backend}: {exc}") from exc

    def probe(self):
        permission, permission_reason = self._permission()
        result = {"backend": self.backend, "available": False, "permission": permission,
                  "status": "unavailable", "reason": permission_reason, "version": None,
                  "capture_opened": False}
        try:
            lib = self._load()
            result["version"] = _text(lib.pcap_lib_version())
            result["available"] = True
            result["status"] = "ready_to_check" if permission == "not_restricted" else "permission_" + permission
        except CaptureError as exc:
            result["reason"] = str(exc)
        return result

    def interfaces(self):
        # Enumeration does not open capture handles, but stay conservative when
        # Windows configuration cannot rule out the elevation helper path.
        if self.system == "Windows" and self._permission()[0] != "not_restricted":
            raise CaptureError(self._permission()[1])
        lib = self._load()
        head = C.POINTER(PcapInterface)()
        error = C.create_string_buffer(256)
        if lib.pcap_findalldevs(C.byref(head), error) != 0:
            raise CaptureError("Không liệt kê được interface: " + _text(error.value))
        items = []
        try:
            current = head
            while current:
                interface = current.contents
                name = _text(interface.name)
                addresses = []
                entry = interface.addresses
                while entry:
                    address = entry.contents
                    if address.addr:
                        raw = C.string_at(address.addr, 16)
                        if struct.unpack("=H", raw[:2])[0] == socket.AF_INET:
                            addresses.append(socket.inet_ntoa(raw[4:8]))
                    entry = address.next
                loopback = bool(interface.flags & 1)
                supported = bool(addresses) and not loopback and name != "any"
                reason = "" if supported else "Chỉ hỗ trợ interface IPv4 riêng, không loopback hoặc Linux any."
                items.append({"id": name, "name": name, "description": _text(interface.description) or name,
                              "ipv4": sorted(set(addresses)), "ipv4_addresses": sorted(set(addresses)),
                              "loopback": loopback, "supported": supported, "reason": reason,
                              "link_type_verified": False})
                current = interface.next
        finally:
            if head:
                lib.pcap_freealldevs(head)
        return items

    def open(self, interface_id, local_ips=None):
        permission, reason = self._permission()
        if permission != "not_restricted":
            raise CaptureError(reason)
        interface = next((item for item in self.interfaces() if item["id"] == interface_id), None)
        if interface is None or not interface["supported"]:
            raise CaptureError("Interface không tồn tại hoặc nằm ngoài phạm vi hỗ trợ.")
        ips = [str(ipaddress.IPv4Address(value)) for value in (local_ips or interface["ipv4"])]
        if not ips or not set(ips).issubset(interface["ipv4"]):
            raise CaptureError("IPv4 filter phải thuộc interface được chọn.")
        lib = self._load()
        error = C.create_string_buffer(256)
        handle = lib.pcap_open_live(interface_id.encode("utf-8"), 65535, 0, 100, error)
        if not handle:
            raise CaptureError("Không mở được capture bằng quyền hiện tại: " + _text(error.value))
        try:
            if lib.pcap_datalink(handle) != 1:
                raise CaptureError("Interface không trả frame Ethernet; không hỗ trợ link type này.")
            if lib.pcap_setnonblock(handle, 1, error) != 0:
                raise CaptureError("Không bật được capture nonblocking: " + _text(error.value))
            expression = "ip and (tcp or udp) and (" + " or ".join("host " + ip for ip in ips) + ")"
            program = BpfProgram()
            if lib.pcap_compile(handle, C.byref(program), expression.encode("ascii"), 1, 0xFFFFFFFF) != 0:
                raise CaptureError("Không compile được filter: " + _text(lib.pcap_geterr(handle)))
            try:
                if lib.pcap_setfilter(handle, C.byref(program)) != 0:
                    raise CaptureError("Không đặt được filter: " + _text(lib.pcap_geterr(handle)))
            finally:
                lib.pcap_freecode(C.byref(program))
            return CaptureHandle(lib, handle, ips)
        except Exception:
            lib.pcap_close(handle)
            raise


class CaptureHandle:
    def __init__(self, lib, handle, local_ips):
        self.lib, self.handle, self.local_ips = lib, handle, tuple(local_ips)
        self._lock = threading.Lock()

    def read(self):
        with self._lock:
            return self._read()

    def _read(self):
        if self.handle is None:
            return None
        header = C.POINTER(PcapHeader)()
        data = C.POINTER(C.c_ubyte)()
        result = self.lib.pcap_next_ex(self.handle, C.byref(header), C.byref(data))
        if result in (0, -2):
            return None
        if result != 1:
            raise CaptureError("Lỗi đọc packet: " + _text(self.lib.pcap_geterr(self.handle)))
        item = header.contents
        if item.caplen > 65535 or item.caplen > item.length:
            raise CaptureError("Packet header có caplen không hợp lệ.")
        return {"timestamp_us": int(item.ts.tv_sec) * 1_000_000 + int(item.ts.tv_usec),
                "data": C.string_at(data, item.caplen), "wire_length": int(item.length),
                "captured_length": int(item.caplen)}

    def stats(self):
        with self._lock:
            return self._stats()

    def _stats(self):
        if self.handle is None:
            return {"received": 0, "dropped": 0, "interface_dropped": 0}
        # Npcap extends pcap_stat; reserve enough space for the native extension.
        counters = (C.c_uint32 * 16)()
        if self.lib.pcap_stats(self.handle, C.byref(counters)) != 0:
            raise CaptureError("Không đọc được thống kê capture: " + _text(self.lib.pcap_geterr(self.handle)))
        return {"received": int(counters[0]), "dropped": int(counters[1]), "interface_dropped": int(counters[2])}

    def close(self):
        with self._lock:
            if self.handle is not None:
                self.lib.pcap_close(self.handle)
                self.handle = None
