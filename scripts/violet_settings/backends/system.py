"""Read-only Linux system inventory."""
import os
import platform
import shutil
import subprocess
import time
from pathlib import Path

def read(path):
    try:
        return Path(path).read_text().strip()
    except OSError:
        return ""

def cpu_sample():
    fields = read("/proc/stat").splitlines()[0].split()[1:9]
    values = [int(v) for v in fields]
    return sum(values), values[3] + values[4]

def desktop_session():
    if os.environ.get("XDG_CURRENT_DESKTOP"):
        return os.environ["XDG_CURRENT_DESKTOP"]
    try:
        result = subprocess.check_output(["systemctl", "--user", "show-environment"], text=True, timeout=2)
        return next((line.partition("=")[2] for line in result.splitlines() if line.startswith("XDG_CURRENT_DESKTOP=")), "Unavailable")
    except (OSError, subprocess.SubprocessError):
        return "Unavailable"

def snapshot():
    first = cpu_sample()
    time.sleep(0.25)
    second = cpu_sample()
    delta = second[0] - first[0]
    cpu_usage = max(0, min(1, 1 - (second[1] - first[1]) / delta)) if delta > 0 else None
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
        "uptime": (f"{seconds//86400}d " if seconds >= 86400 else "") + f"{seconds//3600%24}h {seconds//60%60}m",
        "session": desktop_session(),
        "cpu_usage": cpu_usage,
        "memory_usage": (total-available)/total if total and "MemAvailable" in mem else None,
        "storage_usage": disk.used/disk.total if disk.total else None,
    }

SERVICES = (
    ("NetworkManager", "NetworkManager.service", False),
    ("BlueZ", "bluetooth.service", False),
    ("PipeWire", "pipewire.service", True),
    ("UPower", "upower.service", False),
    ("Power Profiles", "power-profiles-daemon.service", False),
    ("Mako", "mako.service", True),
    ("Hypridle", "hypridle.service", True),
    ("Hyprsunset", "hyprsunset.service", True),
    ("Waybar", "waybar.service", True),
)

def service_health():
    states = {}
    for user in (False, True):
        units = [unit for _, unit, scope in SERVICES if scope == user]
        try:
            result = subprocess.run(["systemctl"] + (["--user"] if user else []) +
                ["show", "--property=Id,LoadState,ActiveState", "--"] + units,
                capture_output=True, text=True, timeout=3)
            for block in result.stdout.strip().split("\n\n"):
                fields = dict(line.split("=", 1) for line in block.splitlines() if "=" in line)
                unit = fields.get("Id")
                if unit not in units:
                    continue
                load = fields.get("LoadState")
                active = fields.get("ActiveState")
                states[unit] = ("Not Installed" if load == "not-found" else
                    {"active": "Active", "inactive": "Inactive", "failed": "Failed",
                     "activating": "Activating", "deactivating": "Deactivating",
                     "reloading": "Reloading"}.get(active, "Unavailable") if load == "loaded" else "Unavailable")
        except (OSError, subprocess.SubprocessError):
            pass
    return {name: states.get(unit, "Unavailable") for name, unit, _ in SERVICES}
