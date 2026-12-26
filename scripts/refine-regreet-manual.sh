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
    assert s.count(a)==n,a
    s=s.replace(a,b)
change('set_icon_name: "view-more-symbolic",','set_label: "Enter Manually",',2)
change('set_width_request: 32,','set_width_request: 0,',2)
change('attach[2, 3, 1, 1] = &gtk::ToggleButton','attach[2, 2, 1, 1] = &gtk::ToggleButton')
change('attach[2, 5, 1, 1] = &gtk::ToggleButton','attach[2, 4, 1, 1] = &gtk::ToggleButton')
for row in (3,5):
    change(f'attach[0, {row}, 2, 1]',f'attach[0, {row}, 3, 1]',2)
for row in (2,4):
    change(f'attach[0, {row}, 3, 1] = &EntryLabel',f'attach[0, {row}, 2, 1] = &EntryLabel',1 if row==2 else 2)
p.with_suffix(".rs.v5").write_text(p.read_text())
p.write_text(s)
PY
cargo build --frozen --release --all-features -j 2
echo REGREET_MANUAL_BUILD=PASS
