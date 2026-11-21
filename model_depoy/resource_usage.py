"""Best-effort process CPU/current RSS using the standard library only."""
import os
from pathlib import Path
import platform
import time


def current_rss():
    """Return (bytes, kind), reporting a peak fallback honestly as a peak."""
    system = platform.system()
    try:
        if system == "Windows":
            import ctypes as C
            from ctypes import wintypes as W

            class ProcessMemoryCounters(C.Structure):
                _fields_ = [("cb", W.DWORD), ("PageFaultCount", W.DWORD),
                    ("PeakWorkingSetSize", C.c_size_t), ("WorkingSetSize", C.c_size_t),
                    ("QuotaPeakPagedPoolUsage", C.c_size_t), ("QuotaPagedPoolUsage", C.c_size_t),
                    ("QuotaPeakNonPagedPoolUsage", C.c_size_t), ("QuotaNonPagedPoolUsage", C.c_size_t),
                    ("PagefileUsage", C.c_size_t), ("PeakPagefileUsage", C.c_size_t)]

            kernel = C.WinDLL("kernel32", use_last_error=True)
            psapi = C.WinDLL("psapi", use_last_error=True)
            kernel.GetCurrentProcess.argtypes = []
            kernel.GetCurrentProcess.restype = W.HANDLE
            psapi.GetProcessMemoryInfo.argtypes = [W.HANDLE, C.POINTER(ProcessMemoryCounters), W.DWORD]
            psapi.GetProcessMemoryInfo.restype = W.BOOL
            counters = ProcessMemoryCounters()
            counters.cb = C.sizeof(counters)
            if not psapi.GetProcessMemoryInfo(kernel.GetCurrentProcess(), C.byref(counters), counters.cb):
                raise OSError(C.get_last_error(), "GetProcessMemoryInfo failed")
            return int(counters.WorkingSetSize), "current"
        if system == "Linux":
            fields = Path("/proc/self/statm").read_text(encoding="ascii").split()
            return int(fields[1]) * int(os.sysconf("SC_PAGE_SIZE")), "current"
    except (OSError, ValueError, IndexError, AttributeError):
        pass
    try:
        import resource
        usage = resource.getrusage(resource.RUSAGE_SELF)
        multiplier = 1 if system == "Darwin" else 1024
        return int(usage.ru_maxrss) * multiplier, "peak_fallback"
    except (ImportError, OSError, ValueError, AttributeError):
        return None, "unavailable"


class ResourceSampler:
    """CPU percent uses one logical CPU as 100%; multi-threading may exceed it."""
    def __init__(self, process_clock=None, wall_clock=None):
        self.process_clock = process_clock or time.process_time
        self.wall_clock = wall_clock or time.monotonic
        self.last_process = self.process_clock()
        self.last_wall = self.wall_clock()

    def sample(self):
        process, wall = self.process_clock(), self.wall_clock()
        elapsed = wall - self.last_wall
        cpu = 100 * max(0.0, process - self.last_process) / elapsed if elapsed > 0 else 0.0
        self.last_process, self.last_wall = process, wall
        rss, kind = current_rss()
        return {"cpu_percent": round(cpu, 3), "rss_bytes": rss, "rss_kind": kind}


def latency_summary(samples):
    """Linear-interpolated percentiles of the bounded sample window, in ms."""
    values = sorted(samples)
    if not values:
        return {"samples": 0, "p50": None, "p95": None}
    def percentile(fraction):
        position = fraction * (len(values) - 1)
        lower = int(position)
        upper = min(lower + 1, len(values) - 1)
        return round(values[lower] + (values[upper] - values[lower]) * (position - lower), 3)
    return {"samples": len(values), "p50": percentile(0.5), "p95": percentile(0.95)}
