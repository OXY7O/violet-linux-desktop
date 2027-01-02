"""System overview page."""
import threading
from gi.repository import Gtk, GLib
from ..backends.system import snapshot, service_health, SERVICES
from ..backends.hardware import summary as hardware_summary

def populate(content, header):
    sections = (
        ("Device", (("Model", "device"), ("Operating System", "os"), ("Kernel", "kernel"), ("Desktop Session", "session"))),
        ("Hardware Information", (("Processor", "cpu"), ("Logical CPUs", "threads"), ("Uptime", "uptime"))),
    )
    values = {}
    refresh = Gtk.Button(label="Refresh")
    refresh.set_halign(Gtk.Align.END)
    refresh.set_valign(Gtk.Align.CENTER)
    header.append(refresh)
    for title, fields in sections:
        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        card.add_css_class("section")
        heading = Gtk.Label(label=title, xalign=0)
        heading.add_css_class("section-title")
        card.append(heading)
        for label, key in fields:
            row = Gtk.Box(spacing=16)
            row.append(Gtk.Label(label=label, xalign=0))
            value = Gtk.Label(label="Loading…", xalign=1, wrap=True, selectable=True)
            value.set_hexpand(True)
            value.add_css_class("muted")
            row.append(value)
            values[key] = value
            card.append(row)
        content.append(card)
    resource = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
    resource.add_css_class("section")
    title = Gtk.Label(label="Resource Utilization", xalign=0)
    title.add_css_class("section-title")
    resource.append(title)
    bars = {}
    for label, key, detail in (("CPU", "cpu_usage", None), ("Memory", "memory_usage", "memory"), ("Root Storage", "storage_usage", "storage")):
        row = Gtk.Box(spacing=12)
        row.append(Gtk.Label(label=label, xalign=0))
        value = Gtk.Label(label="Loading…", xalign=1)
        value.set_hexpand(True)
        value.add_css_class("muted")
        row.append(value)
        resource.append(row)
        bar = Gtk.ProgressBar()
        resource.append(bar)
        bars[key] = (bar, value, detail)
    content.append(resource)
    services = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
    services.add_css_class("section")
    title = Gtk.Label(label="System Services", xalign=0)
    title.add_css_class("section-title")
    service_header = Gtk.Box(spacing=12)
    title.set_hexpand(True)
    service_header.append(title)
    summary = Gtk.Label(label="Loading…", xalign=1)
    summary.add_css_class("muted")
    service_header.append(summary)
    services.append(service_header)
    service_labels = {}
    grid = Gtk.FlowBox()
    grid.set_selection_mode(Gtk.SelectionMode.NONE)
    grid.set_homogeneous(True)
    grid.set_min_children_per_line(1)
    grid.set_max_children_per_line(3)
    grid.set_column_spacing(10)
    grid.set_row_spacing(10)
    icons = ("network-wired-symbolic", "bluetooth-symbolic", "audio-volume-high-symbolic",
             "battery-symbolic", "system-run-symbolic", "preferences-system-notifications-symbolic",
             "alarm-symbolic", "weather-clear-symbolic", "view-list-symbolic")
    for (name, _, _), icon in zip(SERVICES, icons):
        tile = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        tile.add_css_class("service-tile")
        tile.set_size_request(160, -1)
        row = Gtk.Box(spacing=10)
        image = Gtk.Image.new_from_icon_name(icon)
        image.set_pixel_size(18)
        row.append(image)
        label = Gtk.Label(label=name, xalign=0, wrap=True)
        label.set_hexpand(True)
        row.append(label)
        tile.append(row)
        value = Gtk.Label(label="●  Loading…", xalign=0)
        value.add_css_class("service-status")
        value.add_css_class("muted")
        tile.append(value)
        grid.append(tile)
        service_labels[name] = value
    services.append(grid)
    content.append(services)
    hardware = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
    hardware.add_css_class("section")
    title = Gtk.Label(label="Hardware & Connectivity", xalign=0)
    title.add_css_class("section-title")
    hardware.append(title)
    hardware_grid = Gtk.FlowBox()
    hardware_grid.set_selection_mode(Gtk.SelectionMode.NONE)
    hardware_grid.set_homogeneous(True)
    hardware_grid.set_min_children_per_line(1)
    hardware_grid.set_max_children_per_line(3)
    hardware_grid.set_column_spacing(10)
    hardware_grid.set_row_spacing(10)
    hardware_labels = {}
    for key, name, icon in (
        ("wifi", "Wi-Fi", "network-wireless-symbolic"),
        ("ethernet", "Ethernet", "network-wired-symbolic"),
        ("bluetooth", "Bluetooth", "bluetooth-symbolic"),
        ("battery", "Battery", "battery-symbolic"),
        ("graphics", "Graphics", "video-display-symbolic"),
        ("usb", "USB Devices", "drive-removable-media-symbolic"),
    ):
        tile = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        tile.add_css_class("service-tile")
        tile.set_size_request(160, -1)
        row = Gtk.Box(spacing=10)
        image = Gtk.Image.new_from_icon_name(icon)
        image.set_pixel_size(18)
        row.append(image)
        row.append(Gtk.Label(label=name, xalign=0))
        tile.append(row)
        value = Gtk.Label(label="Loading…", xalign=0, wrap=True)
        detail = Gtk.Label(label="", xalign=0, wrap=True)
        detail.add_css_class("muted")
        tile.append(value)
        tile.append(detail)
        hardware_grid.append(tile)
        hardware_labels[key] = (value, detail)
    hardware.append(hardware_grid)
    content.append(hardware)
    busy = False
    timer = 0
    def load(*_):
        nonlocal busy
        if busy or not content.get_mapped():
            return
        busy = True
        refresh.set_sensitive(False)
        def worker():
            try:
                data = snapshot()
            except (OSError, ValueError, IndexError):
                data = {}
            health = service_health()
            try:
                devices = hardware_summary()
            except (OSError, ValueError, RuntimeError):
                devices = {}
            def done():
                nonlocal busy
                busy = False
                for key, widget in values.items():
                    widget.set_text(data.get(key, "Unavailable"))
                for key, (bar, value, detail) in bars.items():
                    fraction = data.get(key)
                    bar.set_fraction(fraction if fraction is not None else 0)
                    value.set_text("Unavailable" if fraction is None else f"{fraction:.0%}" + (f"  ·  {data[detail]}" if detail and detail in data else ""))
                for name, widget in service_labels.items():
                    status = health.get(name, "Unavailable")
                    widget.set_text("●  " + status)
                    for cls in ("service-active", "service-failed", "muted"):
                        widget.remove_css_class(cls)
                    widget.add_css_class("service-active" if status == "Active" else "service-failed" if status == "Failed" else "muted")
                active = sum(health.get(name) == "Active" for name in service_labels)
                summary.set_text(f"{active}/{len(service_labels)} Active")
                for cls in ("service-active", "service-failed", "muted"):
                    summary.remove_css_class(cls)
                summary.add_css_class("service-active" if active == len(service_labels) else "service-failed" if "Failed" in health.values() else "muted")
                for key, (value, detail) in hardware_labels.items():
                    status, description = devices.get(key, ("Unavailable", ""))
                    value.set_text(status)
                    detail.set_text(description)
                    value.remove_css_class("service-active")
                    value.remove_css_class("muted")
                    if status == "Link Up":
                        value.add_css_class("service-active")
                    elif status in ("Link Down", "Not Detected", "Unavailable"):
                        value.add_css_class("muted")
                refresh.set_sensitive(True)
                return False
            GLib.idle_add(done)
        threading.Thread(target=worker, daemon=True).start()
    refresh.connect("clicked", load)
    def tick():
        load()
        return True
    def mapped(*_):
        nonlocal timer
        load()
        if not timer:
            timer = GLib.timeout_add_seconds(3, tick)
    def unmapped(*_):
        nonlocal timer
        if timer:
            GLib.source_remove(timer)
            timer = 0
    content.connect("map", mapped)
    content.connect("unmap", unmapped)
