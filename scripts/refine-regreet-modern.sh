#!/usr/bin/env bash
set -euo pipefail
work=$(realpath "${1:?Pass existing ReGreet source directory}")
[[ "$work" == "$HOME"/.oxy7-regreet.*/ReGreet-0.5.0 ]]
cd "$work"
python3 - <<'PY'
from pathlib import Path
import re
p=Path("src/gui/templates.rs")
s=p.read_text()
assert 'gtk::Image {' in s and 'set_pixel_size: 40,' in s
mapping={"message_label":(0,1,3,1),"usernames_box":(0,3,2,1),"username_entry":(0,3,2,1),"session_label":(0,4,3,1),"sessions_box":(0,5,2,1),"session_entry":(0,5,2,1),"input_label":(0,4,3,1),"secret_entry":(0,5,3,1),"visible_entry":(0,5,3,1),"user_toggle":(2,3,1,1),"sess_toggle":(2,5,1,1)}
for name,coords in mapping.items():
    pattern=r'(\#\[name = "'+name+r'"\]\s*(?:\#\[template\]\s*)?attach)\[[^\]]+\]'
    s,n=re.subn(pattern,lambda m:m[1]+'['+', '.join(map(str,coords))+']',s)
    assert n==1,name
s,n=re.subn(r'attach\[[^\]]+\]( = &EntryLabel \{\s*set_label: "User:",)',r'attach[0, 2, 3, 1]\1',s)
assert n==1
s,n=re.subn(r'attach\[[^\]]+\]( = &gtk::Box \{\s*set_halign: gtk::Align::Fill,)',r'attach[0, 6, 3, 1]\1',s)
assert n==1
s=s.replace('set_width_request: 70,','set_width_request: 0,').replace('set_height_request: 32,','set_height_request: 18,').replace('set_label: "User:",','set_label: "User",').replace('set_label: "Session:",','set_label: "Desktop session",')
s=s.replace('set_label: "OXY7 · Violet Edition"','set_label: "OXY7 · Violet Edition", add_css_class: "oxy7-brand"')
s=s.replace('set_icon_name: "document-edit-symbolic",','set_icon_name: "document-edit-symbolic",\n                        add_css_class: "oxy7-edit",')
s=s.replace('add_css_class: "destructive-action",','add_css_class: "destructive-action",\n            add_css_class: "oxy7-power",')
p.with_suffix(".rs.v2").write_text(p.read_text())
p.write_text(s)
PY
cargo build --frozen --release --all-features -j 2
echo REGREET_MODERN_BUILD=PASS
