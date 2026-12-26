#!/usr/bin/env python3
"""Apply a local Night Light schedule; never run as root."""
import datetime as dt
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config"))) / "violet"
CONFIG = ROOT / "night-light.json"
STATE = ROOT / "night-light-schedule-state.json"

def read(path, default):
    try:
        return json.loads(path.read_text())
    except FileNotFoundError:
        return default

def write(path, value):
    ROOT.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=ROOT, delete=False) as file:
        name = file.name
        json.dump(value, file)
    os.replace(name, path)

def minute(value):
    t = dt.time.fromisoformat(value)
    return t.hour * 60 + t.minute

def run():
    config = read(CONFIG, {"mode": "manual"})
    mode = config.get("mode")
    if mode == "manual":
        STATE.unlink(missing_ok=True)
        return
    if mode != "custom":
        raise ValueError("Unsupported schedule mode")
    start, end = minute(config["start"]), minute(config["end"])
    if start == end:
        raise ValueError("Start and end must differ")
    temp = config.get("temperature", 4500)
    if type(temp) is not int or not 2500 <= temp <= 6400:
        raise ValueError("Invalid temperature")
    now = dt.datetime.now().astimezone()
    current = now.hour * 60 + now.minute
    enabled = start <= current < end if start < end else current >= start or current < end
    boundary = start if enabled else end
    day = now.date() - dt.timedelta(days=int(current < boundary))
    key = {"config": config, "boundary": str(day), "enabled": enabled,
           "session": os.environ.get("HYPRLAND_INSTANCE_SIGNATURE", "")}
    if read(STATE, {}) == key:
        return
    target = temp if enabled else 6500
    result = subprocess.check_output(["hyprctl", "hyprsunset", "temperature", str(target)], text=True, timeout=5).strip()
    actual = subprocess.check_output(["hyprctl", "hyprsunset", "temperature"], text=True, timeout=5).strip()
    if result != "ok" or actual != str(target):
        raise RuntimeError("Temperature verification failed")
    write(STATE, key)

if __name__ == "__main__":
    try:
        run()
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, subprocess.SubprocessError) as exc:
        print(f"Night Light schedule: {exc}", file=sys.stderr)
        sys.exit(1)
