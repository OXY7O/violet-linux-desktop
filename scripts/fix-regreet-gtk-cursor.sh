#!/usr/bin/env bash
set -euo pipefail
repo=$(cd "$(dirname "$0")/.." && pwd)
work=$(realpath "${1:?ReGreet source directory required}")
[[ "$work" == "$HOME"/.oxy7-regreet.*/ReGreet-0.5.0 ]]
cd "$work"
python3 - <<'PY'
from pathlib import Path
p=Path("src/gui/component.rs")
s=p.read_text()
anchor='    debug!("Setting cursor blink: {}", config.cursor_blink);'
line='    settings.set_gtk_cursor_theme_size(24);'
if line not in s:
    assert s.count(anchor)==1
    p.with_suffix(".rs.v71").write_text(s)
    p.write_text(s.replace(anchor,line+"\n"+anchor))
PY
cargo build --frozen --release --all-features -j 2
candidate="$work/target/release/regreet"
digest=$(sha256sum "$candidate" | cut -d' ' -f1)
release="/opt/oxy7/regreet/$digest"
sudo -v
sudo -u greeter test -r /usr/local/share/oxy7/greeter/oxy7-symbol.svg
sudo mkdir -m 0755 "$release"
sudo install -o root -g root -m 0755 "$candidate" "$release/regreet"
[[ $(sudo sha256sum "$release/regreet" | cut -d' ' -f1) == "$digest" ]]
sudo install -o root -g root -m 0644 "$repo"/configs/greetd/{regreet.toml,regreet.css,violet-signature.svg} "$release/"
sudo -u greeter "$release/regreet" --version
backup=$(sudo mktemp -d /etc/greetd/oxy7-v72-backup.XXXXXX)
sudo cp -a /etc/greetd/config.toml "$backup/config.toml"
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
printf '[terminal]\nvt = 1\n\n[default_session]\ncommand = "/usr/bin/env XCURSOR_THEME=Adwaita XCURSOR_SIZE=24 /usr/bin/cage -s -- %s/regreet --config %s/regreet.toml --style %s/regreet.css"\nuser = "greeter"\n' "$release" "$release" "$release" > "$tmp"
python3 - "$tmp" <<'PY'
import sys,tomllib
with open(sys.argv[1],"rb") as f: tomllib.load(f)
PY
sudo install -o root -g root -m 0644 "$tmp" /etc/greetd/config.toml
echo "BACKUP=$backup"
echo REGREET_GTK_CURSOR_STAGED=PASS
