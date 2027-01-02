"""Network settings inventory page."""
import threading
import gi
gi.require_version("NM", "1.0")
from gi.repository import NM
from gi.repository import Gtk, GLib, Gdk, Pango
from ..backends.network import snapshot, wifi_snapshot, set_wifi, airplane_active, connection_details, wifi_connection_action, activate_new_wifi, saved_wifi_profiles, manage_saved_wifi, activate_hidden_wifi, ethernet_snapshot, ethernet_connection_action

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

def show_wifi_authentication(parent, name, security, submit):
    """Present a password dialog; submit(password, auto, completion) is asynchronous."""
    dialog = Gtk.Window(title="Connect to Wi-Fi", transient_for=parent,
                        modal=True, decorated=False, default_width=380)
    dialog.add_css_class("violet-settings")
    dialog.add_css_class("wifi-auth-dialog")
    provider = Gtk.CssProvider()
    provider.load_from_data(b"""
        .wifi-auth-dialog .auth-ssid { font-size: 14px; font-weight: 600; }
        .wifi-auth-dialog .auth-security { font-size: 12px; }
        .wifi-auth-dialog entry, .wifi-auth-dialog passwordentry {
            background: #292a32; color: #ffffff; border: 1px solid #45434f;
            border-radius: 7px; min-height: 34px;
        }
        .wifi-auth-dialog entry:focus-within, .wifi-auth-dialog passwordentry:focus-within {
            border-color: #8b5cf6; box-shadow: none; outline: none;
        }
        .wifi-auth-dialog checkbutton check:checked {
            background: #7950ce; border-color: #7950ce; color: white;
        }
        .wifi-auth-dialog button.auth-secondary {
            background: #30313b; color: white; border-radius: 7px; min-height: 34px;
        }
        .wifi-auth-dialog button.auth-primary {
            background: #7950ce; color: white; border-radius: 7px; min-height: 34px;
        }
        .wifi-auth-dialog button.auth-primary:hover { background: #8961dc; }
        .wifi-auth-dialog button.auth-secondary:hover { background: #3b3c48; }
        .wifi-auth-dialog button:disabled { opacity: 0.5; }
    """)
    display = parent.get_display()
    Gtk.StyleContext.add_provider_for_display(display, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 1)
    dialog.connect("destroy", lambda *_: Gtk.StyleContext.remove_provider_for_display(display, provider))
    panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
    panel.add_css_class("detail-shell")
    heading = Gtk.Label(label="Connect to Wi-Fi", xalign=0)
    heading.add_css_class("detail-heading")
    panel.append(heading)
    network = Gtk.Box(spacing=12)
    network.add_css_class("service-tile")
    image = Gtk.Image.new_from_icon_name("network-wireless-symbolic")
    image.set_pixel_size(22)
    network.append(image)
    labels = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, hexpand=True)
    ssid_label = Gtk.Label(label=name, xalign=0, wrap=True)
    ssid_label.add_css_class("auth-ssid")
    labels.append(ssid_label)
    subtitle = Gtk.Label(label=security, xalign=0, wrap=True)
    subtitle.add_css_class("muted")
    subtitle.add_css_class("auth-security")
    labels.append(subtitle)
    network.append(labels)
    panel.append(network)
    secured = security != "Open Network"
    entry = Gtk.PasswordEntry(show_peek_icon=True, hexpand=True)
    if secured:
        panel.append(Gtk.Label(label="Password", xalign=0))
        panel.append(entry)
    auto = Gtk.CheckButton(label="Connect Automatically", active=True)
    panel.append(auto)
    note = Gtk.Label(label="Switching networks may interrupt active connections.", xalign=0, wrap=True)
    note.add_css_class("muted")
    panel.append(note)
    status = Gtk.Label(xalign=0, wrap=True)
    status.set_visible(False)
    panel.append(status)
    actions = Gtk.Box(spacing=8, homogeneous=True)
    cancel = Gtk.Button(label="Cancel")
    connect = Gtk.Button(label="Connect")
    cancel.add_css_class("auth-secondary")
    connect.add_css_class("auth-primary")
    actions.append(cancel)
    actions.append(connect)
    panel.append(actions)
    pending = False

    def close_requested(*_):
        if pending:
            return True
        entry.set_text("")
        return False

    def complete(ok, message):
        nonlocal pending
        pending = False
        if ok:
            dialog.close()
            return
        entry.set_sensitive(True)
        auto.set_sensitive(True)
        cancel.set_sensitive(True)
        connect.set_sensitive(True)
        status.set_text(message)
        status.set_visible(True)
        if secured:
            entry.grab_focus()

    def apply(*_):
        nonlocal pending
        if pending:
            return
        password = entry.get_text() if secured else ""
        if secured and not password:
            status.set_text("Enter your Wi-Fi password.")
            status.set_visible(True)
            return
        pending = True
        entry.set_text("")
        entry.set_sensitive(False)
        auto.set_sensitive(False)
        cancel.set_sensitive(False)
        connect.set_sensitive(False)
        status.set_text("Connecting…")
        status.set_visible(True)
        try:
            submit(password, auto.get_active(), complete)
        except Exception:
            complete(False, "Could not start connection. Try again.")
        finally:
            del password

    cancel.connect("clicked", lambda *_: dialog.close())
    connect.connect("clicked", apply)
    entry.connect("activate", apply)
    dialog.connect("close-request", close_requested)
    keys = Gtk.EventControllerKey()
    def key_pressed(controller, keyval, keycode, state):
        if keyval == Gdk.KEY_Escape:
            if not pending:
                dialog.close()
            return True
        return False
    keys.connect("key-pressed", key_pressed)
    dialog.add_controller(keys)
    dialog.set_child(panel)
    dialog.set_focus(entry if secured else cancel)
    dialog.present()


def show_hidden_network(parent, submit):
    """Collect hidden network settings without persisting credentials locally."""
    dialog = Gtk.Window(title="Connect to Hidden Network", transient_for=parent,
                        modal=True, decorated=False, default_width=400)
    dialog.add_css_class("violet-settings")
    dialog.add_css_class("hidden-network-dialog")
    provider = Gtk.CssProvider()
    provider.load_from_data(b"""
        .hidden-network-dialog entry, .hidden-network-dialog passwordentry,
        .hidden-network-dialog dropdown button {
            background: #292a32; color: white; border: 1px solid #45434f;
            border-radius: 7px; min-height: 34px;
        }
        .hidden-network-dialog entry:focus-within,
        .hidden-network-dialog passwordentry:focus-within,
        .hidden-network-dialog dropdown button:focus {
            border-color: #8b5cf6; outline: none; box-shadow: none;
        }
        .hidden-network-dialog checkbutton check:checked {
            background: #7950ce; border-color: #7950ce; color: white;
        }
        .hidden-network-dialog button.hidden-secondary {
            background: #30313b; color: white; border-radius: 7px; min-height: 34px;
        }
        .hidden-network-dialog button.hidden-primary {
            background: #7950ce; color: white; border-radius: 7px; min-height: 34px;
        }
        .hidden-network-dialog button:disabled { opacity: 0.5; }
    """)
    display = parent.get_display()
    Gtk.StyleContext.add_provider_for_display(display, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 1)
    dialog.connect("destroy", lambda *_: Gtk.StyleContext.remove_provider_for_display(display, provider))
    panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
    panel.add_css_class("detail-shell")
    heading = Gtk.Label(label="Connect to Hidden Network", xalign=0)
    heading.add_css_class("detail-heading")
    panel.append(heading)
    panel.append(Gtk.Label(label="Network Name (SSID)", xalign=0))
    ssid = Gtk.Entry(placeholder_text="Enter network name")
    panel.append(ssid)
    panel.append(Gtk.Label(label="Security", xalign=0))
    security = Gtk.DropDown.new_from_strings(["Open Network", "WPA/WPA2 Personal", "WPA3 Personal"])
    security.set_selected(1)
    panel.append(security)
    password_label = Gtk.Label(label="Password", xalign=0)
    password = Gtk.PasswordEntry(show_peek_icon=True)
    panel.append(password_label)
    panel.append(password)
    auto = Gtk.CheckButton(label="Connect Automatically", active=True)
    panel.append(auto)
    note = Gtk.Label(label="Switching networks may interrupt active connections.", xalign=0, wrap=True)
    note.add_css_class("muted")
    panel.append(note)
    status = Gtk.Label(xalign=0, wrap=True, visible=False)
    panel.append(status)
    actions = Gtk.Box(spacing=8, homogeneous=True)
    cancel = Gtk.Button(label="Cancel")
    connect = Gtk.Button(label="Connect")
    cancel.add_css_class("hidden-secondary")
    connect.add_css_class("hidden-primary")
    actions.append(cancel)
    actions.append(connect)
    panel.append(actions)
    pending = False

    def security_changed(*_):
        secured = security.get_selected() != 0
        password_label.set_visible(secured)
        password.set_visible(secured)
        if not secured:
            password.set_text("")
    security.connect("notify::selected", security_changed)

    def complete(ok, message):
        nonlocal pending
        pending = False
        if ok:
            dialog.close()
            return
        for widget in (ssid, security, password, auto, cancel, connect):
            widget.set_sensitive(True)
        status.set_text(message)
        status.set_visible(True)

    def apply(*_):
        nonlocal pending
        if pending:
            return
        name = ssid.get_text()
        if not 1 <= len(name.encode("utf-8")) <= 32:
            status.set_text("SSID must contain 1–32 UTF-8 bytes.")
            status.set_visible(True)
            return
        key = (None, "wpa-psk", "sae")[security.get_selected()]
        secret = password.get_text() if key else ""
        if key and not secret:
            status.set_text("Enter your Wi-Fi password.")
            status.set_visible(True)
            return
        pending = True
        password.set_text("")
        for widget in (ssid, security, password, auto, cancel, connect):
            widget.set_sensitive(False)
        status.set_text("Connecting…")
        status.set_visible(True)
        try:
            submit(name, key, secret, auto.get_active(), complete)
        except Exception:
            complete(False, "Could not start connection. Try again.")
        finally:
            del secret

    def close_requested(*_):
        if pending:
            return True
        password.set_text("")
        return False
    def key_pressed(controller, keyval, keycode, state):
        if keyval == Gdk.KEY_Escape:
            if not pending:
                dialog.close()
            return True
        return False
    keys = Gtk.EventControllerKey()
    keys.connect("key-pressed", key_pressed)
    dialog.add_controller(keys)
    dialog.connect("close-request", close_requested)
    cancel.connect("clicked", lambda *_: dialog.close())
    connect.connect("clicked", apply)
    password.connect("activate", apply)
    dialog.set_child(panel)
    dialog.set_focus(ssid)
    dialog.present()


def populate(content, header):
    refresh = Gtk.Button(label="Refresh")
    header.append(refresh)
    wifi = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
    wifi.add_css_class("section")
    wifi_header = Gtk.Box(spacing=8)
    wifi_title = Gtk.Label(label="Wi-Fi", xalign=0, hexpand=True)
    wifi_title.add_css_class("section-title")
    wifi_header.append(wifi_title)
    radio = Gtk.Label(label="Loading…")
    wifi_header.append(radio)
    toggle = Gtk.Switch(valign=Gtk.Align.CENTER, sensitive=False)
    wifi_header.append(toggle)
    wifi.append(wifi_header)
    wifi_body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
    wifi.append(wifi_body)
    error = Gtk.Label(xalign=0, wrap=True)
    error.add_css_class("muted")
    error.set_visible(False)
    wifi.append(error)
    content.append(wifi)
    ethernet = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
    ethernet.add_css_class('section')
    ethernet_title = Gtk.Label(label='Ethernet', xalign=0)
    ethernet_title.add_css_class('section-title')
    ethernet.append(ethernet_title)
    ethernet_body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
    ethernet.append(ethernet_body)
    content.append(ethernet)
    sections = {}
    for key, title in (("devices", "Network Interfaces"), ("profiles", "Saved Connections")):
        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        card.add_css_class("section")
        heading = Gtk.Label(label=title, xalign=0)
        heading.add_css_class("section-title")
        card.append(heading)
        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        card.append(body)
        content.append(card)
        sections[key] = body
    busy = False
    auth_client = None

    def connect_hidden(*_):
        nonlocal auth_client
        if busy or airplane_active():
            return

        def submit(name, key, password, auto, complete):
            nonlocal busy, auth_client
            if busy or airplane_active():
                complete(False, "Wi-Fi is busy or Airplane Mode is active.")
                return
            try:
                if auth_client is None:
                    auth_client = NM.Client.new(None)
                if not auth_client.wireless_get_enabled():
                    raise RuntimeError("Enable Wi-Fi before connecting.")
                devices = [d for d in auth_client.get_devices()
                           if d.get_device_type() == NM.DeviceType.WIFI]
                if len(devices) != 1:
                    raise RuntimeError("A unique Wi-Fi interface is required")
            except Exception as exc:
                complete(False, str(exc) if isinstance(exc, RuntimeError) else "Unable to access Wi-Fi interface.")
                return
            busy = True
            refresh.set_sensitive(False)
            toggle.set_sensitive(False)
            wifi_body.set_sensitive(False)
            for body in sections.values():
                body.set_sensitive(False)

            def finished(ok, message):
                nonlocal busy
                busy = False
                refresh.set_sensitive(True)
                toggle.set_sensitive(not airplane_active())
                wifi_body.set_sensitive(True)
                for body in sections.values():
                    body.set_sensitive(True)
                complete(ok, message)
                if ok:
                    load()

            try:
                activate_hidden_wifi(auth_client, devices[0], name, key, password, auto, finished)
            except Exception:
                finished(False, "Unable to start hidden network authentication.")

        show_hidden_network(content.get_root(), submit)

    def connect_new(name):
        nonlocal busy, auth_client
        if busy or airplane_active():
            return
        try:
            if auth_client is None:
                auth_client = NM.Client.new(None)
            devices = [d for d in auth_client.get_devices()
                       if d.get_device_type() == NM.DeviceType.WIFI]
            if len(devices) != 1:
                raise RuntimeError("A unique Wi-Fi interface is required")
            device = devices[0]
            candidates = [ap for ap in device.get_access_points()
                          if ap.get_ssid() is not None
                          and ap.get_ssid().get_data() == name.encode("utf-8")]
            if not candidates:
                raise RuntimeError("Network is no longer available")
            saved = [p for p in auth_client.get_connections()
                     if p.get_setting_wireless() is not None
                     and p.get_setting_wireless().get_ssid() is not None
                     and p.get_setting_wireless().get_ssid().get_data() == name.encode("utf-8")]
            if saved:
                if len(saved) != 1:
                    raise RuntimeError("Multiple saved profiles exist")
                return load(action=(name, False))
            ap = max(candidates, key=lambda item: item.get_strength())
            flags = ap.get_flags()
            security = ap.get_wpa_flags() | ap.get_rsn_flags()
            if security & getattr(NM, "80211ApSecurityFlags").KEY_MGMT_SAE:
                key_mgmt, label = "sae", "WPA3 Personal"
            elif security & getattr(NM, "80211ApSecurityFlags").KEY_MGMT_PSK:
                key_mgmt, label = "wpa-psk", "WPA/WPA2 Personal"
            elif not security and not (flags & getattr(NM, "80211ApFlags").PRIVACY):
                key_mgmt, label = None, "Open Network"
            else:
                raise RuntimeError("Unsupported Wi-Fi security")
        except (GLib.Error, RuntimeError, AttributeError, TypeError) as exc:
            error.set_text(str(exc) if isinstance(exc, RuntimeError) else "Unable to inspect Wi-Fi security.")
            error.set_visible(True)
            return

        def submit(password, auto, complete):
            nonlocal busy
            if busy or airplane_active():
                complete(False, "Wi-Fi is busy or Airplane Mode is active.")
                return
            busy = True
            refresh.set_sensitive(False)
            toggle.set_sensitive(False)
            wifi_body.set_sensitive(False)

            def finished(ok, message):
                nonlocal busy
                busy = False
                refresh.set_sensitive(True)
                toggle.set_sensitive(not airplane_active())
                wifi_body.set_sensitive(True)
                complete(ok, message)
                if ok:
                    load()

            try:
                activate_new_wifi(auth_client, device, ap, name, key_mgmt, password, auto, finished)
            except Exception:
                finished(False, "Unable to start Wi-Fi authentication.")

        show_wifi_authentication(content.get_root(), name, label, submit)

    def show_ethernet_details(button, iface):
        button.set_sensitive(False)
        def worker():
            try:
                record = next(r for r in ethernet_snapshot() if r["interface"] == iface)
            except Exception:
                record = None
            def done():
                button.set_sensitive(True)
                if not button.get_mapped():
                    return False
                dialog = Gtk.Window(title="Connection Details", transient_for=content.get_root(),
                                    modal=True, decorated=False, default_width=540, default_height=480)
                dialog.add_css_class("violet-settings")
                shell = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
                shell.add_css_class("detail-shell")
                heading = Gtk.Label(label="Connection Details", xalign=0)
                heading.add_css_class("detail-heading")
                shell.append(heading)
                subtitle = Gtk.Label(label="Ethernet Connection · " + iface, xalign=0)
                subtitle.add_css_class("muted")
                shell.append(subtitle)
                scroll = Gtk.ScrolledWindow(vexpand=True)
                scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
                panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
                panel.set_margin_end(12)
                scroll.set_child(panel)
                shell.append(scroll)
                groups = [("Status", [("Interface", iface), ("State", "Unavailable — Refresh and Retry")])]
                if record is not None:
                    speed = record["speed_mbps"]
                    link = (f"{speed / 1000:g} Gbps" if speed >= 1000 else f"{speed} Mbps") if speed else "Unavailable"
                    groups = [
                        ("Connection", [("Profile", record["connection"]), ("State", record["state"].replace("-", " ").title()),
                         ("Carrier", "Connected" if record["carrier"] is True else "No Carrier" if record["carrier"] is False else "Unknown"),
                         ("Link Speed", link), ("Duplex", (record["duplex"] or "Unavailable").title())]),
                        ("Interface", [("Device", iface), ("MAC Address", record["mac"]), ("MTU", record["mtu"])]),
                    ]
                    for family in ("ipv4", "ipv6"):
                        groups.append((family.upper(), [(label, "\n".join(record[family][key]) or "Unavailable")
                                       for key, label in (("address", "Address"), ("gateway", "Gateway"), ("dns", "DNS"))]))
                for title, entries in groups:
                    card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
                    card.add_css_class("section")
                    label = Gtk.Label(label=title, xalign=0)
                    label.add_css_class("section-title")
                    card.append(label)
                    for name, value in entries:
                        row = Gtk.Box(spacing=12)
                        row.append(Gtk.Label(label=name, xalign=0, hexpand=True))
                        label = Gtk.Label(label=value if value not in (None, "", "--") else "Unavailable",
                                          xalign=1, selectable=True, wrap=True)
                        label.add_css_class("muted")
                        row.append(label)
                        card.append(row)
                    panel.append(card)
                close = Gtk.Button(label="Close")
                close.add_css_class("detail-close")
                close.set_halign(Gtk.Align.END)
                close.connect("clicked", lambda *_: dialog.close())
                shell.append(close)
                keys = Gtk.EventControllerKey()
                def escape(controller, keyval, keycode, state):
                    if keyval == Gdk.KEY_Escape:
                        dialog.close()
                        return True
                    return False
                keys.connect("key-pressed", escape)
                dialog.add_controller(keys)
                dialog.set_child(shell)
                dialog.set_focus(close)
                dialog.present()
                return False
            GLib.idle_add(done)
        threading.Thread(target=worker, daemon=True).start()

    def show_details(button, ssid, freq, signal, security):
        button.set_sensitive(False)
        def worker():
            try:
                groups = connection_details()
            except Exception:
                groups = [("Connection Details", [("Status", "Unavailable — Refresh and Retry")])]
            def done():
                button.set_sensitive(True)
                if not button.get_mapped():
                    return False
                dialog = Gtk.Window(title="Connection Details", transient_for=content.get_root(), modal=True, default_width=540, default_height=480)
                dialog.add_css_class("violet-settings")
                dialog.set_decorated(False)
                dialog.set_default_size(620, 580)
                shell = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
                shell.add_css_class("detail-shell")
                dialog.set_child(shell)
                top = Gtk.Box(spacing=8)
                title_label = Gtk.Label(label="Connection Details", xalign=0, hexpand=True)
                title_label.add_css_class("detail-heading")
                top.append(title_label)
                dismiss = Gtk.Button()
                dismiss.set_child(Gtk.Image.new_from_icon_name("window-close-symbolic"))
                dismiss.set_tooltip_text("Close")
                dismiss.connect("clicked", lambda *_: dialog.close())
                top.append(dismiss)
                heading_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
                heading_box.append(top)
                shell.append(heading_box)
                subtitle = Gtk.Label(label="Active Wi-Fi Connection", xalign=0)
                subtitle.add_css_class("muted")
                heading_box.append(subtitle)
                scroll = Gtk.ScrolledWindow(vexpand=True)
                scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
                panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
                panel.set_margin_end(12)
                scroll.set_child(panel)
                shell.append(scroll)
                keys = Gtk.EventControllerKey()
                def on_key(controller, keyval, keycode, state):
                    if keyval == Gdk.KEY_Escape:
                        dialog.close()
                        return True
                    return False
                keys.connect("key-pressed", on_key)
                dialog.add_controller(keys)
                for title, entries in [("Connection", [("SSID", ssid), ("Frequency", freq), ("Signal", signal + "%" if signal.isdigit() else "Unknown"), ("Security", "Open" if security in ("", "--") else security)])] + groups:
                    card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
                    card.add_css_class("section")
                    heading = Gtk.Label(label=title, xalign=0)
                    heading.add_css_class("section-title")
                    card.append(heading)
                    for name, value in entries:
                        row = Gtk.Box(spacing=12)
                        row.append(Gtk.Label(label=name, xalign=0, hexpand=True))
                        label = Gtk.Label(label=value or "Unavailable", xalign=1, selectable=True, wrap=True)
                        label.add_css_class("muted")
                        row.append(label)
                        card.append(row)
                    panel.append(card)
                close = Gtk.Button(label="Close")
                close.connect("clicked", lambda *_: dialog.close())
                close.add_css_class("detail-close")
                close.set_halign(Gtk.Align.END)
                shell.append(close)
                dialog.set_focus(close)
                dialog.present()
                def reset_scroll():
                    adjustment = scroll.get_vadjustment()
                    adjustment.set_value(adjustment.get_lower())
                    return False
                GLib.idle_add(reset_scroll)
                return False
            GLib.idle_add(done)
        threading.Thread(target=worker, daemon=True).start()
    def show_profile(record):
        uuid, name, kind, device, auto, priority = record
        dialog = Gtk.Window(title="Network Profile", transient_for=content.get_root(),
                            modal=True, decorated=False, default_width=400)
        dialog.add_css_class("violet-settings")
        dialog.add_css_class("saved-profile-dialog")
        provider = Gtk.CssProvider()
        provider.load_from_data(b"""
            .saved-profile-dialog button, .saved-profile-confirm button {
                background: #30313b; color: white; border-radius: 7px;
                min-height: 34px;
            }
            .saved-profile-dialog button.suggested-action,
            .saved-profile-confirm button.suggested-action {
                background: #7950ce; color: white;
            }
            .saved-profile-dialog button.destructive-action {
                color: #f87171;
            }
            .saved-profile-confirm button.destructive-action {
                background: #8f3039; color: white;
            }
            .saved-profile-dialog button:disabled { opacity: 0.45; }
            .saved-profile-dialog spinbutton {
                background: #292a32; color: white; border: 1px solid #45434f;
                border-radius: 7px;
            }
            .saved-profile-dialog spinbutton text {
                background: transparent; color: white;
            }
            .saved-profile-dialog spinbutton button {
                background: transparent; min-height: 26px;
            }
            .saved-profile-dialog spinbutton:focus,
            .saved-profile-dialog spinbutton:focus-within {
                border-color: #8b5cf6; box-shadow: none; outline: none;
            }
            .saved-profile-dialog spinbutton text:focus,
            .saved-profile-dialog spinbutton text:focus-within,
            .saved-profile-dialog spinbutton button:focus,
            .saved-profile-dialog spinbutton button:focus-visible {
                outline: none; box-shadow: none;
            }
            .saved-profile-dialog spinbutton text selection {
                background-color: #7950ce; color: white;
            }
        """)
        display = dialog.get_display()
        Gtk.StyleContext.add_provider_for_display(display, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 1)
        dialog.connect("destroy", lambda *_: Gtk.StyleContext.remove_provider_for_display(display, provider))
        panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        panel.add_css_class("detail-shell")
        heading = Gtk.Label(label="Network Profile", xalign=0)
        heading.add_css_class("detail-heading")
        panel.append(heading)
        identity = Gtk.Box(spacing=10)
        identity.add_css_class("service-tile")
        identity.append(Gtk.Image.new_from_icon_name("network-wireless-symbolic"))
        labels = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, hexpand=True)
        labels.append(Gtk.Label(label=name, xalign=0, wrap=True))
        subtitle = Gtk.Label(label="Wi-Fi · " + ("Active" if device not in ("", "--") else "Saved"), xalign=0)
        subtitle.add_css_class("muted")
        labels.append(subtitle)
        identity.append(labels)
        panel.append(identity)
        auto_row = Gtk.Box(spacing=8)
        auto_row.append(Gtk.Label(label="Auto Connect", xalign=0, hexpand=True))
        switch = Gtk.Switch(active=auto == "yes", valign=Gtk.Align.CENTER)
        auto_row.append(switch)
        panel.append(auto_row)
        priority_row = Gtk.Box(spacing=8)
        priority_row.append(Gtk.Label(label="Connection Priority", xalign=0, hexpand=True))
        spin = Gtk.SpinButton.new_with_range(-999, 999, 1)
        spin.set_value(int(priority))
        priority_row.append(spin)
        panel.append(priority_row)
        note = Gtk.Label(label="Higher priority is preferred for automatic connections.", xalign=0, wrap=True)
        note.add_css_class("muted")
        panel.append(note)
        actions = Gtk.Box(spacing=8, homogeneous=True)
        close = Gtk.Button(label="Cancel")
        save = Gtk.Button(label="Save")
        save.add_css_class("suggested-action")
        actions.append(close)
        actions.append(save)
        panel.append(actions)
        close.connect("clicked", lambda *_: dialog.close())
        def apply(*_):
            dialog.close()
            load(profile_action=(uuid, "save", switch.get_active(), spin.get_value_as_int()))
        save.connect("clicked", apply)
        active = device not in ("", "--")
        management = Gtk.Box(spacing=8, homogeneous=True)
        connect = Gtk.Button(label="Connect")
        forget = Gtk.Button(label="Forget Network")
        forget.add_css_class("destructive-action")
        connect.set_sensitive(not active and not airplane_active())
        forget.set_sensitive(not active)
        if active:
            forget.set_tooltip_text("Disconnect this network first")
        management.append(connect)
        management.append(forget)
        panel.append(management)

        def confirm(action):
            prompt = Gtk.Window(title="Forget Network" if action == "forget" else "Connect to Wi-Fi",
                                transient_for=dialog, modal=True, decorated=False, default_width=360)
            prompt.add_css_class("violet-settings")
            prompt.add_css_class("saved-profile-confirm")
            shell = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
            shell.add_css_class("detail-shell")
            title = Gtk.Label(label="Forget Network?" if action == "forget" else "Connect to Wi-Fi?", xalign=0)
            title.add_css_class("detail-heading")
            shell.append(title)
            shell.append(Gtk.Label(label=name, xalign=0, wrap=True))
            message = Gtk.Label(label="Reconnecting will require your Wi-Fi password." if action == "forget" else "Switching networks may interrupt active connections.", xalign=0, wrap=True)
            message.add_css_class("muted")
            shell.append(message)
            buttons = Gtk.Box(spacing=8, homogeneous=True)
            cancel = Gtk.Button(label="Cancel")
            proceed = Gtk.Button(label="Forget" if action == "forget" else "Connect")
            proceed.add_css_class("destructive-action" if action == "forget" else "suggested-action")
            buttons.append(cancel)
            buttons.append(proceed)
            shell.append(buttons)
            cancel.connect("clicked", lambda *_: prompt.close())
            def execute(*_):
                prompt.close()
                dialog.close()
                load(profile_action=(uuid, action))
            proceed.connect("clicked", execute)
            controller = Gtk.EventControllerKey()
            def escape(widget, keyval, keycode, state):
                if keyval == Gdk.KEY_Escape:
                    prompt.close()
                    return True
                return False
            controller.connect("key-pressed", escape)
            prompt.add_controller(controller)
            prompt.set_child(shell)
            prompt.set_focus(cancel)
            prompt.present()
        connect.connect("clicked", lambda *_: confirm("connect"))
        forget.connect("clicked", lambda *_: confirm("forget"))
        keys = Gtk.EventControllerKey()
        def key_pressed(controller, keyval, keycode, state):
            if keyval == Gdk.KEY_Escape:
                dialog.close()
                return True
            return False
        keys.connect("key-pressed", key_pressed)
        dialog.add_controller(keys)
        dialog.set_child(panel)
        dialog.set_focus(close)
        dialog.present()

    def load(*_, rescan=False, desired=None, action=None, profile_action=None, ethernet_action=None):
        nonlocal busy
        if busy or not content.get_mapped():
            return
        busy = True
        refresh.set_sensitive(False)
        toggle.set_sensitive(False)
        error.set_visible(False)
        if rescan:
            error.set_text("Scanning Nearby Networks…")
            error.set_visible(True)
        wifi_body.set_sensitive(False)
        ethernet_body.set_sensitive(False)
        def worker():
            failure = None
            try:
                if ethernet_action is not None:
                    ethernet_connection_action(*ethernet_action)
                elif profile_action is not None:
                    manage_saved_wifi(*profile_action)
                elif action is not None:
                    wifi_connection_action(*action)
                elif desired is not None:
                    set_wifi(desired)
            except Exception:
                failure = "Ethernet Action Failed — Check Carrier, Profile or Permissions." if ethernet_action is not None else "Profile Action Failed — Refresh and Retry." if profile_action is not None else "Connection Action Failed — Check Saved Profile or Permissions." if action is not None else "Unable to change Wi-Fi radio. Check Airplane Mode or permissions."
            try:
                data = snapshot()
                try:
                    data['saved_wifi'] = saved_wifi_profiles()
                except Exception:
                    data['saved_wifi'] = []
                    failure = failure or 'Saved Wi-Fi profile management unavailable.'
            except Exception:
                data = None
            try:
                wireless = wifi_snapshot(rescan=rescan)
            except Exception as exc:
                import subprocess
                reason = (exc.stderr or "").strip() if isinstance(exc, subprocess.CalledProcessError) else str(exc)
                failure = failure or ("Scan Failed — " + (reason or type(exc).__name__) if rescan else "Unable to read Wi-Fi networks.")
                try:
                    wireless = wifi_snapshot() if rescan else None
                except Exception:
                    wireless = None
            try:
                wired = ethernet_snapshot()
            except Exception:
                wired = None
            def done():
                nonlocal busy
                busy = False
                refresh.set_sensitive(True)
                wifi_body.set_sensitive(True)
                ethernet_body.set_sensitive(True)
                while ethernet_body.get_first_child():
                    ethernet_body.remove(ethernet_body.get_first_child())
                if not wired:
                    ethernet_body.append(Gtk.Label(label="Unable to read Ethernet interfaces" if wired is None else "No Ethernet Interfaces", xalign=0))
                for record in wired or []:
                    tile = Gtk.Box(spacing=12)
                    tile.add_css_class("service-tile")
                    image = Gtk.Image.new_from_icon_name("network-wired-symbolic")
                    image.set_pixel_size(18)
                    tile.append(image)
                    labels = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, hexpand=True)
                    state = record["state"]
                    active = state == "connected"
                    name = record["connection"] if active and record["connection"] not in ("", "--") else record["interface"]
                    primary = Gtk.Label(label=name, xalign=0)
                    primary.set_ellipsize(Pango.EllipsizeMode.END)
                    primary.set_max_width_chars(32)
                    primary.set_tooltip_text(name)
                    labels.append(primary)
                    speed = record["speed_mbps"]
                    link = (f"{speed / 1000:g} Gbps" if speed >= 1000 else f"{speed} Mbps") if speed else "No Carrier" if record["carrier"] is False else "Link Unknown"
                    detail = Gtk.Label(label=" · ".join((record["interface"], link)), xalign=0, wrap=True)
                    detail.add_css_class("muted")
                    labels.append(detail)
                    tile.append(labels)
                    status = Gtk.Label(label="● " + ("Connected" if active else "External" if state == "connected (externally)" else "Cable Unplugged" if record["carrier"] is False and state == "unavailable" else state.replace("-", " ").title()), xalign=1)
                    status.add_css_class("service-active" if active else "muted")
                    tile.append(status)
                    details = Gtk.Button()
                    details.add_css_class("detail-chevron")
                    details.set_child(navigation_chevron())
                    details.set_tooltip_text("Connection Details")
                    details.connect("clicked", lambda widget, iface=record["interface"]: show_ethernet_details(widget, iface))
                    tile.append(details)
                    if active or (state == "disconnected" and record["carrier"] is True):
                        action_button = Gtk.Button(label="Disconnect" if active else "Connect")
                        action_button.set_valign(Gtk.Align.CENTER)
                        action_button.set_sensitive(not active or bool(record["uuid"] and record["uuid"] != "--"))
                        def wired_action(widget, iface=record["interface"], disconnect=active, uuid=record["uuid"], profile=name):
                            if busy:
                                return
                            if not disconnect:
                                load(ethernet_action=(iface, False, None))
                                return
                            dialog = Gtk.Window(title="Ethernet Connection", transient_for=content.get_root(),
                                                modal=True, decorated=False, default_width=360)
                            dialog.add_css_class("violet-settings")
                            panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
                            panel.add_css_class("detail-shell")
                            heading = Gtk.Label(label="Disconnect Ethernet?", xalign=0)
                            heading.add_css_class("detail-heading")
                            panel.append(heading)
                            panel.append(Gtk.Label(label=profile + " · " + iface, xalign=0, wrap=True))
                            note = Gtk.Label(label="This may interrupt active network sessions.", xalign=0, wrap=True)
                            note.add_css_class("muted")
                            panel.append(note)
                            actions = Gtk.Box(spacing=8, homogeneous=True)
                            cancel = Gtk.Button(label="Cancel")
                            proceed = Gtk.Button(label="Disconnect")
                            cancel.connect("clicked", lambda *_: dialog.close())
                            def apply(*_):
                                dialog.close()
                                load(ethernet_action=(iface, True, uuid))
                            proceed.connect("clicked", apply)
                            actions.append(cancel)
                            actions.append(proceed)
                            panel.append(actions)
                            dialog.set_child(panel)
                            keys = Gtk.EventControllerKey()
                            def key_pressed(controller, keyval, keycode, state):
                                if keyval == Gdk.KEY_Escape:
                                    dialog.close()
                                    return True
                                return False
                            keys.connect("key-pressed", key_pressed)
                            dialog.add_controller(keys)
                            dialog.set_focus(cancel)
                            dialog.present()
                        action_button.connect("clicked", wired_action)
                        tile.append(action_button)
                    ethernet_body.append(tile)
                while wifi_body.get_first_child():
                    wifi_body.remove(wifi_body.get_first_child())
                radio_state = wireless["radio"] if wireless else "unavailable"
                radio.set_text(radio_state.title())
                toggle.handler_block(toggle_handler)
                toggle.set_active(radio_state == "enabled")
                toggle.set_state(radio_state == "enabled")
                toggle.handler_unblock(toggle_handler)
                toggle.set_sensitive(radio_state in ("enabled", "disabled") and not airplane_active())
                error.set_text(failure or ("Disable Airplane Mode to change Wi-Fi." if airplane_active() else ""))
                error.set_visible(bool(error.get_text()))
                radio.remove_css_class("service-active")
                radio.remove_css_class("muted")
                radio.add_css_class("service-active" if radio_state == "enabled" else "muted")
                aps = wireless["aps"] if wireless else []
                for active_group, heading in ((True, "Current Network"), (False, "Available Networks")):
                    title = Gtk.Label(label=heading, xalign=0)
                    title.add_css_class("muted")
                    heading_row = Gtk.Box(spacing=8)
                    title.set_hexpand(True)
                    heading_row.append(title)
                    if not active_group:
                        scan = Gtk.Button(label="Scan", sensitive=radio_state == "enabled")
                        scan.connect("clicked", lambda *_: load(rescan=True))
                        if rescan and not failure and radio_state == "enabled":
                            count = len(aps)
                            summary = Gtk.Label(label=f"{count} Access Point" + ("" if count == 1 else "s") + " Found")
                            summary.add_css_class("muted")
                            heading_row.append(summary)
                        hidden_button = Gtk.Button(label="Hidden Network", sensitive=radio_state == "enabled" and not airplane_active())
                        hidden_button.connect("clicked", connect_hidden)
                        heading_row.append(hidden_button)
                        heading_row.append(scan)
                    wifi_body.append(heading_row)
                    records = [ap for ap in aps if (ap[0] == "*") == active_group]
                    if not records:
                        wifi_body.append(Gtk.Label(label="Unavailable" if wireless is None else "Wi-Fi Disabled" if radio_state == "disabled" else ("Scan Failed" if rescan and failure else "No Other Networks Found" if rescan else "Scan for Nearby Networks") if not active_group else "Not Connected", xalign=0))
                    for used, ssid, freq, signal, security in records:
                        tile = Gtk.Box(spacing=12)
                        tile.add_css_class("service-tile")
                        image = Gtk.Image.new_from_icon_name("network-wireless-symbolic")
                        image.set_pixel_size(18)
                        tile.append(image)
                        labels = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, hexpand=True)
                        ssid_label = Gtk.Label(label=ssid or "Hidden Network", xalign=0)
                        ssid_label.set_ellipsize(Pango.EllipsizeMode.END)
                        ssid_label.set_max_width_chars(32)
                        ssid_label.set_tooltip_text(ssid or "Hidden Network")
                        labels.append(ssid_label)
                        mhz = freq.split()[0] if freq.split() else ""
                        band = ("6 GHz" if int(mhz) >= 5925 else "5 GHz" if int(mhz) >= 4900 else "2.4 GHz" if int(mhz) >= 2400 else freq) if mhz.isdigit() else freq
                        detail = Gtk.Label(label=" · ".join(filter(None, (band, "Open" if security in ("", "--") else security))), xalign=0, wrap=True)
                        detail.add_css_class("muted")
                        labels.append(detail)
                        tile.append(labels)
                        status = Gtk.Label(label=("Connected · " if active_group else "") + (signal + "%" if signal.isdigit() else "Unknown"), xalign=1)
                        status.add_css_class("service-active" if active_group else "muted")
                        tile.append(status)
                        if active_group:
                            button = Gtk.Button()
                            button.add_css_class("detail-chevron")
                            chevron = navigation_chevron()
                            button.set_child(chevron)
                            button.set_tooltip_text("Connection Details")
                            button.connect("clicked", lambda widget, a=ssid, b=freq, c=signal, d=security: show_details(widget, a, b, c, d))
                            tile.append(button)
                        if ssid:
                            action_button = Gtk.Button(label="Disconnect" if active_group else "Connect")
                            action_button.set_valign(Gtk.Align.CENTER)
                            action_button.set_sensitive(not airplane_active())
                            def confirm_action(widget, name=ssid, disconnect=active_group):
                                if not disconnect:
                                    connect_new(name)
                                    return
                                dialog = Gtk.Window(title="Wi-Fi Connection", transient_for=content.get_root(), modal=True, decorated=False, default_width=360)
                                dialog.add_css_class("violet-settings")
                                panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
                                panel.add_css_class("detail-shell")
                                heading = Gtk.Label(label="Disconnect Wi-Fi?" if disconnect else "Connect to Wi-Fi?", xalign=0)
                                heading.add_css_class("detail-heading")
                                panel.append(heading)
                                panel.append(Gtk.Label(label=name, xalign=0, wrap=True))
                                note = Gtk.Label(label="This may interrupt active network sessions." if disconnect else "Uses an existing saved connection profile.", xalign=0, wrap=True)
                                note.add_css_class("muted")
                                panel.append(note)
                                actions = Gtk.Box(spacing=8, homogeneous=True)
                                cancel = Gtk.Button(label="Cancel")
                                proceed = Gtk.Button(label="Disconnect" if disconnect else "Connect")
                                cancel.connect("clicked", lambda *_: dialog.close())
                                def apply(*_):
                                    dialog.close()
                                    load(action=(name, disconnect))
                                proceed.connect("clicked", apply)
                                actions.append(cancel)
                                actions.append(proceed)
                                panel.append(actions)
                                dialog.set_child(panel)
                                keys = Gtk.EventControllerKey()
                                def key_pressed(controller, keyval, keycode, state):
                                    if keyval == Gdk.KEY_Escape:
                                        dialog.close()
                                        return True
                                    return False
                                keys.connect("key-pressed", key_pressed)
                                dialog.add_controller(keys)
                                dialog.set_focus(cancel)
                                dialog.present()
                            action_button.connect("clicked", confirm_action)
                            tile.append(action_button)
                        wifi_body.append(tile)
                for key, body in sections.items():
                    while body.get_first_child():
                        body.remove(body.get_first_child())
                    records = data.get(key, []) if data is not None else []
                    if not records:
                        body.append(Gtk.Label(label="Unavailable" if data is None else "No Entries", xalign=0))
                    for name, kind, state, extra in records:
                        tile = Gtk.Box(spacing=12)
                        tile.add_css_class("service-tile")
                        kind_label = {"wifi": "Wi-Fi", "802-11-wireless": "Wi-Fi", "ethernet": "Ethernet", "802-3-ethernet": "Ethernet", "loopback": "Loopback", "vpn": "VPN", "wireguard": "WireGuard"}.get(kind, kind.title())
                        icon = Gtk.Image.new_from_icon_name("network-wireless-symbolic" if kind_label == "Wi-Fi" else "network-workgroup-symbolic" if kind == "loopback" else "network-wired-symbolic")
                        icon.set_pixel_size(18)
                        tile.append(icon)
                        labels = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
                        labels.set_hexpand(True)
                        active = state.startswith("connected") if key == "devices" else state not in ("", "--")
                        if key == "devices":
                            primary = extra if kind_label == "Wi-Fi" and active and extra not in ("", "--") else kind_label
                            secondary = name
                            if active:
                                status_text = "Active" if kind == "loopback" else "Connected"
                            else:
                                status_text = state.replace("-", " ").title()
                            if state == "connected (externally)" and kind != "loopback":
                                status_text = "External"
                            tooltip = state.title()
                        else:
                            primary = "Loopback" if kind == "loopback" and name == "lo" else name
                            secondary = kind_label + " · " + ("Auto Connect" if extra == "yes" else "Manual")
                            if kind == "loopback":
                                secondary = name + " · System Interface"
                            status_text = "Active" if active else "Inactive"
                            tooltip = ("Active on " + state) if active else "Saved connection is not active"
                        labels.append(Gtk.Label(label=primary, xalign=0, wrap=True))
                        detail = Gtk.Label(label=secondary, xalign=0, wrap=True)
                        detail.add_css_class("muted")
                        labels.append(detail)
                        tile.append(labels)
                        status_box = Gtk.Box(spacing=6)
                        status_box.set_valign(Gtk.Align.CENTER)
                        dot = Gtk.Label(label="●")
                        dot.add_css_class("service-active" if active else "muted")
                        status_box.append(dot)
                        status = Gtk.Label(label=status_text, xalign=1, wrap=False)
                        status.add_css_class("service-active" if active else "muted")
                        status_box.append(status)
                        status_box.set_tooltip_text(tooltip)
                        tile.append(status_box)
                        if key == 'profiles' and kind == '802-11-wireless':
                            matches = [p for p in data.get('saved_wifi', []) if p[1] == name and p[3] == state]
                            if len(matches) == 1:
                                manage = Gtk.Button()
                                manage.add_css_class('detail-chevron')
                                manage.set_child(navigation_chevron())
                                manage.set_tooltip_text('Manage Network Profile')
                                manage.connect('clicked', lambda _, p=matches[0]: show_profile(p))
                                tile.append(manage)
                        body.append(tile)
                return False
            GLib.idle_add(done)
        threading.Thread(target=worker, daemon=True).start()
    def radio_changed(widget, state):
        load(desired=state)
        return True
    toggle_handler = toggle.connect("state-set", radio_changed)
    refresh.connect("clicked", load)
    content.connect("map", load)
