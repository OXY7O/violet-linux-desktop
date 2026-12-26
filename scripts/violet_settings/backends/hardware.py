"""Read-only hardware summary from Linux sysfs."""
from pathlib import Path
from .system import read

def entries(path):
    try:
        return sorted(Path(path).iterdir())
    except OSError:
        return []

def summary():
    result = {}
    wifi = []
    ethernet = []
    for dev in entries("/sys/class/net"):
        if dev.name == "lo":
            continue
        state = read(dev / "operstate")
        if (dev / "wireless").exists() or (dev / "phy80211").exists():
            wifi.append((dev.name, state))
        elif (dev / "device").exists() and read(dev / "type") == "1":
            speed = read(dev / "speed")
            ethernet.append((dev.name, state, speed))
    result["wifi"] = ("Link Up" if any(s == "up" for _, s in wifi) else "Link Down" if wifi else "Not Detected", ", ".join(n for n, _ in wifi) or "No Wi-Fi Interface")
    result["ethernet"] = ("Link Up" if any(s == "up" for _, s, _ in ethernet) else "Link Down" if ethernet else "Not Detected", ", ".join(n + (" · " + speed + " Mbps" if s == "up" and speed.isdigit() else "") for n, s, speed in ethernet) or "No Ethernet Interface")
    adapters = [p for p in entries("/sys/class/bluetooth") if p.name.startswith("hci") and p.name[3:].isdigit()]
    result["bluetooth"] = ("Detected" if adapters else "Not Detected", f"{len(adapters)} Controller" + ("s" if len(adapters) != 1 else ""))
    batteries = [p for p in entries("/sys/class/power_supply") if read(p / "type") == "Battery"]
    result["battery"] = (" · ".join((read(p / "capacity") + "%" if read(p / "capacity") else "Unknown") + " · " + (read(p / "status") or "Unknown") for p in batteries) or "Not Detected", " · ".join(p.name for p in batteries) or "No Battery")
    cards = [p for p in entries("/sys/class/drm") if p.name.startswith("card") and p.name[4:].isdigit()]
    drivers = []
    for card in cards:
        driver = card / "device/driver"
        if driver.is_symlink():
            drivers.append(driver.resolve().name)
    result["graphics"] = (" · ".join(sorted(set(drivers))) or "Unavailable", f"{len(cards)} DRM Device" + ("s" if len(cards) != 1 else ""))
    usb = [p for p in entries("/sys/bus/usb/devices") if (p / "idVendor").is_file() and not p.name.startswith("usb")]
    result["usb"] = (f"{len(usb)} Device" + ("s" if len(usb) != 1 else ""), "Excludes Root Hubs")
    return result
