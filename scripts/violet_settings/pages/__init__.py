from gi.repository import Gtk

def build_page(name, description):
    scroll = Gtk.ScrolledWindow()
    scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
    content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
    content.add_css_class("content")
    heading = Gtk.Label(label=name, xalign=0)
    heading.add_css_class("heading")
    header = Gtk.Box(spacing=12)
    heading.set_hexpand(True)
    header.append(heading)
    content.append(header)
    subtitle = Gtk.Label(label=description, xalign=0, wrap=True)
    subtitle.add_css_class("muted")
    content.append(subtitle)
    if name == "Network":
        from .network import populate
        populate(content, header)
        scroll.set_child(content)
        return scroll
    if name == "Overview":
        from .overview import populate
        populate(content, header)
        scroll.set_child(content)
        return scroll
    section = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
    section.add_css_class("section")
    section.append(Gtk.Label(label="Navigation Preview", xalign=0))
    note = Gtk.Label(label="Configuration controls are not available in this preview.", xalign=0, wrap=True)
    note.add_css_class("muted")
    section.append(note)
    content.append(section)
    scroll.set_child(content)
    return scroll
