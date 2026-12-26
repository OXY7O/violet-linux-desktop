"""System overview page."""
import threading
from gi.repository import Gtk, GLib
from ..backends.system import snapshot

def populate(content):
    sections = (
        ("Device", (("Model", "device"), ("Operating System", "os"), ("Kernel", "kernel"), ("Desktop Session", "session"))),
        ("Hardware & Resources", (("Processor", "cpu"), ("Logical CPUs", "threads"), ("Uptime", "uptime"))),
    )
    values = {}
    refresh = Gtk.Button(label="Refresh")
    refresh.set_halign(Gtk.Align.END)
    content.append(refresh)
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
    def load(*_):
        refresh.set_sensitive(False)
        def worker():
            try:
                data = snapshot()
            except (OSError, ValueError):
                data = {}
            def done():
                for key, widget in values.items():
                    widget.set_text(data.get(key, "Unavailable"))
                for key, (bar, value, detail) in bars.items():
                    fraction = data.get(key)
                    bar.set_fraction(fraction if fraction is not None else 0)
                    value.set_text("Unavailable" if fraction is None else f"{fraction:.0%}" + (f"  ·  {data[detail]}" if detail and detail in data else ""))
                refresh.set_sensitive(True)
                return False
            GLib.idle_add(done)
        threading.Thread(target=worker, daemon=True).start()
    refresh.connect("clicked", load)
    load()
