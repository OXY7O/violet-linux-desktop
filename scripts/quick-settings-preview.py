#!/usr/bin/env python3
import gi
import subprocess
import threading
from pathlib import Path
gi.require_version("Gtk", "4.0")
gi.require_version("Gtk4LayerShell", "1.0")
gi.require_version("NM", "1.0")
from gi.repository import Gtk, Gdk, Gtk4LayerShell as Layer, NM, GLib, Gio

def command(*args):
    try:
        return subprocess.check_output(args, text=True, timeout=2, stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.SubprocessError):
        return ""

class Panel(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="org.oxy7.QuickSettingsPreview")
    def do_activate(self):
        if getattr(self, "panel", None):
            self.panel.set_visible(not self.panel.get_visible())
            return
        self.build_panel()
    def do_startup(self):
        Gtk.Application.do_startup(self)
        self.hold()
    def build_panel(self):
        if not Layer.is_supported():
            print('LAYER_SHELL_UNAVAILABLE', flush=True)
            self.quit()
            return
        win = Gtk.ApplicationWindow(application=self)
        self.panel = win
        win.connect("notify::visible", self.visibility_changed)
        Layer.init_for_window(win)
        Layer.set_namespace(win, 'oxy7-quick-settings-preview')
        Layer.set_layer(win, Layer.Layer.OVERLAY)
        Layer.set_anchor(win, Layer.Edge.TOP, True)
        Layer.set_anchor(win, Layer.Edge.RIGHT, True)
        Layer.set_margin(win, Layer.Edge.TOP, 8)
        Layer.set_margin(win, Layer.Edge.RIGHT, 8)
        Layer.set_keyboard_mode(win, Layer.KeyboardMode.ON_DEMAND)
        win.set_default_size(310, -1)
        win.add_css_class("violet")
        css = Gtk.CssProvider()
        css.load_from_path(str(Path(__file__).resolve().parent.parent / "configs/shell/quick-settings.css"))
        Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        box.add_css_class("panel")
        stack = Gtk.Stack()
        stack.set_vhomogeneous(False)
        stack.set_transition_type(Gtk.StackTransitionType.NONE)
        stack.add_named(box, "overview")
        win.set_child(stack)
        detail = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        detail.add_css_class("panel")
        stack.add_named(detail, "details")
        detail_header = Gtk.Box(spacing=8)
        def navigation_chevron(left=False):
            path = "M9 3 L5 7 L9 11" if left else "M5 3 L9 7 L5 11"
            svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 14 14"><path d="{path}" fill="none" stroke="#ffffff" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>'
            try:
                image = Gtk.Image.new_from_paintable(Gdk.Texture.new_from_bytes(GLib.Bytes.new(svg.encode("utf-8"))))
            except (GLib.Error, AttributeError):
                image = Gtk.Image.new_from_icon_name("pan-start-symbolic" if left else "pan-end-symbolic")
            image.set_pixel_size(14)
            image.set_halign(Gtk.Align.CENTER)
            image.set_valign(Gtk.Align.CENTER)
            return image
        back = Gtk.Button()
        back.set_child(navigation_chevron(True))
        back.update_property([Gtk.AccessibleProperty.LABEL], ["Back"])
        back.add_css_class("panel-close")
        back.set_tooltip_text("Back")
        back.connect("clicked", lambda *_: leave_details())
        detail_header.append(back)
        detail_title = Gtk.Label(xalign=0, hexpand=True)
        detail_title.add_css_class("heading")
        detail_header.append(detail_title)
        detail_close = Gtk.Button.new_from_icon_name("window-close-symbolic")
        detail_close.add_css_class("panel-close")
        detail_close.connect("clicked", lambda *_: win.hide())
        wifi_refresh_button = Gtk.Button.new_from_icon_name("view-refresh-symbolic")
        wifi_refresh_button.add_css_class("panel-close")
        wifi_refresh_button.set_tooltip_text("Refresh networks")
        wifi_refresh_button.set_visible(False)
        wifi_refresh_button.connect("clicked", lambda *_: wifi_details(True))
        detail_header.append(wifi_refresh_button)
        bt_refresh = Gtk.Button.new_from_icon_name("view-refresh-symbolic")
        bt_refresh.add_css_class("panel-close")
        bt_refresh.set_tooltip_text("Scan for Bluetooth devices")
        bt_refresh.set_visible(False)
        bt_refresh.connect("clicked", lambda *_: open_details(None, "Bluetooth", True))
        detail_header.append(bt_refresh)
        detail_header.append(detail_close)
        detail.append(detail_header)
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.set_overlay_scrolling(False)
        scroll.add_css_class("detail-scroll")
        scroll.set_min_content_height(220)
        scroll.set_max_content_height(280)
        scroll.set_propagate_natural_height(True)
        detail.append(scroll)
        detail_body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        scroll.set_child(detail_body)
        detail_generation = 0
        bt_cancel = threading.Event()
        bt_scan_lock = threading.Lock()
        bt_pair_cancel = None
        def leave_details():
            nonlocal detail_generation
            detail_generation += 1
            bt_cancel.set()
            if bt_pair_cancel is not None:
                bt_pair_cancel.cancel()
            bt_refresh.set_visible(False)
            clear_details()
            stack.set_visible_child_name("overview")
        def clear_details():
            scroll.set_min_content_height(220)
            detail_body.set_spacing(8)
            while detail_body.get_first_child():
                child = detail_body.get_first_child()
                if isinstance(child, Gtk.PasswordEntry):
                    child.set_text("")
                detail_body.remove(child)
        def section(text):
            label = Gtk.Label(label=text, xalign=0, wrap=True, max_width_chars=32)
            label.add_css_class("muted")
            detail_body.append(label)
        def card(title, subtitle, icon, active=False, device_path=None, method=None, callback=None, icon_color=None):
            row = Gtk.Box(spacing=10)
            row.add_css_class("tile")
            if active:
                row.add_css_class("active")
            image = Gtk.Image.new_from_icon_name(icon)
            image.set_pixel_size(18)
            tint_icon(image, "#ffffff")
            row.append(image)
            content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
            content.set_hexpand(True)
            label = Gtk.Label(label=title, xalign=0, wrap=True)
            content.append(label)
            label = Gtk.Label(label=subtitle, xalign=0, wrap=True)
            label.add_css_class("muted")
            if icon_color in ("#f87171", "#fbbf24") and title not in ("Performance", "Night Light"):
                provider = Gtk.CssProvider()
                provider.load_from_data(f"label {{ color: {icon_color}; }}".encode())
                label.get_style_context().add_provider(provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 1)
            content.append(label)
            row.append(content)
            if method and (device_path or callback):
                button = Gtk.Button(label=method)
                button.add_css_class("network-action")
                button.set_valign(Gtk.Align.CENTER)
                button.connect("clicked", callback if callback else lambda *_: bt_device_operation(device_path, method))
                row.append(button)
            detail_body.append(row)
        wifi_operation = False
        def wifi_details(rescan=False, message=""):
            nonlocal detail_generation, wifi_operation
            detail_generation += 1
            generation = detail_generation
            detail_title.set_text("Wi-Fi")
            wifi_refresh_button.set_visible(True)
            wifi_refresh_button.set_sensitive(False)
            stack.set_visible_child_name("details")
            clear_details()
            if message:
                section(message)
            if wifi_operation:
                section("Wi-Fi operation in progress…")
                return
            devices = [d for d in nm.get_devices() if d.get_device_type() == NM.DeviceType.WIFI]
            if not devices or not nm.wireless_get_enabled():
                section("Wi-Fi is disabled or unavailable")
                return
            device = devices[0]
            def current():
                return generation == detail_generation and stack.get_visible_child_name() == "details" and detail_title.get_text() == "Wi-Fi"
            def action(label, callback):
                button = Gtk.Button(label=label)
                button.add_css_class("tile")
                button.connect("clicked", callback)
                detail_body.append(button)
            def run_operation(args, return_saved=False):
                nonlocal wifi_operation
                if wifi_operation or "Wi-Fi" in busy:
                    return
                wifi_refresh_button.set_sensitive(False)
                wifi_operation = True
                busy.add("Wi-Fi")
                wifi()
                clear_details()
                section("Updating connection…")
                def finish(ok):
                    nonlocal wifi_operation
                    wifi_operation = False
                    busy.discard("Wi-Fi")
                    wifi()
                    if return_saved and stack.get_visible_child_name() == "details" and detail_title.get_text() == "Saved networks":
                        saved_networks("Profile updated" if ok else "Profile update failed")
                    elif stack.get_visible_child_name() == "details" and detail_title.get_text() == "Wi-Fi":
                        wifi_details(message="Connection updated" if ok else "Connection failed. Check network availability and saved credentials.")
                    return False
                def worker():
                    try:
                        subprocess.run(args, check=True, timeout=35, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                        ok = True
                    except (OSError, subprocess.SubprocessError):
                        ok = False
                    GLib.idle_add(finish, ok)
                threading.Thread(target=worker, daemon=True).start()
            def confirm(title, args, label=None, notice="Switching Wi-Fi may interrupt access."):
                nonlocal detail_generation
                detail_generation += 1
                wifi_refresh_button.set_sensitive(False)
                wifi_refresh_button.set_visible(False)
                clear_details()
                scroll.set_min_content_height(0)
                detail_body.set_spacing(6)
                scroll.get_vadjustment().set_value(0)
                heading = Gtk.Label(label=title, xalign=0, wrap=True, max_width_chars=28)
                heading.add_css_class("auth-title")
                detail_body.append(heading)
                warning = Gtk.Label(label=notice, xalign=0, wrap=True, max_width_chars=32)
                warning.add_css_class("muted")
                warning.set_tooltip_text("Changing Wi-Fi may interrupt SSH or remote desktop.")
                detail_body.append(warning)
                actions = Gtk.Box(spacing=8, halign=Gtk.Align.END)
                cancel = Gtk.Button(label="Cancel")
                cancel.add_css_class("auth-action")
                cancel.connect("clicked", lambda *_: saved_networks() if label == "Forget" else wifi_details())
                actions.append(cancel)
                confirm_button = Gtk.Button(label=label or ("Disconnect" if title.startswith("Disconnect") else "Connect"))
                confirm_button.add_css_class("auth-action")
                confirm_button.add_css_class("auth-primary")
                confirm_button.connect("clicked", lambda *_: run_operation(args, label == "Forget"))
                actions.append(confirm_button)
                detail_body.append(actions)
            def authenticate(ap, name, key_mgmt, error_message=""):
                nonlocal detail_generation
                detail_generation += 1
                generation = detail_generation
                wifi_refresh_button.set_sensitive(False)
                clear_details()
                wifi_refresh_button.set_visible(False)
                scroll.set_min_content_height(0)
                detail_body.set_spacing(6)
                scroll.get_vadjustment().set_value(0)
                network_title = Gtk.Label(label=name, xalign=0, wrap=True, max_width_chars=28)
                network_title.add_css_class("auth-title")
                detail_body.append(network_title)
                section("Secured network · Password required")
                section("Password")
                entry = Gtk.PasswordEntry(show_peek_icon=True)
                entry.set_hexpand(True)
                entry.add_css_class("auth-password")
                detail_body.append(entry)
                auto = Gtk.CheckButton(label="Connect automatically", active=True)
                auto.add_css_class("auth-auto")
                detail_body.append(auto)
                warning = Gtk.Label(label="Switching Wi-Fi may interrupt access.", xalign=0)
                warning.add_css_class("muted")
                warning.set_tooltip_text("Changing Wi-Fi may interrupt SSH or remote desktop.")
                detail_body.append(warning)
                status = Gtk.Label(xalign=0, wrap=True, max_width_chars=30)
                status.add_css_class("muted")
                status.set_text(error_message)
                status.set_visible(bool(error_message))
                detail_body.append(status)
                def clear_secret(*_):
                    entry.set_text("")
                def submit(*_):
                    nonlocal wifi_operation
                    if wifi_operation or "Wi-Fi" in busy or generation != detail_generation:
                        return
                    password = entry.get_text()
                    if not (8 <= len(password.encode("utf-8")) <= 63 or
                            (key_mgmt == "wpa-psk" and len(password) == 64 and all(c in "0123456789abcdefABCDEF" for c in password))):
                        status.set_text("Enter a valid Wi-Fi password (8–63 bytes).")
                        status.set_visible(True)
                        return
                    connection = NM.SimpleConnection.new()
                    general = NM.SettingConnection.new()
                    general.set_property("id", name)
                    general.set_property("uuid", GLib.uuid_string_random())
                    general.set_property("type", "802-11-wireless")
                    general.set_property("autoconnect", auto.get_active())
                    connection.add_setting(general)
                    wireless = NM.SettingWireless.new()
                    wireless.set_property("ssid", ap.get_ssid())
                    wireless.set_property("mode", "infrastructure")
                    connection.add_setting(wireless)
                    security_setting = NM.SettingWirelessSecurity.new()
                    security_setting.set_property("key-mgmt", key_mgmt)
                    security_setting.set_property("psk", password)
                    connection.add_setting(security_setting)
                    clear_secret()
                    del password
                    wifi_operation = True
                    busy.add("Wi-Fi")
                    wifi()
                    clear_details()
                    section("Connecting…")
                    profile_uuid = general.get_property("uuid")
                    auto_connect = auto.get_active()
                    # Do not allow an unverified profile to reconnect automatically.
                    general.set_property("autoconnect", False)
                    def finish(ok, message):
                        nonlocal wifi_operation
                        wifi_operation = False
                        busy.discard("Wi-Fi")
                        wifi()
                        if generation == detail_generation and stack.get_visible_child_name() == "details":
                            if ok:
                                wifi_details(message=message)
                            else:
                                authenticate(ap, name, key_mgmt, message)
                        return False
                    def failed(message):
                        profile = nm.get_connection_by_uuid(profile_uuid)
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
                    def activated(client, result, *_):
                        try:
                            active = client.add_and_activate_connection_finish(result)
                        except GLib.Error:
                            failed("Connection failed. Check password or network availability.")
                            return
                        attempts = 0
                        def check():
                            nonlocal attempts
                            attempts += 1
                            state = active.get_state()
                            if state == NM.ActiveConnectionState.ACTIVATED:
                                profile = active.get_connection()
                                if auto_connect and profile:
                                    profile.get_setting_connection().set_property("autoconnect", True)
                                    def saved(obj, result, *_):
                                        try:
                                            obj.commit_changes_finish(result)
                                        except GLib.Error:
                                            finish(True, "Connected. Auto-connect could not be saved.")
                                            return
                                        finish(True, "Connected")
                                    profile.commit_changes_async(True, None, saved, None)
                                    return False
                                return finish(True, "Connected")
                            if state == NM.ActiveConnectionState.DEACTIVATED:
                                return failed("Connection failed. Check password or network availability.")
                            if attempts >= 45:
                                def stopped(obj, result, *_):
                                    try:
                                        obj.deactivate_connection_finish(result)
                                    except GLib.Error:
                                        finish(False, "Timeout. Could not stop connection; check network status.")
                                        return
                                    failed("Connection timed out. Try again.")
                                client.deactivate_connection_async(active, None, stopped, None)
                                return False
                            return True
                        GLib.timeout_add_seconds(1, check)
                    try:
                        nm.add_and_activate_connection_async(connection, device, ap.get_path(), None, activated, None)
                    except (GLib.Error, TypeError):
                        failed("Could not start connection.")
                entry.connect("activate", submit)
                actions = Gtk.Box(spacing=8, halign=Gtk.Align.END)
                cancel = Gtk.Button(label="Cancel")
                cancel.add_css_class("auth-action")
                cancel.connect("clicked", lambda *_: (clear_secret(), wifi_details()))
                actions.append(cancel)
                connect = Gtk.Button(label="Connect")
                connect.add_css_class("auth-action")
                connect.add_css_class("auth-primary")
                connect.connect("clicked", submit)
                actions.append(connect)
                detail_body.append(actions)
                entry.grab_focus()
            # Retained prototype for future System Settings integration.
            # Intentionally not exposed through Quick Settings navigation.
            def saved_networks(message=""):
                nonlocal detail_generation
                detail_generation += 1
                detail_title.set_text("Saved networks")
                wifi_refresh_button.set_visible(False)
                clear_details()
                scroll.set_min_content_height(0)
                scroll.get_vadjustment().set_value(0)
                if message:
                    section(message)
                active_uuids = {a.get_uuid() for a in nm.get_active_connections()}
                profiles = [p for p in nm.get_connections() if p.get_setting_wireless()]
                if not profiles:
                    section("No saved networks")
                networks = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
                networks.add_css_class("network-list")
                detail_body.append(networks)
                for profile in sorted(profiles, key=lambda p: p.get_id().casefold()):
                    uuid = profile.get_uuid()
                    name = profile.get_id()
                    row = Gtk.Box(spacing=8)
                    row.add_css_class("network-row")
                    image = Gtk.Image.new_from_icon_name("network-wireless-symbolic")
                    image.set_pixel_size(18)
                    tint_icon(image, "#ffffff")
                    row.append(image)
                    labels = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3, hexpand=True)
                    title = Gtk.Label(label=name, xalign=0, max_width_chars=18)
                    title.set_ellipsize(3)
                    title.set_tooltip_text(name)
                    labels.append(title)
                    auto = Gtk.CheckButton(label="Auto-connect", active=profile.get_setting_connection().get_autoconnect())
                    auto.add_css_class("auth-auto")
                    auto.connect("toggled", lambda widget, u=uuid: run_operation(["nmcli", "connection", "modify", "uuid", u, "connection.autoconnect", "yes" if widget.get_active() else "no"], True))
                    labels.append(auto)
                    row.append(labels)
                    forget = Gtk.Button(label="Forget")
                    forget.add_css_class("network-action")
                    forget.set_valign(Gtk.Align.CENTER)
                    forget.set_sensitive(uuid not in active_uuids)
                    forget.set_tooltip_text("Disconnect before forgetting" if uuid in active_uuids else "Remove saved credentials")
                    forget.connect("clicked", lambda _, u=uuid, n=name: confirm("Forget " + n + "?", ["nmcli", "connection", "delete", "uuid", u], "Forget", "Saved credentials will be removed."))
                    row.append(forget)
                    networks.append(row)
            def show(error=False):
                if not current():
                    return
                clear_details()
                if message:
                    section(message)
                if error:
                    section("Scan failed. Showing cached networks.")
                wifi_refresh_button.set_sensitive(True)
                scroll.get_vadjustment().set_value(0)
                active = device.get_active_access_point()
                active_path = active.get_path() if active else None
                def ssid(ap):
                    value = ap.get_ssid()
                    return bytes(value.get_data()).decode("utf-8", "replace") if value else ""
                def security(ap):
                    return "Secured" if int(ap.get_flags()) & 1 or int(ap.get_wpa_flags()) or int(ap.get_rsn_flags()) else "Open"
                def network_row(parent, title, subtitle, strength, secured, active=False, callback=None):
                    row = Gtk.Box(spacing=8)
                    row.add_css_class("network-row")
                    if active:
                        row.add_css_class("active")
                    level = "excellent" if strength >= 80 else "good" if strength >= 55 else "ok" if strength >= 30 else "weak"
                    image = Gtk.Image.new_from_icon_name("network-wireless-signal-" + level + "-symbolic")
                    image.set_pixel_size(18)
                    row.append(image)
                    labels = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3, hexpand=True)
                    label = Gtk.Label(label=title, xalign=0, max_width_chars=18)
                    label.set_ellipsize(3)
                    label.set_tooltip_text(title)
                    labels.append(label)
                    sub = Gtk.Label(label=subtitle, xalign=0, wrap=True, max_width_chars=22)
                    sub.add_css_class("muted")
                    labels.append(sub)
                    row.append(labels)
                    if secured and not active:
                        lock = Gtk.Image.new_from_icon_name("changes-prevent-symbolic")
                        lock.set_pixel_size(12)
                        row.append(lock)
                    if callback:
                        button = Gtk.Button(label="Disconnect" if active else "Connect")
                        button.add_css_class("network-action")
                        button.set_valign(Gtk.Align.CENTER)
                        button.connect("clicked", callback)
                        row.append(button)
                    parent.append(row)
                section("Connected network")
                if active:
                    network_row(detail_body, ssid(active) or "Hidden network", f"Connected · {active.get_strength()}%", active.get_strength(), security(active) != "Open", True, lambda *_: confirm("Disconnect Wi-Fi?", ["nmcli", "--wait", "25", "device", "disconnect", device.get_iface()]))
                else:
                    section("Not connected")
                section("Available networks")
                networks = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
                networks.add_css_class("network-list")
                detail_body.append(networks)
                seen = {ssid(active)} if active else set()
                profiles = device.get_available_connections()
                for ap in sorted(device.get_access_points(), key=lambda ap: ap.get_strength(), reverse=True):
                    name = ssid(ap)
                    if not name or name in seen or ap.get_path() == active_path:
                        continue
                    seen.add(name)
                    saved = next((p for p in profiles if p.get_setting_wireless() and p.get_setting_wireless().get_ssid() and bytes(p.get_setting_wireless().get_ssid().get_data()) == bytes(ap.get_ssid().get_data()) and ap.connection_valid(p)), None)
                    subtitle = f"{ap.get_strength()}% · {security(ap)}" + (" · Saved" if saved else "")
                    if saved:
                        args = ["nmcli", "--wait", "25", "connection", "up", "uuid", saved.get_uuid(), "ifname", device.get_iface(), "ap", ap.get_bssid()]
                    elif security(ap) == "Open":
                        args = ["nmcli", "--wait", "25", "device", "wifi", "connect", ap.get_bssid(), "ifname", device.get_iface()]
                    else:
                        flags = int(ap.get_wpa_flags()) | int(ap.get_rsn_flags())
                        # libnm security flags: PSK 0x100, SAE 0x400.
                        key_mgmt = "sae" if flags & 0x400 else "wpa-psk" if flags & 0x100 else None
                        network_row(networks, name, subtitle if key_mgmt else subtitle + " · Unsupported", ap.get_strength(), True,
                                    callback=(lambda _, a=ap, n=name, k=key_mgmt: authenticate(a, n, k)) if key_mgmt else None)
                        continue
                    network_row(networks, name, subtitle, ap.get_strength(), security(ap) != "Open", callback=lambda _, n=name, a=args: confirm("Connect to " + n + "?", a))
                if len(seen) == (1 if active else 0):
                    section("No other networks found")
            if rescan:
                section("Scanning networks…")
                def scanned(dev, result, *_):
                    try:
                        dev.request_scan_finish(result)
                        GLib.timeout_add(3000, lambda: (show(), False)[1])
                    except GLib.Error:
                        show(True)
                device.request_scan_async(None, scanned, None)
            else:
                show()
        bt_operation = False
        def bt_device_operation(path, method):
            nonlocal bt_operation
            if method == "Pair":
                bt_pair_device(path)
                return
            if bt_operation or not bt_scan_lock.acquire(blocking=False):
                return
            bt_operation = True
            bt_refresh.set_sensitive(False)
            clear_details()
            section("Connecting…" if method == "Connect" else "Disconnecting…")
            def finish(message):
                nonlocal bt_operation
                bt_operation = False
                if stack.get_visible_child_name() == "details" and detail_title.get_text() == "Bluetooth":
                    open_details(None, "Bluetooth", message=message)
                return False
            def worker():
                message = "Bluetooth operation failed. Try again."
                try:
                    bus = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
                    props = bus.call_sync("org.bluez", path, "org.freedesktop.DBus.Properties",
                                          "GetAll", GLib.Variant("(s)", ("org.bluez.Device1",)), None,
                                          Gio.DBusCallFlags.NONE, 3000, None).unpack()[0]
                    if method == "Connect" and not props.get("Paired"):
                        message = "Pair this device before connecting."
                    else:
                        desired = method == "Connect"
                        if bool(props.get("Connected")) != desired:
                            bus.call_sync("org.bluez", path, "org.bluez.Device1", method,
                                          None, None, Gio.DBusCallFlags.NONE, 30000, None)
                        state = bus.call_sync("org.bluez", path, "org.freedesktop.DBus.Properties",
                                              "Get", GLib.Variant("(ss)", ("org.bluez.Device1", "Connected")), None,
                                              Gio.DBusCallFlags.NONE, 3000, None).unpack()[0]
                        message = "" if bool(state) == desired else "Connection state not confirmed. Refresh to check."
                except (GLib.Error, OSError):
                    pass
                finally:
                    bt_scan_lock.release()
                    GLib.idle_add(finish, message)
            threading.Thread(target=worker, daemon=True).start()
        def bt_pair_device(path):
            nonlocal bt_operation, bt_pair_cancel
            if bt_operation or not bt_scan_lock.acquire(blocking=False):
                return
            bt_operation = True
            bt_pair_cancel = Gio.Cancellable()
            cancel = bt_pair_cancel
            bt_refresh.set_sensitive(False)
            clear_details()
            section("Pairing…")
            button = Gtk.Button(label="Cancel")
            button.add_css_class("network-action")
            button.set_halign(Gtk.Align.END)
            button.connect("clicked", lambda *_: cancel.cancel())
            detail_body.append(button)
            agent_path = "/org/oxy7/QuickSettingsPairingAgent"
            xml = """<node><interface name="org.bluez.Agent1">
              <method name="Release"/>
              <method name="Cancel"/>
              <method name="RequestPinCode"><arg type="o" direction="in"/><arg type="s" direction="out"/></method>
              <method name="DisplayPinCode"><arg type="o" direction="in"/><arg type="s" direction="in"/></method>
              <method name="RequestPasskey"><arg type="o" direction="in"/><arg type="u" direction="out"/></method>
              <method name="DisplayPasskey"><arg type="o" direction="in"/><arg type="u" direction="in"/><arg type="q" direction="in"/></method>
              <method name="RequestConfirmation"><arg type="o" direction="in"/><arg type="u" direction="in"/></method>
              <method name="RequestAuthorization"><arg type="o" direction="in"/></method>
              <method name="AuthorizeService"><arg type="o" direction="in"/><arg type="s" direction="in"/></method>
            </interface></node>"""
            pending = None
            agent_owner = None
            def reject_pending():
                nonlocal pending
                if pending is not None:
                    invocation = pending
                    pending = None
                    invocation.return_dbus_error("org.bluez.Error.Canceled", "Pairing cancelled")
            def cancel_ui():
                reject_pending()
                cancel.cancel()
            def watch_cancel():
                if cancel.is_cancelled():
                    reject_pending()
                    return False
                return bt_pair_cancel is cancel
            GLib.timeout_add(100, watch_cancel)
            def agent_call(connection, sender, object_path, interface, method, parameters, invocation):
                nonlocal pending
                if sender != agent_owner:
                    invocation.return_dbus_error("org.bluez.Error.Rejected", "Unexpected sender")
                    return
                if method in ("Release", "Cancel"):
                    cancel_ui()
                    invocation.return_value(None)
                    return
                args = parameters.unpack()
                if not args or args[0] != path or cancel.is_cancelled() or not win.get_visible() or detail_title.get_text() != "Bluetooth" or stack.get_visible_child_name() != "details":
                    invocation.return_dbus_error("org.bluez.Error.Rejected", "No matching pairing session")
                    return
                if method == "AuthorizeService":
                    invocation.return_dbus_error("org.bluez.Error.Rejected", "Service authorization not supported")
                    return
                if pending is not None:
                    invocation.return_dbus_error("org.bluez.Error.Rejected", "Authentication already pending")
                    return
                clear_details()
                scroll.set_min_content_height(0)
                detail_body.set_spacing(6)
                heading = Gtk.Label(label="Bluetooth authentication", xalign=0)
                heading.add_css_class("auth-title")
                detail_body.append(heading)
                entry = None
                display = method in ("DisplayPinCode", "DisplayPasskey")
                if method in ("RequestPinCode", "RequestPasskey"):
                    section("Enter the pairing PIN." if method == "RequestPinCode" else "Enter the numeric passkey.")
                    entry = Gtk.Entry()
                    entry.add_css_class("auth-password")
                    entry.set_max_length(16 if method == "RequestPinCode" else 6)
                    detail_body.append(entry)
                elif method in ("RequestConfirmation", "DisplayPinCode", "DisplayPasskey"):
                    section("Verify the code on both devices." if method == "RequestConfirmation" else "Enter this code on the other device.")
                    code = str(args[1]) if method == "DisplayPinCode" else f"{args[1]:06d}"
                    label = Gtk.Label(label=code)
                    label.add_css_class("auth-title")
                    detail_body.append(label)
                    if method == "DisplayPasskey":
                        section(f"Digits entered: {args[2]}/6")
                elif method == "RequestAuthorization":
                    section("Allow pairing with the selected device?")
                else:
                    invocation.return_dbus_error("org.bluez.Error.Rejected", "Unsupported authentication")
                    return
                actions = Gtk.Box(spacing=8, halign=Gtk.Align.END)
                stop = Gtk.Button(label="Cancel")
                stop.add_css_class("auth-action")
                stop.connect("clicked", lambda *_: cancel_ui())
                actions.append(stop)
                if display:
                    invocation.return_value(None)
                else:
                    pending = invocation
                    accept = Gtk.Button(label="Confirm" if method == "RequestConfirmation" else "Pair")
                    accept.add_css_class("auth-action")
                    accept.add_css_class("auth-primary")
                    def valid():
                        if entry is None:
                            return True
                        value = entry.get_text()
                        return bool(value) if method == "RequestPinCode" else value.isascii() and value.isdigit() and len(value) <= 6
                    def submit(*_):
                        nonlocal pending
                        if pending is not invocation or cancel.is_cancelled() or not valid():
                            return
                        value = entry.get_text() if entry is not None else ""
                        pending = None
                        if entry is not None:
                            entry.set_text("")
                        invocation.return_value(GLib.Variant("(s)", (value,)) if method == "RequestPinCode" else GLib.Variant("(u)", (int(value),)) if method == "RequestPasskey" else None)
                        clear_details()
                        section("Pairing…")
                        detail_body.append(Gtk.Button(label="Cancel"))
                        detail_body.get_last_child().connect("clicked", lambda *_: cancel_ui())
                    accept.set_sensitive(valid())
                    if entry is not None:
                        entry.connect("changed", lambda *_: accept.set_sensitive(valid()))
                        entry.connect("activate", submit)
                    accept.connect("clicked", submit)
                    actions.append(accept)
                detail_body.append(actions)
            def finish(message):
                nonlocal bt_operation, bt_pair_cancel
                bt_operation = False
                bt_pair_cancel = None
                bt_scan_lock.release()
                if win.get_visible() and stack.get_visible_child_name() == "details" and detail_title.get_text() == "Bluetooth":
                    open_details(None, "Bluetooth", message=message)
                return False
            try:
                bus = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
                info = Gio.DBusNodeInfo.new_for_xml(xml)
                registration = bus.register_object(agent_path, info.interfaces[0], agent_call, None, None)
                if not registration:
                    raise RuntimeError("Agent export failed")
            except (GLib.Error, OSError, RuntimeError):
                finish("Pairing agent unavailable.")
                return
            def worker():
                nonlocal agent_owner
                registered = False
                started = False
                message = "Pairing failed. Try again."
                def call(obj, interface, method, args=None, timeout=3000, cancellable=None):
                    return bus.call_sync("org.bluez", obj, interface, method, args, None,
                                         Gio.DBusCallFlags.NONE, timeout, cancellable)
                try:
                    agent_owner = bus.call_sync("org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus", "GetNameOwner", GLib.Variant("(s)", ("org.bluez",)), None, Gio.DBusCallFlags.NONE, 3000, None).unpack()[0]
                    call("/org/bluez", "org.bluez.AgentManager1", "RegisterAgent",
                         GLib.Variant("(os)", (agent_path, "KeyboardDisplay")))
                    registered = True
                    if not cancel.is_cancelled():
                        started = True
                        call(path, "org.bluez.Device1", "Pair", timeout=60000, cancellable=cancel)
                        state = call(path, "org.freedesktop.DBus.Properties", "Get",
                                     GLib.Variant("(ss)", ("org.bluez.Device1", "Paired"))).unpack()[0]
                        message = "" if state else "Pairing state not confirmed."
                except (GLib.Error, OSError):
                    message = "Pairing failed or authentication rejected. Try again."
                finally:
                    if cancel.is_cancelled():
                        message = "Pairing cancelled."
                    if started and (cancel.is_cancelled() or message):
                        try:
                            call(path, "org.bluez.Device1", "CancelPairing")
                        except GLib.Error:
                            pass
                    if registered:
                        try:
                            call("/org/bluez", "org.bluez.AgentManager1", "UnregisterAgent",
                                 GLib.Variant("(o)", (agent_path,)))
                        except GLib.Error:
                            message = "Pairing agent cleanup failed. Restart preview before retry."
                    def cleanup():
                        reject_pending()
                        bus.unregister_object(registration)
                        return finish(message)
                    GLib.idle_add(cleanup)
            threading.Thread(target=worker, daemon=True).start()
        ethernet_busy = False
        ethernet_confirm = False
        ethernet_snapshot = None
        def ethernet_visible():
            return win.get_visible() and stack.get_visible_child_name() == "details" and detail_title.get_text() == "Ethernet"
        def ethernet_action(device, disconnect):
            nonlocal ethernet_busy, ethernet_confirm
            if ethernet_busy or not ethernet_visible():
                return
            iface = device.get_iface()
            profiles = device.get_available_connections()
            if not disconnect and len(profiles) != 1:
                open_details(None, "Ethernet", message="Select or configure a wired profile in NetworkManager.")
                return
            uuid = profiles[0].get_uuid() if not disconnect else None
            def start(*_):
                nonlocal ethernet_busy, ethernet_confirm
                if ethernet_busy or not ethernet_visible():
                    return
                ethernet_confirm = False
                ethernet_busy = True
                clear_details()
                section("Disconnecting…" if disconnect else "Connecting…")
                def finish(ok):
                    nonlocal ethernet_busy
                    ethernet_busy = False
                    if ethernet_visible():
                        open_details(None, "Ethernet", message="" if ok else "Ethernet operation failed. Check connection state.")
                    return False
                def worker():
                    args = ["nmcli", "--wait", "25", "device", "disconnect", iface] if disconnect else ["nmcli", "--wait", "25", "connection", "up", "uuid", uuid, "ifname", iface]
                    try:
                        subprocess.run(args, check=True, timeout=30, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                        ok = True
                    except (OSError, subprocess.SubprocessError):
                        ok = False
                    GLib.idle_add(finish, ok)
                threading.Thread(target=worker, daemon=True).start()
            if not disconnect:
                start()
                return
            ethernet_confirm = True
            clear_details()
            section(f"Disconnect {iface}? Remote sessions may be interrupted.")
            actions = Gtk.Box(spacing=8, halign=Gtk.Align.END)
            for title, callback in (("Cancel", lambda *_: open_details(None, "Ethernet")), ("Disconnect", start)):
                button = Gtk.Button(label=title)
                button.add_css_class("network-action")
                button.connect("clicked", callback)
                actions.append(button)
            detail_body.append(actions)
        power_busy = False
        power_reads = 0
        def power_visible():
            return win.get_visible() and stack.get_visible_child_name() == "details" and detail_title.get_text() == "Battery"
        def set_power_profile(profile):
            nonlocal power_busy
            if power_busy or not power_visible() or profile not in ("power-saver", "balanced", "performance"):
                return
            power_busy = True
            clear_details()
            section("Updating Power Profile…")
            def finish(ok):
                nonlocal power_busy
                power_busy = False
                if power_visible():
                    open_details(None, "Battery", message="" if ok else "Power Profile Update Failed")
                return False
            def worker():
                ok = False
                try:
                    bus = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
                    bus.call_sync("org.freedesktop.UPower.PowerProfiles", "/org/freedesktop/UPower/PowerProfiles",
                                  "org.freedesktop.DBus.Properties", "Set",
                                  GLib.Variant("(ssv)", ("org.freedesktop.UPower.PowerProfiles", "ActiveProfile", GLib.Variant("s", profile))),
                                  None, Gio.DBusCallFlags.NONE, 5000, None)
                    actual = bus.call_sync("org.freedesktop.UPower.PowerProfiles", "/org/freedesktop/UPower/PowerProfiles",
                                           "org.freedesktop.DBus.Properties", "Get",
                                           GLib.Variant("(ss)", ("org.freedesktop.UPower.PowerProfiles", "ActiveProfile")),
                                           None, Gio.DBusCallFlags.NONE, 3000, None).unpack()[0]
                    ok = actual == profile
                except (GLib.Error, OSError):
                    pass
                GLib.idle_add(finish, ok)
            threading.Thread(target=worker, daemon=True).start()
        audio_device_busy = False
        audio_detail_reads = 0
        microphone_pending = False
        def audio_details_visible():
            return win.get_visible() and stack.get_visible_child_name() == "details" and detail_title.get_text() == "Audio"
        def microphone_slider(target, value):
            row = Gtk.Box(spacing=10)
            image = Gtk.Image.new_from_icon_name("audio-input-microphone-symbolic")
            image.set_pixel_size(18)
            row.append(image)
            scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
            scale.set_hexpand(True)
            scale.set_draw_value(False)
            scale.set_value(value)
            scale.update_property([Gtk.AccessibleProperty.LABEL], ["Microphone Volume"])
            row.append(scale)
            label = Gtk.Label(label=f"{value:.0f}%")
            label.set_width_chars(5)
            label.set_xalign(1)
            row.append(label)
            detail_body.append(row)
            pending_id = 0
            def apply():
                nonlocal pending_id, audio_device_busy, microphone_pending
                pending_id = 0
                microphone_pending = False
                if not audio_details_visible() or scale.get_parent() is None or row.get_parent() is None:
                    return False
                if audio_device_busy:
                    return False
                audio_device_busy = True
                requested = round(scale.get_value())
                scale.set_sensitive(False)
                def finish(ok):
                    nonlocal audio_device_busy
                    audio_device_busy = False
                    if audio_details_visible():
                        open_details(None, "Audio", quiet=True, message="" if ok else "Microphone Update Failed")
                    return False
                def worker():
                    try:
                        subprocess.run(("pactl", "set-source-volume", target, f"{requested}%"),
                                       check=True, timeout=5, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                        ok = True
                    except (OSError, subprocess.SubprocessError):
                        ok = False
                    GLib.idle_add(finish, ok)
                threading.Thread(target=worker, daemon=True).start()
                return False
            def changed(widget):
                nonlocal pending_id, microphone_pending
                microphone_pending = True
                label.set_text(f"{widget.get_value():.0f}%")
                if pending_id:
                    GLib.source_remove(pending_id)
                pending_id = GLib.timeout_add(250, apply)
            scale.connect("value-changed", changed)
        def audio_device_action(kind, target, mute=False):
            nonlocal audio_device_busy
            if audio_device_busy or not audio_details_visible():
                return
            audio_device_busy = True
            clear_details()
            section("Updating Audio…")
            def finish(ok):
                nonlocal audio_device_busy
                audio_device_busy = False
                refresh_audio()
                if audio_details_visible():
                    open_details(None, "Audio", message="" if ok else "Audio Update Failed")
                return False
            def worker():
                args = ("pactl", "set-source-mute", target, "toggle") if mute else ("pactl", "set-default-" + kind, target)
                try:
                    subprocess.run(args, check=True, timeout=5, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    ok = True
                except (OSError, subprocess.SubprocessError):
                    ok = False
                GLib.idle_add(finish, ok)
            threading.Thread(target=worker, daemon=True).start()
        display_busy = False
        import json as display_json
        import os as display_os
        import tempfile as display_tempfile
        preference_path = Path(display_os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config"))) / "violet" / "night-light-preferences.json"
        display_preferred = 4500
        try:
            saved_temperature = display_json.loads(preference_path.read_text()).get("temperature")
            if type(saved_temperature) is int and 2500 <= saved_temperature <= 6400:
                display_preferred = saved_temperature
        except (OSError, ValueError, AttributeError):
            pass
        def persist_display_preference(target):
            preference_path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            with display_tempfile.NamedTemporaryFile(mode="w", dir=preference_path.parent, delete=False) as file:
                display_json.dump({"temperature": display_preferred, "enabled": target < 6500}, file)
                temporary = file.name
            display_os.replace(temporary, preference_path)
        display_pending = 0
        def display_visible():
            return win.get_visible() and stack.get_visible_child_name() == "details" and detail_title.get_text() == "Display"
        def read_temperature():
            try:
                value = int(command("hyprctl", "hyprsunset", "temperature"))
                return value if 1000 <= value <= 20000 else None
            except ValueError:
                return None
        def display_set(target):
            nonlocal display_busy, display_preferred
            if display_busy:
                return
            display_busy = True
            def finish(ok):
                nonlocal display_busy, display_preferred
                display_busy = False
                if ok and target < 6500:
                    display_preferred = target
                message = "" if ok else "Night Light Update Failed"
                if ok:
                    try:
                        persist_display_preference(target)
                    except OSError:
                        message = "Preference Save Failed"
                footer.set_text(message)
                return False
            def worker():
                result = command("hyprctl", "hyprsunset", "temperature", str(target))
                GLib.idle_add(finish, result == "ok" and read_temperature() == target)
            threading.Thread(target=worker, daemon=True).start()
        def schedule_controls():
            import json
            import os
            import re
            import tempfile
            config_path = Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config"))) / "violet" / "night-light.json"
            section("Schedule")
            try:
                config = json.loads(config_path.read_text()) if config_path.exists() else {"mode": "manual"}
                if not isinstance(config, dict):
                    raise ValueError("Invalid configuration")
            except (OSError, ValueError):
                section("Schedule Configuration Unavailable")
                return
            panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            panel.add_css_class("tile")
            detail_body.append(panel)
            mode_row = Gtk.Box(spacing=8)
            icon = Gtk.Image.new_from_icon_name("alarm-symbolic")
            icon.set_pixel_size(18)
            tint_icon(icon, "#ffffff")
            mode_row.append(icon)
            mode = Gtk.DropDown.new_from_strings(["Manual", "Custom Schedule", "Sunset to Sunrise"])
            mode.set_hexpand(True)
            mode.set_selected({"custom": 1, "solar": 2}.get(config.get("mode"), 0))
            mode_row.append(mode)
            panel.append(mode_row)
            times = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            entries = {}
            for key, title, default, symbol in (("start", "Turn On", "18:00", "weather-clear-night-symbolic"), ("end", "Turn Off", "06:00", "weather-clear-symbolic")):
                times.append(Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL))
                row = Gtk.Box(spacing=8)
                icon = Gtk.Image.new_from_icon_name(symbol)
                icon.set_pixel_size(18)
                tint_icon(icon, "#ffffff")
                row.append(icon)
                row.append(Gtk.Label(label=title, xalign=0, hexpand=True))
                entry = Gtk.Entry()
                entry.add_css_class("auth-password")
                entry.set_width_chars(5)
                entry.set_max_width_chars(5)
                entry.set_size_request(76, -1)
                entry.set_hexpand(False)
                entry.set_alignment(0.5)
                entry.set_max_length(5)
                entry.set_text(str(config.get(key, default)))
                entry.set_placeholder_text("HH:MM")
                entry.update_property([Gtk.AccessibleProperty.LABEL], [title])
                entries[key] = entry
                row.append(entry)
                times.append(row)
            panel.append(times)
            times.set_visible(mode.get_selected() == 1)
            location = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            coordinates = {}
            for key, title in (("latitude", "Latitude"), ("longitude", "Longitude")):
                location.append(Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL))
                row = Gtk.Box(spacing=8)
                row.append(Gtk.Label(label=title, xalign=0, hexpand=True))
                entry = Gtk.Entry()
                entry.add_css_class("auth-password")
                entry.set_width_chars(9)
                entry.set_max_width_chars(10)
                entry.set_alignment(0.5)
                entry.set_text(str(config.get(key, "")))
                entry.set_placeholder_text("Degrees")
                coordinates[key] = entry
                row.append(entry)
                location.append(row)
            panel.append(location)
            location.set_visible(mode.get_selected() == 2)
            def mode_changed(*_):
                times.set_visible(mode.get_selected() == 1)
                location.set_visible(mode.get_selected() == 2)
            mode.connect("notify::selected", mode_changed)
            status = Gtk.Label(label="", xalign=0, wrap=True)
            status.add_css_class("muted")
            status.set_visible(False)
            panel.append(status)
            save = Gtk.Button(label="Save Schedule")
            save.add_css_class("auth-action")
            save.add_css_class("auth-primary")
            save.set_halign(Gtk.Align.FILL)
            panel.append(save)
            def submit(*_):
                custom = mode.get_selected() == 1
                start, end = (entries[k].get_text() for k in ("start", "end"))
                if custom and (not all(re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", t) for t in (start, end)) or start == end):
                    status.set_text("Enter Different Valid Times (HH:MM)")
                    status.set_visible(True)
                    return
                data = {"mode": ("manual", "custom", "solar")[mode.get_selected()], "start": start, "end": end,
                        "temperature": display_preferred}
                if mode.get_selected() == 2:
                    try:
                        lat, lon = (float(coordinates[k].get_text()) for k in ("latitude", "longitude"))
                        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                            raise ValueError("Invalid coordinates")
                        data.update(latitude=lat, longitude=lon)
                    except ValueError:
                        status.set_text("Enter Valid Coordinates")
                        status.set_visible(True)
                        return
                try:
                    config_path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
                    with tempfile.NamedTemporaryFile(mode="w", dir=config_path.parent, delete=False) as file:
                        json.dump(data, file)
                        temporary = file.name
                    os.replace(temporary, config_path)
                except OSError:
                    status.set_text("Schedule Save Failed")
                    status.set_visible(True)
                    return
                save.set_sensitive(False)
                def finish(ok):
                    if save.get_parent() is not None:
                        save.set_sensitive(True)
                        status.set_text("Schedule Saved" if ok else "Saved · Scheduler Unavailable")
                        status.set_visible(True)
                    return False
                def worker():
                    try:
                        subprocess.run(["systemctl", "--user", "start", "violet-night-light.service"], check=True, timeout=15, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                        ok = True
                    except (OSError, subprocess.SubprocessError):
                        ok = False
                    GLib.idle_add(finish, ok)
                threading.Thread(target=worker, daemon=True).start()
            save.connect("clicked", submit)
        def display_panel(generation, message):
            def render(temp):
                if generation != detail_generation or not display_visible():
                    return False
                clear_details()
                scroll.set_min_content_height(0)
                if message:
                    section(message)
                section("Brightness")
                row = Gtk.Box(spacing=10)
                row.append(Gtk.Image.new_from_icon_name("display-brightness-symbolic"))
                source, source_label = bars["Brightness"]
                scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 5, 100, 1)
                scale.set_draw_value(False)
                scale.set_hexpand(True)
                scale.set_value(source.get_value())
                scale.set_sensitive(source.get_sensitive())
                label = Gtk.Label(label=source_label.get_text())
                row.append(scale)
                row.append(label)
                detail_body.append(row)
                def update(*_):
                    if row.get_parent() is None:
                        return False
                    scale.handler_block(handler)
                    scale.set_value(source.get_value())
                    scale.handler_unblock(handler)
                    scale.set_sensitive(source.get_sensitive())
                    label.set_text(source_label.get_text())
                    return True
                handler = scale.connect("value-changed", lambda widget: source.set_value(widget.get_value()))
                GLib.timeout_add(200, update)
                section("Night Light")
                night = Gtk.Box(spacing=10)
                night.add_css_class("tile")
                image = Gtk.Image.new_from_icon_name("weather-clear-night-symbolic")
                tint_icon(image, "#ffffff")
                night.append(image)
                status = Gtk.Label(xalign=0, hexpand=True)
                night.append(status)
                toggle = Gtk.Button()
                toggle.add_css_class("network-action")
                night.append(toggle)
                detail_body.append(night)
                temperature_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
                heading = Gtk.Label(label="Color Temperature", xalign=0)
                heading.add_css_class("muted")
                temperature_box.append(heading)
                temperature_row = Gtk.Box(spacing=10)
                slider = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 2500, 6400, 100)
                slider.set_draw_value(False)
                slider.set_round_digits(0)
                slider.set_hexpand(True)
                value = Gtk.Label()
                temperature_row.append(slider)
                temperature_row.append(value)
                temperature_box.append(temperature_row)
                detail_body.append(temperature_box)
                actual = temp
                reading = False
                def sync_temperature(current):
                    nonlocal actual
                    actual = current
                    enabled = current is not None and current < 6500
                    status.set_text("Backend Unavailable" if current is None else "Enabled" if enabled else "Disabled")
                    toggle.set_label("Disable" if enabled else "Enable")
                    toggle.set_sensitive(current is not None)
                    (night.add_css_class if enabled else night.remove_css_class)("active")
                    temperature_box.set_visible(enabled)
                    if enabled:
                        slider.handler_block(slider_handler)
                        slider.set_value(max(2500, min(6400, current)))
                        slider.handler_unblock(slider_handler)
                        value.set_text(f"{current} K")
                def apply():
                    nonlocal display_pending
                    display_pending = 0
                    if display_visible() and generation == detail_generation:
                        display_set(int(slider.get_value()))
                    return False
                def changed(widget):
                    nonlocal display_pending
                    value.set_text(f"{int(widget.get_value())} K")
                    if display_pending:
                        GLib.source_remove(display_pending)
                    display_pending = GLib.timeout_add(350, apply)
                slider_handler = slider.connect("value-changed", changed)
                toggle.connect("clicked", lambda *_: display_set(6500 if actual is not None and actual < 6500 else display_preferred))
                sync_temperature(temp)
                def poll():
                    nonlocal reading
                    if generation != detail_generation or not display_visible():
                        return False
                    if reading or display_busy or display_pending:
                        return True
                    reading = True
                    def finish(current):
                        nonlocal reading
                        reading = False
                        if generation == detail_generation and display_visible() and not display_busy and not display_pending:
                            sync_temperature(current)
                        return False
                    threading.Thread(target=lambda: GLib.idle_add(finish, read_temperature()), daemon=True).start()
                    return True
                GLib.timeout_add_seconds(2, poll)
                schedule_controls()
                return False
            threading.Thread(target=lambda: GLib.idle_add(render, read_temperature()), daemon=True).start()
        def open_details(_, name, scan=False, message="", quiet=False):
            nonlocal bt_cancel, ethernet_confirm, ethernet_snapshot, power_reads, audio_detail_reads
            ethernet_confirm = False
            bt_cancel.set()
            bt_cancel = threading.Event()
            cancel = bt_cancel
            bt_refresh.set_visible(name == "Bluetooth")
            bt_refresh.set_sensitive(False)
            wifi_refresh_button.set_visible(False)
            if name == "Wi-Fi":
                wifi_details(True)
                return
            nonlocal detail_generation
            detail_generation += 1
            generation = detail_generation
            detail_title.set_text(name)
            if not quiet:
                clear_details()
                if name == "Audio":
                    scroll.set_min_content_height(0)
                section("Scanning for devices…" if scan else "Checking…")
            stack.set_visible_child_name("details")
            if name == "Display":
                scroll.set_min_content_height(0)
                display_panel(generation, message)
                return
            if name == "Bluetooth" and bt_operation:
                clear_details()
                section("Bluetooth operation in progress…")
                return
            if name == "Battery":
                power_reads += 1
            if name == "Audio" and not audio_device_busy:
                audio_detail_reads += 1
            def finish(groups):
                nonlocal power_reads, audio_detail_reads
                if name == "Audio":
                    audio_detail_reads -= 1
                if name == "Battery":
                    power_reads -= 1
                if generation != detail_generation or stack.get_visible_child_name() != "details":
                    return False
                position = scroll.get_vadjustment().get_value() if quiet else 0
                clear_details()
                if name == "Audio":
                    scroll.set_min_content_height(0)
                bt_refresh.set_sensitive(name == "Bluetooth")
                if message:
                    section(message)
                for heading, rows in groups:
                    section(heading)
                    for row in rows:
                        if name == "Audio" and row[0] == "__microphone_volume__":
                            microphone_slider(row[1], row[2])
                        else:
                            card(*row)
                if quiet:
                    GLib.idle_add(lambda: (scroll.get_vadjustment().set_value(position), False)[1])
                return False
            if name == "Audio" and audio_device_busy:
                section("Updating Audio…")
                return
            if name == "Battery" and power_busy:
                section("Updating Power Profile…")
                return
            if name == "Ethernet":
                if ethernet_busy:
                    section("Ethernet operation in progress…")
                    return
                groups = []
                for device in nm.get_devices():
                    if device.get_device_type() != NM.DeviceType.ETHERNET:
                        continue
                    state = device.get_state()
                    connected = state == NM.DeviceState.ACTIVATED
                    carrier = device.get_carrier()
                    status = ("Connected" if connected else
                              "Unmanaged" if state == NM.DeviceState.UNMANAGED else
                              "Cable disconnected" if not carrier else
                              "Connecting…" if NM.DeviceState.PREPARE <= state <= NM.DeviceState.SECONDARIES else
                              "Disconnected")
                    speed = device.get_speed()
                    active = device.get_active_connection()
                    action = "Disconnect" if connected else "Connect" if carrier and state == NM.DeviceState.DISCONNECTED and len(device.get_available_connections()) == 1 else None
                    rows = [(device.get_iface(), status + (f" · {speed} Mbps" if carrier and speed else ""),
                             "network-wired-symbolic", connected, None, action,
                             lambda _, d=device, c=connected: ethernet_action(d, c), "#4ade80" if connected else "#fbbf24" if carrier else "#a7a3b5")]
                    if carrier and state == NM.DeviceState.DISCONNECTED and not action:
                        rows.append(("Connection profile", "Select a wired profile in NetworkManager", "network-wired-symbolic"))
                    if active:
                        rows.append(("Connection", active.get_id(), "network-wired-symbolic"))
                    for family, config in (("IPv4", device.get_ip4_config()), ("IPv6", device.get_ip6_config())):
                        addresses = [f"{addr.get_address()}/{addr.get_prefix()}" for addr in config.get_addresses()] if config else []
                        if addresses:
                            rows.append((family, "\n".join(addresses), "network-wired-symbolic"))
                    mac = device.get_hw_address()
                    if mac:
                        rows.append(("MAC address", mac, "network-wired-symbolic"))
                    groups.append(("Ethernet interface", rows))
                finish(groups or [("Ethernet interfaces", [("No Ethernet interface", "Unavailable", "network-wired-symbolic")])])
                return
            def worker():
                groups = []
                if name == "Wi-Fi":
                    return
                elif name == "Audio":
                    import json
                    try:
                        for kind, heading, icon in (("sink", "Output Devices", "audio-speakers-symbolic"),
                                                     ("source", "Input Devices", "audio-input-microphone-symbolic")):
                            default = subprocess.check_output(("pactl", "get-default-" + kind), text=True, timeout=3).strip()
                            devices = json.loads(subprocess.check_output(("pactl", "-f", "json", "list", kind + "s"), text=True, timeout=3))
                            rows = []
                            for device in devices:
                                target = device["name"]
                                if kind == "source" and (target.endswith(".monitor") or device.get("monitor_of_sink") not in (None, 4294967295, "4294967295", "n/a")):
                                    continue
                                active = target == default
                                muted = bool(device.get("mute"))
                                subtitle = "Active" if active else "Available"
                                if muted:
                                    subtitle += " · Muted"
                                rows.append((device.get("description") or target, subtitle, icon, active, None,
                                             ("Unmute" if muted else "Mute") if active and kind == "source" else None if active else "Select",
                                             lambda _, k=kind, t=target, m=active and kind == "source": audio_device_action(k, t, m),
                                             "#f87171" if muted else "#a78bfa" if active else None))
                                if kind == "source" and active:
                                    channels = device.get("volume", {})
                                    values = [float(ch["value"]) / 65536 * 100 for ch in channels.values()
                                              if isinstance(ch, dict) and isinstance(ch.get("value"), (int, float))]
                                    if values:
                                        rows.append(("__microphone_volume__", target, max(0, min(100, sum(values) / len(values)))))
                            groups.append((heading, rows or [("No Devices Available", "Check Audio Connection", icon)]))
                    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
                        groups.append(("Audio", [("Audio Service Unavailable", "PipeWire PulseAudio Interface Required", "dialog-information-symbolic")]))
                elif name == "Battery":
                    groups = []
                    try:
                        profile_bus = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
                        properties = profile_bus.call_sync(
                            "org.freedesktop.UPower.PowerProfiles", "/org/freedesktop/UPower/PowerProfiles",
                            "org.freedesktop.DBus.Properties", "GetAll",
                            GLib.Variant("(s)", ("org.freedesktop.UPower.PowerProfiles",)),
                            None, Gio.DBusCallFlags.NONE, 3000, None).unpack()[0]
                        available = {item.get("Profile") for item in properties.get("Profiles", [])}
                        current = properties.get("ActiveProfile")
                        rows = []
                        for profile, title, subtitle, icon, color in (
                            ("power-saver", "Power Saver", "Save Battery Power", "power-profile-power-saver-symbolic", "#4ade80"),
                            ("balanced", "Balanced", "Balanced Power Usage", "power-profile-balanced-symbolic", "#a78bfa"),
                            ("performance", "Performance", "Maximum Performance", "power-profile-performance-symbolic", "#fbbf24")):
                            if profile not in available:
                                continue
                            active = profile == current
                            if profile == "performance" and properties.get("PerformanceDegraded"):
                                subtitle += " · Limited"
                            rows.append((title, ("Active" + (" · Limited" if profile == "performance" and properties.get("PerformanceDegraded") else "")) if active else subtitle, icon, active,
                                         None, None if active else "Select",
                                         lambda _, value=profile: set_power_profile(value), color))
                        groups.append(("Power Profile", rows or [("Unavailable", "No Supported Power Profiles", "dialog-information-symbolic")]))
                    except (GLib.Error, OSError):
                        groups.append(("Power Profile", [("Unavailable", "Power Profile Service Unavailable", "dialog-information-symbolic")]))
                    try:
                        bus = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
                        def up_call(path, interface, method, args=None):
                            return bus.call_sync("org.freedesktop.UPower", path, interface, method,
                                                 args, None, Gio.DBusCallFlags.NONE, 3000, None).unpack()
                        root = "/org/freedesktop/UPower"
                        on_battery = up_call(root, "org.freedesktop.DBus.Properties", "Get",
                                             GLib.Variant("(ss)", ("org.freedesktop.UPower", "OnBattery")))[0]
                        def power_row(title, subtitle, icon, color=None):
                            return (title, subtitle, icon, False, None, None, None, color)
                        groups.append(("Power Source", [power_row("Battery" if on_battery else "AC Power",
                                                        "Current Power Source", "battery-symbolic" if on_battery else "ac-adapter-symbolic",
                                                        "#a78bfa" if on_battery else "#4ade80")]))
                        paths = up_call(root, "org.freedesktop.UPower", "EnumerateDevices")[0]
                        for path in paths:
                            props = up_call(path, "org.freedesktop.DBus.Properties", "GetAll",
                                            GLib.Variant("(s)", ("org.freedesktop.UPower.Device",)))[0]
                            if props.get("Type") != 2 or not props.get("PowerSupply") or not props.get("IsPresent"):
                                continue
                            state = props.get("State", 0)
                            status = {1: "Charging", 2: "Discharging", 3: "Empty", 4: "Fully Charged",
                                      5: "Pending Charge", 6: "Pending Discharge"}.get(state, "Unknown")
                            percentage = props.get("Percentage")
                            charge = f"{percentage:.0f}%" if isinstance(percentage, (int, float)) and 0 <= percentage <= 100 else "Unavailable"
                            valid = charge != "Unavailable"
                            color = (None if not valid else "#4ade80" if state in (1, 4) else
                                     "#f87171" if percentage <= 10 else "#fbbf24" if percentage <= 20 else "#a78bfa")
                            rows = [power_row(props.get("NativePath") or "Battery", charge + " · " + status,
                                              props.get("IconName") or "battery-symbolic", color)]
                            full, design = props.get("EnergyFull", 0), props.get("EnergyFullDesign", 0)
                            if full > 0 and design > 0:
                                health = 100 * full / design
                                rows.append(power_row("Battery Health", f"{health:.0f}% of Design Capacity", "emblem-ok-symbolic",
                                                      "#4ade80" if health >= 80 else "#fbbf24" if health >= 60 else "#f87171"))
                                rows.append(power_row("Full Charge Capacity", f"{full:.1f} / {design:.1f} Wh", "battery-full-symbolic", "#a78bfa"))
                            seconds = props.get("TimeToFull" if state == 1 else "TimeToEmpty", 0) if state in (1, 2) else 0
                            if seconds > 0:
                                hours, minutes = divmod(int(seconds) // 60, 60)
                                rows.append(power_row("Time to Full" if state == 1 else "Time Remaining",
                                             f"About {hours}h {minutes}m", "alarm-symbolic", color))
                            groups.append(("System Battery", rows))
                        if len(groups) == 1:
                            groups.append(("System Battery", [("No Battery Detected", "Unavailable", "battery-symbolic")]))
                    except (GLib.Error, OSError):
                        groups.append(("Battery", [("Telemetry Unavailable", "UPower service unavailable or incomplete", "battery-symbolic")]))
                elif name == "Bluetooth":
                    try:
                        bus = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
                        reply = bus.call_sync(
                            "org.bluez", "/", "org.freedesktop.DBus.ObjectManager",
                            "GetManagedObjects", None, None,
                            Gio.DBusCallFlags.NONE, 3000, None)
                        objects = reply.unpack()[0]
                        adapters = {path: interfaces["org.bluez.Adapter1"]
                                    for path, interfaces in objects.items()
                                    if "org.bluez.Adapter1" in interfaces}
                        powered = {path for path, props in adapters.items()
                                   if props.get("Powered", False)}
                        groups = []
                        if scan and powered and not cancel.is_set():
                            if not bt_scan_lock.acquire(blocking=False):
                                GLib.idle_add(finish, [("Bluetooth", [("Scan busy", "Try again shortly", "bluetooth-symbolic")])])
                                return
                            started = []
                            try:
                                for path in sorted(powered):
                                    if cancel.is_set():
                                        break
                                    bus.call_sync("org.bluez", path, "org.bluez.Adapter1",
                                                  "StartDiscovery", None, None,
                                                  Gio.DBusCallFlags.NONE, 3000, None)
                                    started.append(path)
                                cancel.wait(8)
                                if not cancel.is_set():
                                    objects = bus.call_sync(
                                        "org.bluez", "/", "org.freedesktop.DBus.ObjectManager",
                                        "GetManagedObjects", None, None,
                                        Gio.DBusCallFlags.NONE, 3000, None).unpack()[0]
                            finally:
                                try:
                                    for path in started:
                                        try:
                                            bus.call_sync("org.bluez", path, "org.bluez.Adapter1",
                                                          "StopDiscovery", None, None,
                                                          Gio.DBusCallFlags.NONE, 3000, None)
                                        except GLib.Error as error:
                                            print("Bluetooth discovery cleanup failed:", error.message, flush=True)
                                finally:
                                    bt_scan_lock.release()
                            if cancel.is_set():
                                return
                        if not powered:
                            groups = [("Adapter", [("Bluetooth",
                                "Disabled" if adapters else "Unavailable",
                                "bluetooth-symbolic")])]
                        else:
                            connected, paired, available = [], [], []
                            for path, interfaces in objects.items():
                                props = interfaces.get("org.bluez.Device1")
                                if not props or props.get("Adapter") not in powered:
                                    continue
                                title = props.get("Alias") or props.get("Name") or props.get("Address") or "Unknown device"
                                icon = {"audio-headphones": "audio-headphones-symbolic",
                                        "audio-headset": "audio-headset-symbolic",
                                        "audio-card": "audio-card-symbolic",
                                        "input-mouse": "input-mouse-symbolic",
                                        "input-keyboard": "input-keyboard-symbolic",
                                        "input-gaming": "input-gaming-symbolic",
                                        "phone": "phone-symbolic",
                                        "computer": "computer-symbolic"}.get(props.get("Icon"), "bluetooth-symbolic")
                                battery = interfaces.get("org.bluez.Battery1", {}).get("Percentage")
                                suffix = f" · {battery}%" if isinstance(battery, int) and 0 <= battery <= 100 else ""
                                if props.get("Connected"):
                                    connected.append((title, "Connected" + suffix, icon, True, path, "Disconnect", None, "#4ade80"))
                                elif props.get("Paired"):
                                    paired.append((title, "Paired · Disconnected", icon, False, path, "Connect", None, "#a7a3b5"))
                                else:
                                    available.append((title, "Previously discovered", icon, False, path, "Pair"))
                            groups = [
                                ("Connected devices", connected or [("No connected devices", "Bluetooth enabled", "bluetooth-symbolic")]),
                                ("Paired devices", paired or [("No paired devices to connect", "No disconnected paired devices", "bluetooth-symbolic")]),
                                ("Discovered devices", available or [("No discovered devices", "Scan again to search nearby" if scan else "Use refresh to scan nearby", "bluetooth-symbolic")])]
                    except (GLib.Error, OSError):
                        groups = [("Bluetooth", [("Service unavailable", "Unable to read BlueZ device state", "bluetooth-symbolic")])]
                else:
                    groups = [("Ethernet interfaces", [("No interface reported", "Connection information unavailable", "network-wired-symbolic")])]
                GLib.idle_add(finish, groups)
            threading.Thread(target=worker, daemon=True).start()
        win.connect("notify::visible", lambda window, *_: leave_details() if not window.get_visible() else None)
        header = Gtk.Box(spacing=8)
        title = Gtk.Label(label="Quick Settings", xalign=0, hexpand=True)
        title.add_css_class("heading")
        header.append(title)
        close = Gtk.Button()
        close_icon = Gtk.Image.new_from_icon_name("window-close-symbolic")
        close_icon.set_pixel_size(22)
        close.set_child(close_icon)
        close.add_css_class("panel-close")
        close.set_size_request(32, 32)
        close.set_tooltip_text("Close Quick Settings")
        close.update_property([Gtk.AccessibleProperty.LABEL], ["Close Quick Settings"])
        close.connect("clicked", lambda *_: win.hide())
        header.append(close)
        box.append(header)
        nm = NM.Client.new(None)
        grid = Gtk.Grid(column_spacing=8, row_spacing=8, column_homogeneous=True)
        box.append(grid)
        labels = {}
        def tint_icon(image, color):
            provider = Gtk.CssProvider()
            provider.load_from_data(f"image {{ color: {color}; }}".encode())
            image.get_style_context().add_provider(provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 1)
        for i, (name, icon) in enumerate([("Wi-Fi","network-wireless-symbolic"),("Bluetooth","bluetooth-symbolic"),("Ethernet","network-wired-symbolic"),("Battery","battery-full-symbolic")]):
            body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
            tile = Gtk.Button(child=body) if name in ("Wi-Fi", "Bluetooth") else body
            if tile is not body:
                tile.set_sensitive(False)
                tile.update_property([Gtk.AccessibleProperty.LABEL], [f"Toggle {name}"])
            tile.add_css_class("tile")
            image = Gtk.Image.new_from_icon_name(icon)
            image.set_pixel_size(18)
            image.set_halign(Gtk.Align.START)
            tint_icon(image, "#ffffff")
            body.append(image)
            body.append(Gtk.Label(label=name, xalign=0))
            status = Gtk.Label(label="Checking…", xalign=0)
            status.add_css_class("muted")
            body.append(status)
            if name in ("Wi-Fi", "Bluetooth", "Ethernet", "Battery"):
                tile_row = Gtk.Box(spacing=0)
                tile_row.add_css_class("split-tile")
                tile.add_css_class("split-main")
                tile.set_hexpand(True)
                tile_row.append(tile)
                more = Gtk.Button()
                chevron = navigation_chevron()
                more.set_child(chevron)
                more.add_css_class("split-more")
                more.set_valign(Gtk.Align.FILL)
                more.set_size_request(28, -1)
                more.set_tooltip_text(f"{name} details")
                more.update_property([Gtk.AccessibleProperty.LABEL], [f"{name} details"])
                more.connect("clicked", open_details, name)
                tile_row.append(more)
                grid.attach(tile_row,i%2,i//2,1,1)
            else:
                grid.attach(tile,i%2,i//2,1,1)
            labels[name]=(tile,status)
        bars={}
        handlers={}
        pending={}
        audio_busy = False
        audio_reading = False
        audio_muted = None
        audio_generation = 0
        def apply_value(name):
            pending.pop(name, None)
            if name == "Volume":
                start_audio(f"{round(bars[name][0].get_value())}%")
                return False
            value=round(bars[name][0].get_value())
            args=("wpctl","set-volume","-l","1","@DEFAULT_AUDIO_SINK@",f"{value}%") if name=="Volume" else ("brightnessctl","-d","intel_backlight","set",f"{max(5,value)}%")
            try:
                subprocess.run(args, check=True, timeout=2, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                footer.set_text("")
            except (OSError, subprocess.SubprocessError):
                footer.set_text(f"{name} Update Failed")
            return False
        def changed(scale,name):
            bars[name][1].set_text(f"{scale.get_value():.0f}%")
            if name in pending:
                GLib.source_remove(pending[name])
            pending[name]=GLib.timeout_add(150,apply_value,name)
        def sync(name,value):
            if name not in pending:
                scale,label=bars[name]
                scale.handler_block(handlers[name])
                scale.set_value(value*100)
                scale.handler_unblock(handlers[name])
                label.set_text(f"{value:.0%}")
                scale.set_sensitive(True)
        for name, icon in [("Volume","audio-volume-high-symbolic"),("Brightness","display-brightness-symbolic")]:
            row=Gtk.Box(spacing=10)
            image = Gtk.Image.new_from_icon_name(icon)
            image.set_pixel_size(18)
            if name == "Volume":
                audio_icon = image
                audio_button = Gtk.Button(child=image)
                audio_button.add_css_class("audio-toggle")
                audio_button.set_size_request(32, 32)
                audio_button.set_valign(Gtk.Align.CENTER)
                audio_button.set_halign(Gtk.Align.CENTER)
                audio_button.set_sensitive(False)
                row.append(audio_button)
            else:
                icon_slot = Gtk.CenterBox()
                icon_slot.set_size_request(32, 32)
                icon_slot.set_hexpand(False)
                icon_slot.set_halign(Gtk.Align.CENTER)
                icon_slot.set_valign(Gtk.Align.CENTER)
                image.set_hexpand(False)
                image.set_halign(Gtk.Align.CENTER)
                image.set_valign(Gtk.Align.CENTER)
                icon_slot.set_center_widget(image)
                row.append(icon_slot)
            bar=Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 5 if name=="Brightness" else 0, 100, 1)
            bar.set_hexpand(True)
            bar.set_draw_value(False)
            bar.set_sensitive(False)
            bar.update_property([Gtk.AccessibleProperty.LABEL], [name])
            row.append(bar)
            label=Gtk.Label(label="—")
            label.set_width_chars(5)
            label.set_xalign(1)
            row.append(label)
            action_slot = Gtk.CenterBox()
            action_slot.set_size_request(32, 32)
            action_slot.set_hexpand(False)
            action_slot.set_valign(Gtk.Align.CENTER)
            if name in ("Volume", "Brightness"):
                more = Gtk.Button(child=navigation_chevron())
                more.add_css_class("audio-toggle")
                more.set_size_request(32, 32)
                more.set_tooltip_text("Audio Devices" if name == "Volume" else "Display Settings")
                more.connect("clicked", open_details, "Audio" if name == "Volume" else "Display")
                action_slot.set_center_widget(more)
            row.append(action_slot)
            box.append(row)
            bars[name]=(bar,label)
            handlers[name]=bar.connect("value-changed",changed,name)
        footer=Gtk.Label(label="", xalign=0)
        footer.set_visible(False)
        footer.connect("notify::label", lambda widget, *_: widget.set_visible(bool(widget.get_text())))
        footer.add_css_class("muted")
        controls = Gtk.Grid(column_spacing=6, column_homogeneous=True)
        box.append(controls)
        quick_buttons = {}
        quick_busy = False
        inhibitor = None
        def quick_button(name, icon, callback):
            button = Gtk.Button()
            button.add_css_class("tile")
            content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
            image = Gtk.Image.new_from_icon_name(icon)
            tint_icon(image, "#ffffff")
            content.append(image)
            content.append(Gtk.Label(label=name))
            button.set_child(content)
            button.connect("clicked", callback)
            return button
        def quick_state(name, active):
            button = quick_buttons[name]
            (button.add_css_class if active else button.remove_css_class)("active")
        def quick_run(action, finish):
            nonlocal quick_busy
            if quick_busy:
                return
            quick_busy = True
            def done(result):
                nonlocal quick_busy
                quick_busy = False
                finish(result)
                return False
            def worker():
                try:
                    result = action()
                except (OSError, subprocess.SubprocessError, ValueError):
                    result = None
                GLib.idle_add(done, result)
            threading.Thread(target=worker, daemon=True).start()
        def checked(*args):
            return subprocess.check_output(args, text=True, timeout=10, stderr=subprocess.DEVNULL).strip()
        import json
        import os
        import tempfile
        airplane_path = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "violet/airplane-mode.json"
        def load_airplane():
            try:
                data = json.loads(airplane_path.read_text())
            except FileNotFoundError:
                return None
            if not isinstance(data, dict) or set(data) != {"wifi", "bluetooth"} or any(type(v) is not bool for v in data.values()):
                raise ValueError("Invalid airplane recovery state")
            return data
        def save_airplane(data):
            airplane_path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            fd, name = tempfile.mkstemp(dir=airplane_path.parent)
            try:
                with os.fdopen(fd, "w") as stream:
                    json.dump(data, stream)
                    stream.flush()
                    os.fsync(stream.fileno())
                os.replace(name, airplane_path)
            finally:
                if os.path.exists(name):
                    os.unlink(name)
        def radio_state():
            wifi_state = checked("nmcli", "radio", "wifi")
            bt_state = [line.strip() for line in checked("bluetoothctl", "show").splitlines() if line.strip().startswith("Powered:")]
            if wifi_state not in ("enabled", "disabled") or bt_state not in (["Powered: yes"], ["Powered: no"]):
                raise ValueError("Radio state unavailable")
            return {"wifi": wifi_state == "enabled", "bluetooth": bt_state == ["Powered: yes"]}
        def set_radios(target):
            checked("nmcli", "radio", "wifi", "on" if target["wifi"] else "off")
            checked("bluetoothctl", "power", "on" if target["bluetooth"] else "off")
            if radio_state() != target:
                raise ValueError("Radio readback mismatch")
        def airplane(*_):
            def action():
                saved = load_airplane()
                if saved is None:
                    saved = radio_state()
                    save_airplane(saved)
                    set_radios({"wifi": False, "bluetooth": False})
                    return True
                set_radios(saved)
                airplane_path.unlink()
                return False
            def finish(result):
                if result is None:
                    footer.set_text("Airplane Mode Update Failed; Recovery May Be Required")
                    quick_state("Airplane", airplane_path.exists())
                else:
                    quick_state("Airplane", result)
                    footer.set_text("")
                wifi()
                refresh_bt()
            quick_run(action, finish)
        def dnd(*_):
            def action():
                modes = checked("makoctl", "mode").splitlines()
                checked("makoctl", "mode", "-r" if "dnd" in modes else "-a", "dnd")
                return "dnd" in checked("makoctl", "mode").splitlines()
            def finish(result):
                if result is None:
                    footer.set_text("Do Not Disturb Update Failed")
                else:
                    quick_state("DND", result)
                    footer.set_text("")
            quick_run(action, finish)
        def keep_awake(*_):
            nonlocal inhibitor
            if inhibitor is not None:
                inhibitor.close(None)
                inhibitor = None
                quick_state("Keep Awake", False)
                return
            try:
                bus = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
                result, fds = bus.call_with_unix_fd_list_sync(
                    "org.freedesktop.login1", "/org/freedesktop/login1",
                    "org.freedesktop.login1.Manager", "Inhibit",
                    GLib.Variant("(ssss)", ("idle", "Violet", "Keep Awake", "block")),
                    GLib.VariantType.new("(h)"), Gio.DBusCallFlags.NONE, 2000, None, None)
                import os
                fd = fds.get(result.unpack()[0])
                inhibitor = Gio.UnixInputStream.new(fd, True)
                quick_state("Keep Awake", True)
                footer.set_text("")
            except (GLib.Error, OSError, AttributeError):
                footer.set_text("Keep Awake Unavailable")
        for index, (name, icon, callback) in enumerate((
            ("Airplane", "airplane-mode-symbolic", airplane),
            ("DND", "notifications-disabled-symbolic", dnd),
            ("Keep Awake", "weather-clear-symbolic", keep_awake))):
            button = quick_button(name, icon, callback)
            quick_buttons[name] = button
            controls.attach(button, index, 0, 1, 1)
        try:
            quick_state("Airplane", load_airplane() is not None)
        except (OSError, ValueError):
            quick_buttons["Airplane"].set_sensitive(False)
            footer.set_text("Invalid Airplane Mode Recovery State")
        def refresh_dnd():
            if win.get_visible() and not quick_busy:
                def finish(result):
                    if result is not None:
                        quick_state("DND", result)
                quick_run(lambda: "dnd" in checked("makoctl", "mode").splitlines(), finish)
            return True
        GLib.timeout_add_seconds(3, refresh_dnd)
        session_row = Gtk.Grid(column_spacing=4, column_homogeneous=True)
        box.append(session_row)
        def session_action(name, args, confirm=True):
            def launch():
                def finish(result):
                    if result is None:
                        footer.set_text(name + " Failed")
                quick_run(lambda: checked(*args), finish)
            if not confirm:
                try:
                    subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    win.hide()
                except OSError:
                    footer.set_text(name + " Failed")
                return
            dialog = Gtk.Window(transient_for=win, modal=True, decorated=False, resizable=False)
            Layer.init_for_window(dialog)
            Layer.set_namespace(dialog, "violet-power-confirmation")
            Layer.set_layer(dialog, Layer.Layer.OVERLAY)
            Layer.set_keyboard_mode(dialog, Layer.KeyboardMode.EXCLUSIVE)
            dialog.add_css_class("violet")
            dialog.set_default_size(300, -1)
            content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
            content.add_css_class("panel")
            dialog.set_child(content)
            heading = Gtk.Label(label=name + "?", xalign=0)
            heading.add_css_class("heading")
            content.append(heading)
            descriptions = {
                "Suspend": "Put Your Computer to Sleep.",
                "Logout": "End Your Session. Save Your Work First.",
                "Restart": "Restart Your Computer. Save Your Work First.",
                "Shutdown": "Turn Off Your Computer. Save Your Work First.",
            }
            description = Gtk.Label(label=descriptions[name], xalign=0, wrap=True, max_width_chars=32)
            description.add_css_class("muted")
            content.append(description)
            actions = Gtk.Box(spacing=8, homogeneous=True)
            cancel = Gtk.Button(label="Cancel")
            cancel.add_css_class("auth-action")
            confirm_button = Gtk.Button(label=name)
            confirm_button.add_css_class("auth-action")
            confirm_button.add_css_class("auth-primary")
            cancel.connect("clicked", lambda *_: dialog.destroy())
            def confirm_action(*_):
                dialog.destroy()
                launch()
            confirm_button.connect("clicked", confirm_action)
            actions.append(cancel)
            actions.append(confirm_button)
            content.append(actions)
            keys = Gtk.EventControllerKey()
            def dismiss(_, keyval, *args):
                if keyval == Gdk.KEY_Escape:
                    dialog.destroy()
                    return True
                return False
            keys.connect("key-pressed", dismiss)
            dialog.add_controller(keys)
            dialog.present()
            cancel.grab_focus()
        session_row.attach(quick_button("Lock", "system-lock-screen-symbolic",
            lambda *_: session_action("Lock", ("hyprlock",), False)), 0, 0, 1, 1)
        power = Gtk.Button()
        power.add_css_class("tile")
        power_content = Gtk.Box(spacing=8)
        power_label = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, hexpand=True)
        power_icon = Gtk.Image.new_from_icon_name("system-shutdown-symbolic")
        tint_icon(power_icon, "#ffffff")
        power_label.append(power_icon)
        power_label.append(Gtk.Label(label="Power"))
        power_content.append(power_label)
        power_content.append(navigation_chevron())
        power.set_child(power_content)
        def power_details(*_):
            nonlocal detail_generation
            detail_generation += 1
            detail_title.set_text("Power")
            wifi_refresh_button.set_visible(False)
            bt_refresh.set_visible(False)
            clear_details()
            scroll.set_min_content_height(0)
            stack.set_visible_child_name("details")
            for name, subtitle, icon, args in (
                ("Suspend", "Sleep Session", "weather-clear-night-symbolic", ("systemctl", "suspend")),
                ("Logout", "End Current Session", "system-log-out-symbolic", ("hyprctl", "dispatch", "exit")),
                ("Restart", "Restart Computer", "system-reboot-symbolic", ("systemctl", "reboot")),
                ("Shutdown", "Power Off Computer", "system-shutdown-symbolic", ("systemctl", "poweroff"))):
                button = Gtk.Button()
                button.add_css_class("tile")
                row = Gtk.Box(spacing=10)
                image = Gtk.Image.new_from_icon_name(icon)
                image.set_pixel_size(18)
                tint_icon(image, "#ffffff")
                row.append(image)
                label = Gtk.Label(label=name, xalign=0, hexpand=True)
                row.append(label)
                row.append(navigation_chevron())
                button.set_child(row)
                button.set_tooltip_text(subtitle)
                button.connect("clicked", lambda *_, n=name, a=args: session_action(n, a))
                detail_body.append(button)
        power.connect("clicked", power_details)
        session_row.attach(power, 1, 0, 1, 1)
        def render_audio(output):
            nonlocal audio_muted
            try:
                value = max(0, min(1, float(output.split()[1])))
                audio_muted = "[MUTED]" in output
            except (ValueError, IndexError):
                audio_muted = None
                audio_button.set_sensitive(False)
                bars["Volume"][0].set_sensitive(False)
                bars["Volume"][1].set_text("—")
                return
            sync("Volume", value)
            icon = "audio-volume-muted-symbolic" if audio_muted or value == 0 else "audio-volume-low-symbolic" if value < .33 else "audio-volume-medium-symbolic" if value < .67 else "audio-volume-high-symbolic"
            audio_icon.set_from_icon_name(icon)
            action = "Unmute" if audio_muted else "Mute"
            audio_button.set_tooltip_text(action)
            audio_button.update_property([Gtk.AccessibleProperty.LABEL], [action])
            audio_button.set_sensitive(not audio_busy)
            if audio_muted and "Volume" not in pending:
                bars["Volume"][1].set_text("Muted")
        def read_audio():
            return command("wpctl", "get-volume", "@DEFAULT_AUDIO_SINK@")
        def refresh_audio():
            nonlocal audio_reading
            if audio_busy or audio_reading or "Volume" in pending:
                return
            audio_reading = True
            generation = audio_generation
            def finish(output):
                nonlocal audio_reading
                audio_reading = False
                if generation == audio_generation and not audio_busy and "Volume" not in pending:
                    render_audio(output)
                return False
            threading.Thread(target=lambda: GLib.idle_add(finish, read_audio()), daemon=True).start()
        def start_audio(value=None):
            nonlocal audio_busy, audio_generation
            if audio_busy or audio_muted is None:
                return
            audio_busy = True
            audio_generation += 1
            audio_button.set_sensitive(False)
            bars["Volume"][0].set_sensitive(False)
            args = ("wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "toggle") if value is None else ("wpctl", "set-volume", "-l", "1", "@DEFAULT_AUDIO_SINK@", value)
            def finish(ok, output):
                nonlocal audio_busy
                audio_busy = False
                render_audio(output)
                footer.set_text("" if ok else "Audio Update Failed")
                return False
            def worker():
                try:
                    subprocess.run(args, check=True, timeout=2, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    ok = True
                except (OSError, subprocess.SubprocessError):
                    ok = False
                GLib.idle_add(finish, ok, read_audio())
            threading.Thread(target=worker, daemon=True).start()
        def toggle_audio(*_):
            if "Volume" not in pending:
                start_audio()
        audio_button.connect("clicked", toggle_audio)
        radio = {"Wi-Fi": None, "Bluetooth": None}
        busy = set()
        bt_reading = False
        def render(name, value, status):
            radio[name] = value
            tile, label = labels[name]
            (tile.add_css_class if value else tile.remove_css_class)("active")
            parent = tile.get_parent()
            (parent.add_css_class if value else parent.remove_css_class)("active")
            label.set_text("Updating…" if name in busy else status)
            tile.set_sensitive(value is not None and name not in busy)
        def wifi():
            devices = [d for d in nm.get_devices() if d.get_device_type() == NM.DeviceType.WIFI]
            value = nm.wireless_get_enabled() if devices and nm.wireless_hardware_get_enabled() else None
            connected = any(d.get_state() == NM.DeviceState.ACTIVATED for d in devices)
            render("Wi-Fi", value, "Unavailable" if value is None else "Disabled" if not value else "Connected" if connected else "Disconnected")
        def read_bt():
            out = command("bluetoothctl", "show")
            return True if "Powered: yes" in out else False if "Powered: no" in out else None
        def show_bt(value):
            render("Bluetooth", value, "Unavailable" if value is None else "Enabled" if value else "Disabled")
        def refresh_bt():
            nonlocal bt_reading
            if bt_reading or "Bluetooth" in busy:
                return
            bt_reading = True
            def finish(value):
                nonlocal bt_reading
                bt_reading = False
                if "Bluetooth" not in busy:
                    show_bt(value)
                return False
            threading.Thread(target=lambda: GLib.idle_add(finish, read_bt()), daemon=True).start()
        def toggle(_, name):
            current = radio[name]
            if current is None or name in busy:
                return
            target = not current
            busy.add(name)
            render(name, current, "")
            def finish(ok, actual):
                busy.discard(name)
                if name == "Wi-Fi":
                    wifi()
                else:
                    show_bt(actual)
                footer.set_text("" if ok and radio[name] == target else f"{name} Update Failed")
                return False
            def worker():
                args = ("nmcli", "radio", "wifi", "on" if target else "off") if name == "Wi-Fi" else ("bluetoothctl", "power", "on" if target else "off")
                try:
                    subprocess.run(args, check=True, timeout=10, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    ok = True
                except (OSError, subprocess.SubprocessError):
                    ok = False
                GLib.idle_add(finish, ok, read_bt() if name == "Bluetooth" else None)
            threading.Thread(target=worker, daemon=True).start()
        for name in radio:
            labels[name][0].connect("clicked", toggle, name)
        nm.connect("notify::wireless-enabled", lambda *_: wifi())
        def refresh():
            wifi()
            refresh_bt()
            devices=nm.get_devices()
            for name, typ in [("Ethernet",NM.DeviceType.ETHERNET)]:
                matching=[d for d in devices if d.get_device_type()==typ]
                active=any(d.get_state()==NM.DeviceState.ACTIVATED for d in matching)
                status="Connected" if active else ("Disabled" if name=="Wi-Fi" and not nm.wireless_get_enabled() else "Disconnected" if matching else "Unavailable")
                tile,label=labels[name]
                label.set_text(status)
                (tile.add_css_class if active else tile.remove_css_class)("active")
                parent = tile.get_parent()
                (parent.add_css_class if active else parent.remove_css_class)("active")
            refresh_battery_overview()
            refresh_audio()
            try:
                v=int(command("brightnessctl","-d","intel_backlight","get"))/int(command("brightnessctl","-d","intel_backlight","max"))
                sync("Brightness",max(0,min(1,v)))
            except (ValueError,ZeroDivisionError):
                bars["Brightness"][1].set_text("—")
                bars["Brightness"][0].set_sensitive(False)
            return True
        battery_overview_busy = False
        def refresh_battery_overview():
            nonlocal battery_overview_busy
            if battery_overview_busy:
                return
            battery_overview_busy = True
            def finish(value):
                nonlocal battery_overview_busy
                battery_overview_busy = False
                labels["Battery"][1].set_text(value)
                return False
            def worker():
                value = "Unavailable"
                try:
                    bus = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
                    props = bus.call_sync("org.freedesktop.UPower", "/org/freedesktop/UPower/devices/DisplayDevice",
                                          "org.freedesktop.DBus.Properties", "GetAll",
                                          GLib.Variant("(s)", ("org.freedesktop.UPower.Device",)),
                                          None, Gio.DBusCallFlags.NONE, 3000, None).unpack()[0]
                    percentage = props.get("Percentage")
                    if props.get("IsPresent") and isinstance(percentage, (int, float)) and 0 <= percentage <= 100:
                        value = f"{percentage:.0f}%"
                except (GLib.Error, OSError):
                    pass
                GLib.idle_add(finish, value)
            threading.Thread(target=worker, daemon=True).start()
        audio_event_source = 0
        audio_subscription = None
        audio_retry_source = 0
        def audio_event():
            nonlocal audio_event_source
            if audio_event_source:
                return False
            def apply():
                nonlocal audio_event_source
                if audio_busy or audio_reading or "Volume" in pending or audio_device_busy or microphone_pending or audio_detail_reads:
                    return True
                audio_event_source = 0
                refresh_audio()
                if audio_details_visible():
                    open_details(None, "Audio", quiet=True)
                return False
            audio_event_source = GLib.timeout_add(300, apply)
            return False
        def start_audio_subscription():
            nonlocal audio_subscription, audio_retry_source
            audio_retry_source = 0
            try:
                audio_subscription = Gio.Subprocess.new(
                    ["env", "LC_ALL=C", "pactl", "subscribe"],
                    Gio.SubprocessFlags.STDOUT_PIPE | Gio.SubprocessFlags.STDERR_SILENCE)
                stream = Gio.DataInputStream.new(audio_subscription.get_stdout_pipe())
            except GLib.Error:
                audio_retry_source = GLib.timeout_add_seconds(5, start_audio_subscription)
                return False
            def read_next():
                stream.read_line_async(GLib.PRIORITY_DEFAULT, None, on_line)
            def on_line(source, result):
                nonlocal audio_retry_source, audio_subscription
                try:
                    line, length = source.read_line_finish_utf8(result)
                except GLib.Error:
                    line = None
                if line is None:
                    audio_subscription = None
                    audio_retry_source = GLib.timeout_add_seconds(5, start_audio_subscription)
                    return
                if any(" on " + kind + " " in line for kind in ("sink", "source", "server", "card")):
                    audio_event()
                read_next()
            read_next()
            audio_event()
            return False
        start_audio_subscription()
        power_event_source = 0
        power_subscriptions = []
        def power_event(*_):
            nonlocal power_event_source
            if power_event_source:
                return
            def apply():
                nonlocal power_event_source
                if power_visible() and (power_busy or power_reads):
                    return True
                power_event_source = 0
                refresh_battery_overview()
                if power_visible():
                    open_details(None, "Battery", quiet=True)
                return False
            power_event_source = GLib.timeout_add(350, apply)
        try:
            power_bus = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
            for sender, interface, member in (
                ("org.freedesktop.UPower", "org.freedesktop.DBus.Properties", "PropertiesChanged"),
                ("org.freedesktop.UPower", "org.freedesktop.UPower", "DeviceAdded"),
                ("org.freedesktop.UPower", "org.freedesktop.UPower", "DeviceRemoved"),
                ("org.freedesktop.UPower.PowerProfiles", "org.freedesktop.DBus.Properties", "PropertiesChanged")):
                power_subscriptions.append(power_bus.signal_subscribe(
                    sender, interface, member, None, None, Gio.DBusSignalFlags.NONE, power_event))
        except GLib.Error:
            pass
        bt_event_source = 0
        bt_subscriptions = []
        def bt_event(connection, sender, object_path, interface, member, parameters):
            nonlocal bt_event_source
            if member == "PropertiesChanged":
                changed_interface, changed, invalidated = parameters.unpack()
                relevant = {"org.bluez.Device1": {"Connected", "Paired", "Alias", "Name", "Icon"},
                            "org.bluez.Adapter1": {"Powered"},
                            "org.bluez.Battery1": {"Percentage"}}
                if not relevant.get(changed_interface, set()).intersection(set(changed) | set(invalidated)):
                    return
            if bt_event_source:
                return
            def apply_event():
                nonlocal bt_event_source
                if not win.get_visible() or stack.get_visible_child_name() != "details" or detail_title.get_text() != "Bluetooth":
                    bt_event_source = 0
                    refresh_bt()
                    return False
                if bt_operation or bt_scan_lock.locked() or not bt_refresh.get_sensitive():
                    return True
                bt_event_source = 0
                refresh_bt()
                open_details(None, "Bluetooth", quiet=True)
                return False
            bt_event_source = GLib.timeout_add(250, apply_event)
        try:
            bt_bus = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
            for interface, member in (("org.freedesktop.DBus.Properties", "PropertiesChanged"),
                                      ("org.freedesktop.DBus.ObjectManager", "InterfacesAdded"),
                                      ("org.freedesktop.DBus.ObjectManager", "InterfacesRemoved")):
                bt_subscriptions.append(bt_bus.signal_subscribe(
                    "org.bluez", interface, member, None, None,
                    Gio.DBusSignalFlags.NONE, bt_event))
        except GLib.Error:
            pass
        ethernet_event_source = 0
        def ethernet_event(*_):
            nonlocal ethernet_event_source
            if ethernet_event_source or not ethernet_visible():
                return
            def apply():
                nonlocal ethernet_event_source
                ethernet_event_source = 0
                if ethernet_visible() and not ethernet_busy and not ethernet_confirm:
                    open_details(None, "Ethernet", quiet=True)
                return False
            ethernet_event_source = GLib.timeout_add(250, apply)
        ethernet_handlers = {}
        def watch_ethernet(*_):
            devices = {d.get_path(): d for d in nm.get_devices() if d.get_device_type() == NM.DeviceType.ETHERNET}
            for path in list(ethernet_handlers):
                if path not in devices:
                    device, handlers = ethernet_handlers.pop(path)
                    for handler in handlers:
                        device.handler_disconnect(handler)
            for path, device in devices.items():
                if path not in ethernet_handlers:
                    handlers = [device.connect("notify::" + prop, ethernet_event)
                                for prop in ("state", "carrier", "speed", "ip4-config", "ip6-config", "active-connection", "available-connections")]
                    ethernet_handlers[path] = (device, handlers)
            ethernet_event()
        nm.connect("device-added", watch_ethernet)
        nm.connect("device-removed", watch_ethernet)
        watch_ethernet()
        refresh()
        timer=GLib.timeout_add_seconds(3,refresh)
        def cleanup(*_):
            GLib.source_remove(timer)
            if audio_event_source:
                GLib.source_remove(audio_event_source)
            if audio_retry_source:
                GLib.source_remove(audio_retry_source)
            if audio_subscription:
                audio_subscription.force_exit()
            if power_event_source:
                GLib.source_remove(power_event_source)
            for subscription in power_subscriptions:
                power_bus.signal_unsubscribe(subscription)
            if bt_event_source:
                GLib.source_remove(bt_event_source)
            for subscription in bt_subscriptions:
                bt_bus.signal_unsubscribe(subscription)
            for source in pending.values():
                GLib.source_remove(source)
            pending.clear()
            return False
        win.connect("close-request",lambda *_: (win.hide(), True)[1])
        keys=Gtk.EventControllerKey()
        def key(_,keyval,*args):
            if keyval==Gdk.KEY_Escape:
                win.hide()
                return True
            return False
        keys.connect("key-pressed",key)
        win.add_controller(keys)
        if "--warm" not in __import__("sys").argv:
            win.present()
        else:
            win.realize()
    def visibility_changed(self, win, *_):
        import os
        state = Path(os.environ["XDG_RUNTIME_DIR"]) / "oxy7-quick-settings-visible"
        if win.get_visible():
            state.touch(mode=0o600)
        else:
            state.unlink(missing_ok=True)
        try:
            subprocess.Popen(["systemctl", "--user", "kill", "--kill-whom=main", "--signal=RTMIN+12", "waybar.service"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError:
            pass

app=Panel()
app.run([__import__("sys").argv[0]])
