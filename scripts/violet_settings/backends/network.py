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
    if enabled != "enabled":
        return {"radio": enabled, "aps": []}
    if rescan:
        import time
        from gi.repository import Gio, GLib
        devices = [d for d in snapshot()["devices"] if d[1] == "wifi"]
        if len(devices) != 1:
            raise RuntimeError("A unique Wi-Fi interface is required")
        iface = devices[0][0]
        bus = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
        service = "org.freedesktop.NetworkManager"
        path = bus.call_sync(service, "/org/freedesktop/NetworkManager",
            service, "GetDeviceByIpIface", GLib.Variant("(s)", (iface,)),
            GLib.VariantType.new("(o)"), Gio.DBusCallFlags.NONE, 2000, None).unpack()[0]

        def last_scan():
            return bus.call_sync(service, path,
                "org.freedesktop.DBus.Properties", "Get",
                GLib.Variant("(ss)", (service + ".Device.Wireless", "LastScan")),
                GLib.VariantType.new("(v)"), Gio.DBusCallFlags.NONE, 2000, None).unpack()[0]

        previous = last_scan()
        subprocess.run(["nmcli", "device", "wifi", "rescan", "ifname", iface],
                       capture_output=True, text=True, timeout=15, check=True)
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            if last_scan() > previous:
                break
            time.sleep(0.5)
        else:
            raise RuntimeError("Wi-Fi scan completion timed out")
    return {"radio": enabled, "aps": rows("IN-USE,SSID,FREQ,SIGNAL,SECURITY",
            "device", "wifi", "list", "--rescan", "no")}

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


def wifi_connection_action(ssid, disconnect=False):
    if airplane_active():
        raise RuntimeError("Airplane Mode is active")
    devices = [d for d in snapshot()["devices"] if d[1] == "wifi"]
    if len(devices) != 1:
        raise RuntimeError("A unique Wi-Fi interface is required")
    device = devices[0][0]
    if disconnect:
        if devices[0][2] != "connected":
            raise RuntimeError("Wi-Fi is not connected")
        active = [ap for ap in wifi_snapshot()["aps"] if ap[0] == "*"]
        if len(active) != 1 or active[0][1] != ssid:
            raise RuntimeError("Active network changed")
        args = ["device", "disconnect", device]
    else:
        if not ssid:
            raise RuntimeError("Hidden networks require manual configuration")
        matches = []
        for uuid, kind in rows("UUID,TYPE", "connection", "show"):
            if kind != "802-11-wireless":
                continue
            value = subprocess.run(["nmcli", "-g", "802-11-wireless.ssid", "connection", "show", "uuid", uuid],
                capture_output=True, text=True, timeout=5, check=True).stdout.rstrip("\n")
            if value == ssid:
                matches.append(uuid)
        if len(matches) != 1:
            raise RuntimeError("A unique saved Wi-Fi profile is required")
        args = ["connection", "up", "uuid", matches[0], "ifname", device]
    subprocess.run(["nmcli", "--wait", "30", *args], capture_output=True, timeout=35, check=True)
    active = [ap for ap in wifi_snapshot()["aps"] if ap[0] == "*"]
    if disconnect and active or not disconnect and not any(ap[1] == ssid for ap in active):
        raise RuntimeError("Connection state could not be verified")


def build_personal_wifi_profile(ssid_bytes, name, key_mgmt, password, hidden=False):
    """Build an unactivated profile; never pass secrets to subprocesses."""
    import gi
    gi.require_version("NM", "1.0")
    from gi.repository import NM, GLib
    if airplane_active():
        raise RuntimeError("Airplane Mode is active")
    if key_mgmt not in ("wpa-psk", "sae", None):
        raise ValueError("Unsupported Wi-Fi security")
    if not ssid_bytes or not name:
        raise ValueError("Hidden networks require manual configuration")
    if key_mgmt is not None:
        valid = 8 <= len(password.encode("utf-8")) <= 63
        valid = valid or (key_mgmt == "wpa-psk" and len(password) == 64
                          and all(c in "0123456789abcdefABCDEF" for c in password))
        if not valid:
            raise ValueError("Enter a valid Wi-Fi password")
    elif password:
        raise ValueError("Open networks do not require a password")
    connection = NM.SimpleConnection.new()
    general = NM.SettingConnection.new()
    general.set_property("id", name)
    general.set_property("uuid", GLib.uuid_string_random())
    general.set_property("type", "802-11-wireless")
    general.set_property("autoconnect", False)
    connection.add_setting(general)
    wireless = NM.SettingWireless.new()
    wireless.set_property("ssid", ssid_bytes)
    wireless.set_property("mode", "infrastructure")
    wireless.set_property("hidden", hidden)
    connection.add_setting(wireless)
    if key_mgmt is not None:
        security = NM.SettingWirelessSecurity.new()
        security.set_property("key-mgmt", key_mgmt)
        security.set_property("psk", password)
        connection.add_setting(security)
    connection.verify()
    return connection


def activate_new_wifi(client, device, ap, name, key_mgmt, password, autoconnect, callback, hidden=False):
    """Activate a new profile asynchronously on the GLib main context.

    Caller must serialize Wi-Fi operations and keep the client alive.
    callback receives (success, message); existing profiles are never deleted.
    """
    from gi.repository import NM, GLib
    if airplane_active():
        callback(False, "Airplane Mode is active")
        return
    if hidden:
        encoded = name.encode('utf-8')
        if not 1 <= len(encoded) <= 32 or '\x00' in name:
            callback(False, 'SSID must contain 1–32 UTF-8 bytes and no NUL characters.')
            return
        ssid = GLib.Bytes.new(encoded)
    else:
        ssid = ap.get_ssid()
    if ssid is None or not ssid.get_data():
        callback(False, "Hidden networks require manual configuration")
        return
    for profile in client.get_connections():
        wireless = profile.get_setting_wireless()
        if wireless is not None and wireless.get_ssid() is not None:
            if wireless.get_ssid().get_data() == ssid.get_data():
                callback(False, "A saved profile already exists. Use the saved connection.")
                return
    try:
        connection = build_personal_wifi_profile(ssid, name, key_mgmt, password, hidden=hidden)
    except (ValueError, RuntimeError, GLib.Error, TypeError):
        callback(False, "Invalid or unsupported Wi-Fi configuration")
        return
    finally:
        del password
    uuid = connection.get_setting_connection().get_uuid()
    finished = False

    def finish(ok, message):
        nonlocal finished
        if not finished:
            finished = True
            callback(ok, message)
        return False

    def cleanup(message):
        profile = client.get_connection_by_uuid(uuid)
        if profile is None:
            return finish(False, message)

        def deleted(obj, result, *_):
            try:
                obj.delete_finish(result)
            except GLib.Error:
                finish(False, message + " Profile cleanup failed.")
                return
            finish(False, message)

        profile.delete_async(None, deleted, None)
        return False

    def activated(obj, result, *_):
        try:
            active = obj.add_and_activate_connection_finish(result)
        except GLib.Error:
            cleanup("Connection failed. Check password or network availability.")
            return
        deadline = GLib.get_monotonic_time() + 45 * GLib.USEC_PER_SEC

        def check():
            state = active.get_state()
            if state == NM.ActiveConnectionState.ACTIVATED:
                profile = active.get_connection()
                if not autoconnect:
                    return finish(True, "Connected")
                if profile is None:
                    return finish(True, "Connected. Auto-connect could not be saved.")
                profile.get_setting_connection().set_property("autoconnect", True)

                def saved(remote, result, *_):
                    try:
                        remote.commit_changes_finish(result)
                    except GLib.Error:
                        finish(True, "Connected. Auto-connect could not be saved.")
                        return
                    finish(True, "Connected")

                profile.commit_changes_async(True, None, saved, None)
                return False
            if state == NM.ActiveConnectionState.DEACTIVATED:
                return cleanup("Connection failed. Check password or network availability.")
            if GLib.get_monotonic_time() >= deadline:
                def stopped(remote, result, *_):
                    try:
                        remote.deactivate_connection_finish(result)
                    except GLib.Error:
                        finish(False, "Timeout. Could not stop connection; check network status.")
                        return
                    cleanup("Connection timed out. Try again.")

                obj.deactivate_connection_async(active, None, stopped, None)
                return False
            return True

        GLib.timeout_add_seconds(1, check)

    try:
        client.add_and_activate_connection_async(connection, device, None if hidden else ap.get_path(), None, activated, None)
    except (GLib.Error, TypeError):
        cleanup("Could not start connection.")


def saved_wifi_profiles():
    """Return Wi-Fi profile metadata without reading credentials."""
    return [record for record in rows("UUID,NAME,TYPE,DEVICE,AUTOCONNECT,AUTOCONNECT-PRIORITY",
                                      "connection", "show")
            if record[2] == "802-11-wireless"]


def manage_saved_wifi(uuid, action, auto=None, priority=None):
    """Operate on an exact saved Wi-Fi UUID and verify persistent state."""
    matches = [p for p in saved_wifi_profiles() if p[0] == uuid]
    if len(matches) != 1:
        raise RuntimeError("Saved Wi-Fi profile is unavailable")
    profile = matches[0]
    if action == "save":
        if type(auto) is not bool or type(priority) is not int or not -999 <= priority <= 999:
            raise ValueError("Invalid profile settings")
        args = ["connection", "modify", "uuid", uuid,
                "connection.autoconnect", "yes" if auto else "no",
                "connection.autoconnect-priority", str(priority)]
    elif action == "forget":
        if profile[3] not in ("", "--"):
            raise RuntimeError("Disconnect this network before forgetting it")
        args = ["connection", "delete", "uuid", uuid]
    elif action == "connect":
        if airplane_active():
            raise RuntimeError("Airplane Mode is active")
        devices = [d for d in snapshot()["devices"] if d[1] == "wifi"]
        if len(devices) != 1:
            raise RuntimeError("A unique Wi-Fi interface is required")
        args = ["connection", "up", "uuid", uuid, "ifname", devices[0][0]]
    else:
        raise ValueError("Unsupported profile action")
    subprocess.run(["nmcli", "--wait", "30", *args],
                   capture_output=True, text=True, timeout=35, check=True)
    after = [p for p in saved_wifi_profiles() if p[0] == uuid]
    if action == "forget":
        verified = not after
    elif action == "save":
        verified = len(after) == 1 and after[0][4] == ("yes" if auto else "no") and after[0][5] == str(priority)
    else:
        verified = len(after) == 1 and after[0][3] == devices[0][0]
    if not verified:
        raise RuntimeError("Profile state could not be verified")


def activate_hidden_wifi(client, device, ssid, key_mgmt, password, autoconnect, callback):
    """Activate a hidden infrastructure network without a discovered AP."""
    activate_new_wifi(client, device, None, ssid, key_mgmt, password,
                      autoconnect, callback, hidden=True)


def ethernet_snapshot():
    """Read native NetworkManager Ethernet state without changing profiles."""
    devices = rows("DEVICE,TYPE,STATE,CONNECTION", "device", "status")
    records = []
    for iface, kind, state, connection in devices:
        if kind != "ethernet":
            continue
        result = subprocess.run(
            ["nmcli", "-t", "-e", "no", "-f", "GENERAL,WIRED-PROPERTIES,IP4,IP6",
             "device", "show", iface],
            capture_output=True, text=True, timeout=10, check=True,
            env={**os.environ, "LC_ALL": "C"})
        values = {}
        for line in result.stdout.splitlines():
            key, sep, value = line.partition(":")
            if sep:
                values[key] = value.strip()
        def read_link(field):
            try:
                return (Path("/sys/class/net") / iface / field).read_text().strip()
            except OSError:
                return None
        carrier = values.get("WIRED-PROPERTIES.CARRIER")
        speed = read_link("speed") if carrier == "on" else None
        duplex = read_link("duplex") if carrier == "on" else None
        def addresses(family, field):
            prefix = family + "." + field
            return [v for k, v in values.items()
                    if (k == prefix or k.startswith(prefix + "["))
                    and v not in ("", "--")]
        records.append({
            "interface": iface, "state": state, "connection": connection,
            "uuid": values.get("GENERAL.CON-UUID"),
            "carrier": True if carrier == "on" else False if carrier == "off" else None,
            "speed_mbps": int(speed) if speed and speed.isdigit() and int(speed) > 0 else None,
            "duplex": duplex if duplex in ("full", "half") else None,
            "mac": values.get("GENERAL.HWADDR"),
            "mtu": values.get("GENERAL.MTU"),
            "ipv4": {field.lower(): addresses("IP4", field) for field in ("ADDRESS", "GATEWAY", "DNS")},
            "ipv6": {field.lower(): addresses("IP6", field) for field in ("ADDRESS", "GATEWAY", "DNS")},
        })
    return records


def saved_ethernet_profiles():
    """Return exact Ethernet profile identities, without secrets."""
    return [record for record in rows(
        "UUID,NAME,TYPE,DEVICE,AUTOCONNECT,AUTOCONNECT-PRIORITY",
        "connection", "show") if record[2] == "802-3-ethernet"]


def ethernet_connection_action(iface, disconnect=False, expected_uuid=None):
    """Change only the selected Ethernet device; never create a profile implicitly."""
    record = next((r for r in ethernet_snapshot() if r["interface"] == iface), None)
    if record is None:
        raise RuntimeError("Ethernet interface is unavailable")
    if disconnect:
        if record["state"] != "connected" or not expected_uuid or record["uuid"] != expected_uuid:
            raise RuntimeError("Active Ethernet connection changed")
        args = ["device", "disconnect", iface]
    else:
        if record["carrier"] is not True or record["state"] != "disconnected":
            raise RuntimeError("Ethernet is not ready to connect")
        available = subprocess.run(["nmcli", "-g", "CONNECTIONS.AVAILABLE-CONNECTIONS", "device", "show", iface], capture_output=True, text=True, timeout=10, check=True).stdout.splitlines()
        # NetworkManager exposes available profiles as UUID | name.
        candidates = set()
        import re
        for entry in available:
            candidates.update(re.findall(r"[0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}", entry))
        matches = [p[0] for p in saved_ethernet_profiles() if p[0] in candidates]
        if len(matches) != 1:
            raise RuntimeError("A unique compatible Ethernet profile is required")
        expected_uuid = matches[0]
        args = ["connection", "up", "uuid", expected_uuid, "ifname", iface]
    subprocess.run(["nmcli", "--wait", "30", *args], capture_output=True,
                   text=True, timeout=35, check=True)
    after = next((r for r in ethernet_snapshot() if r["interface"] == iface), None)
    if after is None or (after["state"] != "disconnected" if disconnect else
                         after["state"] != "connected" or after["uuid"] != expected_uuid):
        raise RuntimeError("Ethernet connection state could not be verified")
