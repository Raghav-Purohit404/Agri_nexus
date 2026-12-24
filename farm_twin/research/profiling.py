"""Portable process metrics, with explicit unavailable values."""
import platform
import os
import sys
import time


class Profile:
    def __init__(self) -> None:
        self.wall = time.perf_counter()
        self.cpu = time.process_time()

    def finish(self) -> dict[str, object]:
        rss = peak = None
        if sys.platform != "win32":
            import resource
            peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            peak *= 1 if sys.platform == "darwin" else 1024
        else:
            import ctypes
            from ctypes import wintypes
            class Counters(ctypes.Structure):
                _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD)] + [
                    (name, ctypes.c_size_t) for name in ("PeakWorkingSetSize", "WorkingSetSize",
                    "QuotaPeakPagedPoolUsage", "QuotaPagedPoolUsage", "QuotaPeakNonPagedPoolUsage",
                    "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage")]
            counters = Counters()
            counters.cb = ctypes.sizeof(counters)
            kernel = ctypes.windll.kernel32
            kernel.GetCurrentProcess.restype = wintypes.HANDLE
            get_memory = ctypes.windll.psapi.GetProcessMemoryInfo
            get_memory.argtypes = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]
            get_memory.restype = wintypes.BOOL
            if get_memory(kernel.GetCurrentProcess(), ctypes.byref(counters), counters.cb):
                rss, peak = counters.WorkingSetSize, counters.PeakWorkingSetSize
        return dict(wall_seconds=time.perf_counter()-self.wall, cpu_seconds=time.process_time()-self.cpu,
                    rss_bytes=rss, peak_process_bytes=peak,
                    processor=platform.processor(), logical_cpus=os.cpu_count(),
                    gpu_memory_bytes=None, gpu_seconds=None)
