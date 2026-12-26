"""Network settings inventory page."""
import threading
from gi.repository import Gtk, GLib
from ..backends.network import snapshot

def populate(content, header):
    refresh = Gtk.Button(label="Refresh")
    header.append(refresh)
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
    def load(*_):
        nonlocal busy
        if busy or not content.get_mapped():
            return
        busy = True
        refresh.set_sensitive(False)
        def worker():
            try:
                data = snapshot()
            except Exception:
                data = None
            def done():
                nonlocal busy
                busy = False
                refresh.set_sensitive(True)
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
                        body.append(tile)
                return False
            GLib.idle_add(done)
        threading.Thread(target=worker, daemon=True).start()
    refresh.connect("clicked", load)
    content.connect("map", load)
