#!/usr/bin/env python3
"""Apply a local Night Light schedule; never run as root."""
import datetime as dt
import json
import math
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

def solar_event(day, lat, lon, sunrise):
    # NOAA approximate solar event, returned as an aware UTC datetime.
    n = day.timetuple().tm_yday
    lng = lon / 15
    t = n + ((6 if sunrise else 18) - lng) / 24
    m = 0.9856 * t - 3.289
    rad = math.radians
    deg = math.degrees
    l = (m + 1.916 * math.sin(rad(m)) + 0.020 * math.sin(rad(2*m)) + 282.634) % 360
    ra = deg(math.atan(0.91764 * math.tan(rad(l)))) % 360
    ra = (ra + (math.floor(l/90) - math.floor(ra/90))*90)/15
    sd = 0.39782 * math.sin(rad(l))
    denominator = math.cos(math.asin(sd)) * math.cos(rad(lat))
    if abs(denominator) < 1e-12:
        raise ValueError("Solar event unavailable at this latitude")
    ch = (math.cos(rad(90.833)) - sd * math.sin(rad(lat))) / denominator
    if not -1 <= ch <= 1:
        raise ValueError("No sunrise or sunset on this date")
    h = deg(math.acos(ch))
    if sunrise:
        h = 360 - h
    utc_hour = h/15 + ra - 0.06571*t - 6.622 - lng
    # Normalize against expected local solar time to preserve the UTC date.
    expected = (6 if sunrise else 18) - lng
    utc_hour += 24 * round((expected - utc_hour)/24)
    return dt.datetime.combine(day, dt.time(), dt.timezone.utc) + dt.timedelta(hours=utc_hour)

def solar_boundary(now, lat, lon):
    if not math.isfinite(lat) or not math.isfinite(lon) or not -90 <= lat <= 90 or not -180 <= lon <= 180:
        raise ValueError("Invalid solar coordinates")
    events = []
    for offset in (-2, -1, 0, 1):
        day = now.date() + dt.timedelta(days=offset)
        for sunrise in (True, False):
            event = solar_event(day, lat, lon, sunrise)
            if event <= now:
                events.append((event, not sunrise))
    if not events:
        raise ValueError("No previous solar boundary")
    return max(events)

def run():
    config = read(CONFIG, {"mode": "manual"})
    mode = config.get("mode")
    if mode == "manual":
        session = os.environ.get("HYPRLAND_INSTANCE_SIGNATURE", "")
        key = {"mode": "manual", "session": session}
        if read(STATE, {}) == key:
            return
        preference = read(ROOT / "night-light-preferences.json", {})
        # Restore only on a new session, not when switching from an automatic mode.
        previous = read(STATE, {})
        if previous.get("session") != session and preference:
            temp = preference.get("temperature")
            enabled = preference.get("enabled")
            if type(temp) is not int or not 2500 <= temp <= 6400 or type(enabled) is not bool:
                raise ValueError("Invalid manual preference")
            target = temp if enabled else 6500
            result = subprocess.check_output(["hyprctl", "hyprsunset", "temperature", str(target)], text=True, timeout=5).strip()
            actual = subprocess.check_output(["hyprctl", "hyprsunset", "temperature"], text=True, timeout=5).strip()
            if result != "ok" or actual != str(target):
                raise RuntimeError("Manual restoration verification failed")
        write(STATE, key)
        return
    temp = config.get("temperature", 4500)
    if type(temp) is not int or not 2500 <= temp <= 6400:
        raise ValueError("Invalid temperature")
    now = dt.datetime.now().astimezone()
    if mode == "solar":
        event, enabled = solar_boundary(now, float(config["latitude"]), float(config["longitude"]))
        boundary_key = event.isoformat()
    elif mode == "custom":
        start, end = minute(config["start"]), minute(config["end"])
        if start == end:
            raise ValueError("Start and end must differ")
        current = now.hour * 60 + now.minute
        enabled = start <= current < end if start < end else current >= start or current < end
        boundary = start if enabled else end
        day = now.date() - dt.timedelta(days=int(current < boundary))
        boundary_key = str(day)
    else:
        raise ValueError("Unsupported schedule mode")
    key = {"config": config, "boundary": boundary_key, "enabled": enabled,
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
