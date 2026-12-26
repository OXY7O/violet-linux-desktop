#!/usr/bin/env python3
"""Read-only Violet System Settings navigation preview."""
import sys
import gi
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gdk

PAGES = (
    ("Overview", "computer-symbolic", "System Summary & Health"),
    ("Network", "network-wired-symbolic", "Connectivity & Connections"),
    ("Bluetooth", "bluetooth-symbolic", "Devices & Pairing"),
    ("Display", "video-display-symbolic", "Display Configuration"),
    ("Sound", "audio-volume-high-symbolic", "Input & Output Devices"),
    ("Power", "battery-symbolic", "Battery & Power Management"),
    ("Appearance", "applications-graphics-symbolic", "Theme & Personalization"),
    ("Input Devices", "input-keyboard-symbolic", "Keyboard, Mouse & Touchpad"),
    ("Notifications", "preferences-system-notifications-symbolic", "Notification Preferences"),
    ("Privacy & Security", "changes-prevent-symbolic", "Screen Lock & Permissions"),
    ("Applications", "application-x-executable-symbolic", "Default Apps & Autostart"),
    ("System", "preferences-system-symbolic", "System Configuration"),
    ("About", "help-about-symbolic", "Hardware & Software Information"),
)

CSS = """
window.violet-settings { background: #1c1d25; color: #e5e7eb; font-family: Inter, sans-serif; font-size: 12px; }
.violet-settings headerbar { background: #22232b; color: #e5e7eb; }
.violet-settings .sidebar { background: #22232b; padding: 12px; }
.violet-settings searchentry { background: #292a32; color: #e5e7eb; border: 1px solid #45434f; border-radius: 7px; box-shadow: none; outline: none; }
.violet-settings searchentry:focus-within { border-color: #8066ad; box-shadow: none; outline: none; }
.violet-settings searchentry text { color: #e5e7eb; }
.violet-settings searchentry text placeholder { color: #a9aab5; }
.violet-settings .sidebar entry,
.violet-settings .sidebar searchentry entry {
    background: #292a32;
    color: #e5e7eb;
    border: 1px solid #45434f;
    border-radius: 7px;
    outline: none;
    box-shadow: none;
}
.violet-settings .sidebar entry:focus,
.violet-settings .sidebar entry:focus-within,
.violet-settings .sidebar searchentry entry:focus-within {
    border-color: #8066ad;
    outline: none;
    box-shadow: none;
}


.violet-settings list { background: transparent; color: #e5e7eb; }
.violet-settings row { border-radius: 7px; margin: 2px 0; padding: 9px; }
.violet-settings row:hover { background: #30313b; }
.violet-settings row:selected { background: #392b53; color: #e5e7eb; }
.violet-settings image { color: #ffffff; }
.violet-settings .content { padding: 24px; }
.violet-settings .heading { font-size: 22px; font-weight: 600; }
.violet-settings .muted { color: #a9aab5; }
.violet-settings .section { background: #292a32; border-radius: 8px; padding: 16px; }
"""

class SettingsWindow(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="Violet System Settings")
        self.set_default_size(850, 620)
        self.add_css_class("violet-settings")
        header = Gtk.HeaderBar()
        self.set_titlebar(header)
        root = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        self.set_child(root)
        sidebar = Gtk.ScrolledWindow()
        sidebar.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        sidebar.set_size_request(210, -1)
        sidebar.add_css_class("sidebar")
        root.append(sidebar)
        self.navigation = Gtk.ListBox()
        self.navigation.set_selection_mode(Gtk.SelectionMode.SINGLE)
        sidebar_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        search = Gtk.SearchEntry()
        search.set_placeholder_text("Search Settings")
        sidebar_box.append(search)
        sidebar_box.append(self.navigation)
        sidebar.set_child(sidebar_box)
        self.navigation.set_filter_func(
            lambda row: search.get_text().casefold() in PAGES[row.get_index()][0].casefold()
            or search.get_text().casefold() in PAGES[row.get_index()][2].casefold())
        search.connect("search-changed", lambda *_: self.navigation.invalidate_filter())
        self.stack = Gtk.Stack()
        self.stack.set_hexpand(True)
        self.stack.set_vexpand(True)
        root.append(self.stack)
        for name, icon, description in PAGES:
            row = Gtk.ListBoxRow()
            line = Gtk.Box(spacing=10)
            image = Gtk.Image.new_from_icon_name(icon)
            image.set_pixel_size(16)
            line.append(image)
            line.append(Gtk.Label(label=name, xalign=0))
            row.set_child(line)
            self.navigation.append(row)
            scroll = Gtk.ScrolledWindow()
            scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
            content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
            content.add_css_class("content")
            heading = Gtk.Label(label=name, xalign=0)
            heading.add_css_class("heading")
            content.append(heading)
            subtitle = Gtk.Label(label=description, xalign=0, wrap=True)
            subtitle.add_css_class("muted")
            content.append(subtitle)
            section = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            section.add_css_class("section")
            section.append(Gtk.Label(label="Navigation Preview", xalign=0))
            note = Gtk.Label(label="Configuration controls are not available in this preview.", xalign=0, wrap=True)
            note.add_css_class("muted")
            section.append(note)
            content.append(section)
            scroll.set_child(content)
            self.stack.add_named(scroll, name)
        self.navigation.connect("row-selected", self.select_page)
        self.navigation.select_row(self.navigation.get_row_at_index(0))

    def select_page(self, _list, row):
        if row is not None:
            self.stack.set_visible_child_name(PAGES[row.get_index()][0])

class SettingsApp(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="org.oxy7.VioletSystemSettings")

    def do_activate(self):
        window = self.get_active_window()
        if window is None:
            provider = Gtk.CssProvider()
            provider.load_from_data(CSS.encode())
            Gtk.StyleContext.add_provider_for_display(
                Gdk.Display.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
            window = SettingsWindow(self)
        window.present()

if __name__ == "__main__":
    if not Gtk.init_check() or Gdk.Display.get_default() is None:
        print("DISPLAY_UNAVAILABLE: Launch from the active Wayland session or use preview-system-settings.sh", file=sys.stderr)
        raise SystemExit(1)
    raise SystemExit(SettingsApp().run(None))
