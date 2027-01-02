from gi.repository import Gtk, GLib
from .navigation import PAGES, build_navigation
from .pages import build_page

class SettingsWindow(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="Violet System Settings")
        self.set_default_size(850, 620)
        # Advertise the supported minimum to GTK and the Wayland compositor.
        self.set_size_request(640, 480)
        self.add_css_class("violet-settings")
        header = Gtk.HeaderBar()
        self.set_titlebar(header)
        root = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        self.set_child(root)
        sidebar, self.navigation = build_navigation()
        root.append(sidebar)
        self.sidebar = sidebar
        self.compact = False
        self.stack_width = 0
        self.stack = Gtk.Stack()
        self.stack.set_hexpand(True)
        self.stack.set_hhomogeneous(False)
        self.stack.set_vexpand(True)
        root.append(self.stack)
        self.navigation.connect("row-selected", self.select_page)
        self.navigation.select_row(self.navigation.get_row_at_index(0))
        self.add_tick_callback(self.update_layout)

    def update_layout(self, *_):
        width = self.get_width()
        if width <= 0:
            return True
        compact = width < 900
        if compact != self.compact:
            self.compact = compact
            box = self.navigation.get_parent()
            search = box.get_first_child()
            if compact:
                search.set_text("")
            search.set_visible(not compact)
            row = self.navigation.get_first_child()
            while row is not None:
                line = row.get_child()
                label = line.get_last_child()
                row.set_tooltip_text(label.get_text())
                label.set_visible(not compact)
                line.set_halign(Gtk.Align.CENTER if compact else Gtk.Align.FILL)
                row = row.get_next_sibling()
            self.sidebar.set_size_request(52 if compact else 210, -1)
            if compact:
                self.add_css_class("compact-layout")
            else:
                self.remove_css_class("compact-layout")
        return True

    def select_page(self, _list, row):
        if row is not None:
            name, _, description = PAGES[row.get_index()]
            if self.stack.get_child_by_name(name) is None:
                self.stack.add_named(build_page(name, description), name)
            self.stack.set_visible_child_name(name)
