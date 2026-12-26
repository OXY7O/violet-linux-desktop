#!/usr/bin/env python3
import gi
import subprocess
import threading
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
        stack.set_transition_type(Gtk.StackTransitionType.NONE)
        stack.add_named(box, "overview")
        win.set_child(stack)
        detail = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        detail.add_css_class("panel")
        stack.add_named(detail, "details")
        detail_header = Gtk.Box(spacing=8)
        back = Gtk.Button.new_from_icon_name("go-previous-symbolic")
        back.add_css_class("panel-close")
        back.set_tooltip_text("Back")
        back.connect("clicked", lambda *_: stack.set_visible_child_name("overview"))
        detail_header.append(back)
        detail_title = Gtk.Label(xalign=0, hexpand=True)
        detail_title.add_css_class("heading")
        detail_header.append(detail_title)
        detail_close = Gtk.Button.new_from_icon_name("window-close-symbolic")
        detail_close.add_css_class("panel-close")
        detail_close.connect("clicked", lambda *_: win.hide())
        detail_header.append(detail_close)
        detail.append(detail_header)
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.set_min_content_height(220)
        scroll.set_max_content_height(280)
        scroll.set_propagate_natural_height(True)
        detail.append(scroll)
        detail_body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        scroll.set_child(detail_body)
        detail_generation = 0
        def clear_details():
            while detail_body.get_first_child():
                detail_body.remove(detail_body.get_first_child())
        def section(text):
            label = Gtk.Label(label=text, xalign=0)
            label.add_css_class("muted")
            detail_body.append(label)
        def card(title, subtitle, icon, active=False):
            row = Gtk.Box(spacing=10)
            row.add_css_class("tile")
            if active:
                row.add_css_class("active")
            image = Gtk.Image.new_from_icon_name(icon)
            image.set_pixel_size(18)
            row.append(image)
            content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
            content.set_hexpand(True)
            label = Gtk.Label(label=title, xalign=0, wrap=True)
            content.append(label)
            label = Gtk.Label(label=subtitle, xalign=0, wrap=True)
            label.add_css_class("muted")
            content.append(label)
            row.append(content)
            detail_body.append(row)
        def open_details(_, name):
            nonlocal detail_generation
            detail_generation += 1
            generation = detail_generation
            detail_title.set_text(name)
            clear_details()
            section("Checking…")
            stack.set_visible_child_name("details")
            def finish(groups):
                if generation != detail_generation or stack.get_visible_child_name() != "details":
                    return False
                clear_details()
                for heading, rows in groups:
                    section(heading)
                    for row in rows:
                        card(*row)
                return False
            def worker():
                groups = []
                if name == "Wi-Fi":
                    output = command("nmcli", "-t", "--escape", "yes", "-f", "IN-USE,SSID,SIGNAL,SECURITY", "device", "wifi", "list", "--rescan", "no")
                    connected, available = [], []
                    for line in output.splitlines():
                        fields, field, escaped = [], "", False
                        for char in line:
                            if escaped:
                                field += char
                                escaped = False
                            elif char == "\\":
                                escaped = True
                            elif char == ":":
                                fields.append(field)
                                field = ""
                            else:
                                field += char
                        fields.append(field)
                        if len(fields) != 4:
                            continue
                        active, ssid, signal, security = fields
                        row = (ssid or "Hidden network", f"{signal}% · {security or 'Open'}", "network-wireless-symbolic", active == "*")
                        (connected if active == "*" else available).append(row)
                    groups = [("Connected network", connected or [("Not connected", "No active Wi-Fi network", "network-wireless-symbolic")]), ("Available networks", available or [("No other networks", "Cached scan results only", "network-wireless-symbolic")])]
                elif name == "Bluetooth":
                    adapter = command("bluetoothctl", "show")
                    powered = "Powered: yes" in adapter
                    devices = command("bluetoothctl", "devices", "Paired")
                    rows = []
                    for line in devices.splitlines():
                        parts = line.split(maxsplit=2)
                        if len(parts) == 3 and parts[0] == "Device":
                            rows.append((parts[2], "Paired", "bluetooth-symbolic"))
                    groups = [("Adapter", [("Bluetooth", "Enabled" if powered else "Disabled" if "Powered: no" in adapter else "Unavailable", "bluetooth-symbolic", powered)]), ("Paired devices", rows or [("No paired devices reported", "Discovery is not active", "bluetooth-symbolic")])]
                else:
                    output = command("nmcli", "-t", "-f", "DEVICE,TYPE,STATE", "device", "status")
                    rows = []
                    for line in output.splitlines():
                        fields = line.split(":", 2)
                        if len(fields) == 3 and fields[1] == "ethernet":
                            device, _, state = fields
                            addresses = command("nmcli", "-g", "IP4.ADDRESS,IP6.ADDRESS", "device", "show", device)
                            rows.append((device, state.capitalize() + (" · " + addresses.replace("\n", " · ") if addresses else ""), "network-wired-symbolic", state == "connected"))
                    groups = [("Ethernet interfaces", rows or [("No interface reported", "Connection information unavailable", "network-wired-symbolic")])]
                GLib.idle_add(finish, groups)
            threading.Thread(target=worker, daemon=True).start()
        win.connect("notify::visible", lambda window, *_: stack.set_visible_child_name("overview") if not window.get_visible() else None)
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
            body.append(image)
            body.append(Gtk.Label(label=name, xalign=0))
            status = Gtk.Label(label="Checking…", xalign=0)
            status.add_css_class("muted")
            body.append(status)
            if name != "Battery":
                tile_row = Gtk.Box(spacing=0)
                tile_row.add_css_class("split-tile")
                tile.add_css_class("split-main")
                tile.set_hexpand(True)
                tile_row.append(tile)
                more = Gtk.Button()
                chevron = Gtk.DrawingArea()
                chevron.set_content_width(14)
                chevron.set_content_height(14)
                chevron.set_halign(Gtk.Align.CENTER)
                chevron.set_valign(Gtk.Align.CENTER)
                def draw_chevron(area, cr, width, height):
                    color = area.get_style_context().get_color()
                    cr.set_source_rgba(color.red, color.green, color.blue, color.alpha)
                    cr.set_line_width(1.7)
                    cr.set_line_cap(1)
                    cr.set_line_join(1)
                    cr.move_to(width / 2 - 2, height / 2 - 4)
                    cr.line_to(width / 2 + 2, height / 2)
                    cr.line_to(width / 2 - 2, height / 2 + 4)
                    cr.stroke()
                chevron.set_draw_func(draw_chevron)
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
                footer.set_text("Audio & Brightness Controls")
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
            row.append(label)
            box.append(row)
            bars[name]=(bar,label)
            handlers[name]=bar.connect("value-changed",changed,name)
        footer=Gtk.Label(label="Audio & Brightness Controls", xalign=0)
        footer.add_css_class("muted")
        box.append(footer)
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
                footer.set_text("Audio & Brightness Controls" if ok else "Audio Update Failed")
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
                footer.set_text("Audio & Brightness Controls" if ok and radio[name] == target else f"{name} Update Failed")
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
            batteries=list(Path("/sys/class/power_supply").glob("BAT*/capacity"))
            try:
                battery=str(batteries[0].read_text().strip())+"%" if batteries else "Unavailable"
            except OSError:
                battery="Unavailable"
            labels["Battery"][1].set_text(battery)
            refresh_audio()
            try:
                v=int(command("brightnessctl","-d","intel_backlight","get"))/int(command("brightnessctl","-d","intel_backlight","max"))
                sync("Brightness",max(0,min(1,v)))
            except (ValueError,ZeroDivisionError):
                bars["Brightness"][1].set_text("—")
                bars["Brightness"][0].set_sensitive(False)
            return True
        refresh()
        timer=GLib.timeout_add_seconds(3,refresh)
        def cleanup(*_):
            GLib.source_remove(timer)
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
