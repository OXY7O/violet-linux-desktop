#!/usr/bin/env bash
set -euo pipefail
work=$(realpath "${1:?Pass existing ReGreet source directory}")
[[ "$work" == "$HOME"/.oxy7-regreet.*/ReGreet-0.5.0 ]]
cd "$work"
python3 - <<'PY'
from pathlib import Path
p=Path("src/gui/templates.rs")
s=p.read_text()
def change(a,b,n=1):
    global s
    assert s.count(a)==n, a
    s=s.replace(a,b)
change('set_icon_name: "document-edit-symbolic",','set_icon_name: "input-keyboard-symbolic",\n                        set_hexpand: false,\n                        set_halign: gtk::Align::End,',2)
# Keep the input column expandable and the toggle column compact.
change('attach[0, 3, 2, 1] = &gtk::ComboBoxText { set_hexpand: true }','attach[0, 3, 2, 1] = &gtk::ComboBoxText { set_hexpand: true }')
for label,icon,extra in [('Reboot','system-reboot-symbolic',''),('Power Off','system-shutdown-symbolic','add_css_class: "oxy7-shutdown",')]:
    change('EndButton { set_label: "'+label+'" }','''EndButton {
                        set_tooltip_text: Some("'''+label+'''"),
                        '''+extra+'''
                        #[wrap(Some)]
                        set_child = &gtk::Box {
                            set_spacing: 6,
                            gtk::Image { set_icon_name: Some("'''+icon+'''"), set_pixel_size: 16 },
                            gtk::Label { set_label: "'''+label+'''" },
                        },
                    }''')
p.with_suffix(".rs.v3").write_text(p.read_text())
p.write_text(s)
PY
cargo build --frozen --release --all-features -j 2
echo REGREET_CONTROLS_BUILD=PASS
