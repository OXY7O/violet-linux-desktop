#!/usr/bin/env python3
import gi
import subprocess
from pathlib import Path
gi.require_version("Gtk", "4.0")
gi.require_version("Gtk4LayerShell", "1.0")
gi.require_version("NM", "1.0")
from gi.repository import Gtk, Gdk, Gtk4LayerShell as Layer, NM, GLib

def command(*args):
    try:
        return subprocess.check_output(args, text=True, timeout=2, stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.SubprocessError):
        return ""

class Panel(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="org.oxy7.QuickSettingsPreview")
    def do_activate(self):
        if self.get_active_window():
            self.get_active_window().close()
            return
        if not Layer.is_supported():
            print('LAYER_SHELL_UNAVAILABLE', flush=True)
            self.quit()
            return
        win = Gtk.ApplicationWindow(application=self)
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
        win.set_child(box)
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
        close.connect("clicked", lambda *_: win.close())
        header.append(close)
        box.append(header)
        nm = NM.Client.new(None)
        grid = Gtk.Grid(column_spacing=8, row_spacing=8, column_homogeneous=True)
        box.append(grid)
        labels = {}
        for i, (name, icon) in enumerate([("Wi-Fi","network-wireless-symbolic"),("Bluetooth","bluetooth-symbolic"),("Ethernet","network-wired-symbolic"),("Battery","battery-full-symbolic")]):
            tile = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
            tile.add_css_class("tile")
            image = Gtk.Image.new_from_icon_name(icon)
            image.set_pixel_size(18)
            image.set_halign(Gtk.Align.START)
            tile.append(image)
            tile.append(Gtk.Label(label=name, xalign=0))
            status = Gtk.Label(label="Checking…", xalign=0)
            status.add_css_class("muted")
            tile.append(status)
            grid.attach(tile,i%2,i//2,1,1)
            labels[name]=(tile,status)
        bars={}
        for name, icon in [("Volume","audio-volume-high-symbolic"),("Brightness","display-brightness-symbolic")]:
            row=Gtk.Box(spacing=10)
            row.append(Gtk.Image.new_from_icon_name(icon))
            bar=Gtk.ProgressBar(hexpand=True, valign=Gtk.Align.CENTER)
            row.append(bar)
            label=Gtk.Label(label="—")
            label.set_width_chars(5)
            row.append(label)
            box.append(row)
            bars[name]=(bar,label)
        footer=Gtk.Label(label="Read-Only Preview", xalign=0)
        footer.add_css_class("muted")
        box.append(footer)
        def refresh():
            devices=nm.get_devices()
            for name, typ in [("Wi-Fi",NM.DeviceType.WIFI),("Ethernet",NM.DeviceType.ETHERNET)]:
                matching=[d for d in devices if d.get_device_type()==typ]
                active=any(d.get_state()==NM.DeviceState.ACTIVATED for d in matching)
                status="Connected" if active else ("Disabled" if name=="Wi-Fi" and not nm.wireless_get_enabled() else "Disconnected" if matching else "Unavailable")
                tile,label=labels[name]
                label.set_text(status)
                (tile.add_css_class if active else tile.remove_css_class)("active")
            bt=command("bluetoothctl","show")
            labels["Bluetooth"][1].set_text("Enabled" if "Powered: yes" in bt else "Disabled" if "Powered: no" in bt else "Unavailable")
            bt_tile = labels["Bluetooth"][0]
            (bt_tile.add_css_class if "Powered: yes" in bt else bt_tile.remove_css_class)("active")
            batteries=list(Path("/sys/class/power_supply").glob("BAT*/capacity"))
            try:
                battery=str(batteries[0].read_text().strip())+"%" if batteries else "Unavailable"
            except OSError:
                battery="Unavailable"
            labels["Battery"][1].set_text(battery)
            volume=command("wpctl","get-volume","@DEFAULT_AUDIO_SINK@")
            try:
                v=float(volume.split()[1])
                bars["Volume"][0].set_fraction(max(0,min(1,v)))
                bars["Volume"][1].set_text("Muted" if "[MUTED]" in volume else f"{v:.0%}")
            except (ValueError,IndexError):
                bars["Volume"][1].set_text("—")
            try:
                v=int(command("brightnessctl","-d","intel_backlight","get"))/int(command("brightnessctl","-d","intel_backlight","max"))
                bars["Brightness"][0].set_fraction(max(0,min(1,v)))
                bars["Brightness"][1].set_text(f"{v:.0%}")
            except (ValueError,ZeroDivisionError):
                bars["Brightness"][1].set_text("—")
            return True
        refresh()
        timer=GLib.timeout_add_seconds(3,refresh)
        win.connect("close-request",lambda *_: (GLib.source_remove(timer),False)[1])
        keys=Gtk.EventControllerKey()
        def key(_,keyval,*args):
            if keyval==Gdk.KEY_Escape:
                win.close()
                return True
            return False
        keys.connect("key-pressed",key)
        win.add_controller(keys)
        win.present()

Panel().run(None)
