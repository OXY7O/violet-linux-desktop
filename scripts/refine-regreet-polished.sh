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
change('set_pixel_size: 40,','set_pixel_size: 40,\n                            set_margin_bottom: 10,')
change('set_label: "Desktop session",','set_label: "Desktop Session",')
change('set_icon_name: "input-keyboard-symbolic",\n                        set_hexpand: false,\n                        set_halign: gtk::Align::End,','set_icon_name: "view-more-symbolic",\n                        set_hexpand: false,\n                        set_halign: gtk::Align::Fill,\n                        set_width_request: 32,',2)
change('attach[0, 5, 2, 1] = &gtk::ComboBoxText,','attach[0, 5, 2, 1] = &gtk::ComboBoxText { set_hexpand: true, set_halign: gtk::Align::Fill },')
change('attach[0, 3, 2, 1] = &gtk::ComboBoxText { set_hexpand: true }','attach[0, 3, 2, 1] = &gtk::ComboBoxText { set_hexpand: true, set_halign: gtk::Align::Fill }')
change('set_homogeneous: true,\n                    set_spacing: 15,','set_homogeneous: true,\n                    set_spacing: 8,')
p.with_suffix(".rs.v4").write_text(p.read_text())
p.write_text(s)
PY
cargo build --frozen --release --all-features -j 2
echo REGREET_POLISHED_BUILD=PASS
