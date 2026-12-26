#!/usr/bin/env bash
set -euo pipefail
umask 077
repo=$(cd "$(dirname "$0")/.." && pwd)
for cmd in cargo rustc pkg-config python3 curl sha256sum; do command -v "$cmd" >/dev/null || { echo "MISSING=$cmd"; exit 1; }; done
work=$(mktemp -d "$HOME/.oxy7-regreet.XXXXXX")
curl -fL https://github.com/rharish101/ReGreet/archive/0.5.0/ReGreet-0.5.0.tar.gz -o "$work/source.tar.gz"
echo "7e26799dffdede183fc62d12aedbda5fea92d7d9802a180755d8a1d1fd93f2f7  $work/source.tar.gz" | sha256sum -c -
tar -xzf "$work/source.tar.gz" -C "$work"
cd "$work/ReGreet-0.5.0"
python3 - "$repo/assets/branding/oxy7-symbol.svg" <<'PY'
from pathlib import Path
import sys
p=Path("src/gui/templates.rs")
s=p.read_text()
def replace(a,b):
    global s
    assert s.count(a)==1, a
    s=s.replace(a,b)
replace('set_width_request: 500,','set_width_request: 340,')
replace('set_width_request: 100,','set_width_request: 70,')
replace('set_xalign: 1.0,','set_xalign: 0.0,')
replace('set_column_spacing: 15,','set_column_spacing: 10,')
replace('set_row_spacing: 15,','set_row_spacing: 10,')
replace('/// Widget to display messages to the user','''attach[0, 4, 3, 1] = &gtk::Box {
                        set_orientation: gtk::Orientation::Vertical,
                        set_spacing: 4,
                        set_halign: gtk::Align::Center,
                        gtk::Picture {
                            set_filename: Some("/usr/local/share/oxy7/greeter/oxy7-symbol.svg"),
                            set_width_request: 40,
                            set_height_request: 40,
                            set_can_shrink: true,
                        },
                        gtk::Label { set_label: "OXY7 — VIOLET EDITION" },
                    },

                    /// Widget to display messages to the user''')
# Move branding above the existing rows without changing their relative placement.
s=s.replace('attach[0, 4, 3, 1]', 'attach[0, 0, 3, 1]')
# Shift original rows, excluding the newly inserted branding.
start=s.index('/// Widget to display messages to the user')
end=s.index('/// Clock widget')
import re
s=s[:start]+re.sub(r'attach\[(\d+), (\d+),',lambda m:f'attach[{m[1]}, {int(m[2])+1},',s[start:end])+s[end:]
replace('set_filename: Some("/usr/local/share/oxy7/greeter/oxy7-symbol.svg"),','set_filename: Some('+__import__('json').dumps(str(Path(sys.argv[1]).resolve()))+'),')
replace('set_margin_bottom: 15,\n\n                        // Format','set_margin_bottom: 4,\n\n                        // Format')
replace('border-top-right-radius: 0px;\n                    border-top-left-radius: 0px;\n                    border-top-width: 0px;', 'border: none;\n                    background: transparent;\n                    margin-top: 18px;')
p.write_text(s)
PY
cargo fetch --locked
cargo build --frozen --release --all-features -j 2
echo REGREET_VIOLET_BUILD=PASS
echo "CANDIDATE=$PWD/target/release/regreet"
