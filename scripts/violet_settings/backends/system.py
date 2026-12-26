"""Read-only Linux system inventory."""
import os
import platform
import shutil
from pathlib import Path

def read(path):
    try:
        return Path(path).read_text().strip()
    except OSError:
        return ""

def snapshot():
    mem = {}
    for line in read("/proc/meminfo").splitlines():
        key, _, value = line.partition(":")
        if value.strip():
            mem[key] = value.split()[0]
    total = int(mem.get("MemTotal", 0))
    available = int(mem.get("MemAvailable", 0))
    disk = shutil.disk_usage("/")
    cpu = next((line.partition(":")[2].strip() for line in read("/proc/cpuinfo").splitlines() if line.startswith("model name")), platform.machine())
    uptime = read("/proc/uptime").split()
    seconds = int(float(uptime[0])) if uptime else 0
    os_name = platform.freedesktop_os_release().get("PRETTY_NAME", "Linux")
    return {
        "device": " ".join(filter(None, (read("/sys/class/dmi/id/sys_vendor"), read("/sys/class/dmi/id/product_version") or read("/sys/class/dmi/id/product_name")))) or platform.machine(),
        "os": os_name,
        "kernel": platform.release(),
        "cpu": cpu,
        "threads": str(os.cpu_count() or "Unknown"),
        "memory": f"{(total-available)/1048576:.1f} / {total/1048576:.1f} GiB" if total and "MemAvailable" in mem else "Unavailable",
        "storage": f"{disk.used/1073741824:.1f} / {disk.total/1073741824:.1f} GiB",
        "uptime": f"{seconds//86400}d {seconds//3600%24}h {seconds//60%60}m",
        "session": os.environ.get("XDG_CURRENT_DESKTOP") or "Unavailable",
    }
