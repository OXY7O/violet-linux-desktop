#!/usr/bin/env bash
set -euo pipefail
repo=$(cd "$(dirname "$0")/.." && pwd)
work=$(realpath "${1:?Pass existing ReGreet source directory}")
[[ "$work" == "$HOME"/.oxy7-regreet.*/ReGreet-0.5.0 ]]
test -f "$work/Cargo.lock"
cd "$work"
python3 - "$repo" <<'PY'
from pathlib import Path
import sys, re
p=Path("src/gui/templates.rs")
s=p.read_text()
a=s.index("gtk::Picture {",s.index("attach[0, 0, 3, 1]"))
b=s.index("gtk::Label { set_label:",a)
s=s[:a]+'''gtk::Image {
                            set_from_file: Some("'''+str(Path(sys.argv[1])/"assets/branding/oxy7-symbol.svg")+'''"),
                            set_pixel_size: 40,
                            set_halign: gtk::Align::Center,
                            set_valign: gtk::Align::Center,
                        },
                        '''+s[b:]
s=s.replace('set_label: "OXY7 — VIOLET EDITION"','set_label: "OXY7 · Violet Edition"')
s=s.replace('set_width_request: 340,','set_width_request: 320,')
s=s.replace('set_height_request: 45,','set_height_request: 32,')
s=s.replace('set_margin_bottom: 4,','set_margin_bottom: 0,')
s=s.replace('set_spacing: 4,','set_spacing: 6,')
s=s.replace('set_halign: gtk::Align::End,\n                        set_spacing: 15,','set_halign: gtk::Align::Fill,\n                        set_spacing: 8,')
s=s.replace('set_label: "Login",','set_label: "Login",\n                            set_hexpand: true,')
p.with_suffix(".rs.v1").write_text(p.read_text())
p.write_text(s)
PY
cargo build --frozen --release --all-features -j 2
echo REGREET_COMPACT_BUILD=PASS
echo "CANDIDATE=$PWD/target/release/regreet"
