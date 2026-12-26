import sys
from pathlib import Path
import gi
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gdk
from .window import SettingsWindow

class SettingsApp(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="org.oxy7.VioletSystemSettings")

    def do_activate(self):
        window = self.get_active_window()
        if window is None:
            provider = Gtk.CssProvider()
            provider.load_from_path(str(Path(__file__).parent / "styles" / "settings.css"))
            Gtk.StyleContext.add_provider_for_display(
                Gdk.Display.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
            window = SettingsWindow(self)
        window.present()

def main():
    if not Gtk.init_check() or Gdk.Display.get_default() is None:
        print("DISPLAY_UNAVAILABLE: Launch from the active Wayland session or use preview-system-settings.sh", file=sys.stderr)
        return 1
    return SettingsApp().run(None)
