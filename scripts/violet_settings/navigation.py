from gi.repository import Gtk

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

def build_navigation():
    sidebar = Gtk.ScrolledWindow()
    sidebar.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
    sidebar.set_size_request(210, -1)
    sidebar.add_css_class("sidebar")
    navigation = Gtk.ListBox()
    navigation.set_selection_mode(Gtk.SelectionMode.SINGLE)
    sidebar_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
    search = Gtk.SearchEntry()
    search.set_placeholder_text("Search Settings")
    sidebar_box.append(search)
    sidebar_box.append(navigation)
    sidebar.set_child(sidebar_box)
    navigation.set_filter_func(
        lambda row: search.get_text().casefold() in PAGES[row.get_index()][0].casefold()
        or search.get_text().casefold() in PAGES[row.get_index()][2].casefold())
    search.connect("search-changed", lambda *_: navigation.invalidate_filter())
    for name, icon, description in PAGES:
        row = Gtk.ListBoxRow()
        line = Gtk.Box(spacing=10)
        image = Gtk.Image.new_from_icon_name(icon)
        image.set_pixel_size(16)
        line.append(image)
        line.append(Gtk.Label(label=name, xalign=0))
        row.set_child(line)
        navigation.append(row)
    return sidebar, navigation
