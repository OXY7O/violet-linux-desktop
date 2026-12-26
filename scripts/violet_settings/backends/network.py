"""Read-only NetworkManager inventory."""
import os
from pathlib import Path
import subprocess

def rows(fields, *args):
    result = subprocess.run(["nmcli", "-t", "-e", "yes", "-f", fields, *args],
        capture_output=True, text=True, timeout=20, check=True,
        env={**os.environ, "LC_ALL": "C"})
    output = []
    for line in result.stdout.splitlines():
        parts, value, escaped = [], "", False
        for char in line:
            if escaped:
                value += char
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == ":":
                parts.append(value)
                value = ""
            else:
                value += char
        parts.append(value)
        if len(parts) == len(fields.split(",")):
            output.append(parts)
    return output

def snapshot():
    return {
        "devices": rows("DEVICE,TYPE,STATE,CONNECTION", "device", "status"),
        "profiles": rows("NAME,TYPE,DEVICE,AUTOCONNECT", "connection", "show"),
    }

def wifi_snapshot(rescan=False):
    radio = rows("WIFI", "radio")
    enabled = radio[0][0] if radio else "unknown"
    return {"radio": enabled, "aps": rows("IN-USE,SSID,FREQ,SIGNAL,SECURITY", "device", "wifi", "list", "--rescan", "yes" if rescan else "no") if enabled == "enabled" else []}

def airplane_active():
    return (Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "violet/airplane-mode.json").exists()

def set_wifi(enabled):
    if airplane_active():
        raise RuntimeError("Airplane Mode is active")
    subprocess.run(["nmcli", "radio", "wifi", "on" if enabled else "off"],
                   capture_output=True, timeout=10, check=True)


def connection_details():
    devices = snapshot()["devices"]
    active = [d[0] for d in devices if d[1] == "wifi" and d[2] == "connected"]
    if len(active) != 1:
        raise RuntimeError("No unique active Wi-Fi interface")
    device = active[0]
    result = subprocess.run(["nmcli", "-t", "-e", "no", "-f", "GENERAL,IP4,IP6", "device", "show", device],
        capture_output=True, text=True, timeout=10, check=True,
        env={**os.environ, "LC_ALL": "C"})
    values = {}
    for line in result.stdout.splitlines():
        key, sep, value = line.partition(":")
        if sep:
            values[key] = value.strip()
    groups = [("Interface", [("Device", device), ("MAC Address", values.get("GENERAL.HWADDR")), ("MTU", values.get("GENERAL.MTU")), ("Profile", values.get("GENERAL.CONNECTION"))])]
    for family in ("IP4", "IP6"):
        entries = []
        for field, label in (("ADDRESS", "Address"), ("GATEWAY", "Gateway"), ("DNS", "DNS")):
            found = [v for k, v in values.items() if (k == family + "." + field or k.startswith(family + "." + field + "[")) and v not in ("", "--")]
            entries.append((label, "\n".join(found) or "Unavailable"))
        groups.append(("IPv4" if family == "IP4" else "IPv6", entries))
    return groups
