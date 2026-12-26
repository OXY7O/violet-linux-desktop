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
