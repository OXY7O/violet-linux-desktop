#!/usr/bin/env bash
set -euo pipefail
command -v xdg-user-dirs-update >/dev/null
cfg=${XDG_CONFIG_HOME:-$HOME/.config}
backup=$(mktemp -d "$HOME/.oxy7-user-dirs-backup.XXXXXX")
mkdir -p "$cfg/gtk-3.0"
for f in user-dirs.dirs user-dirs.locale gtk-3.0/bookmarks; do
  if [[ -f "$cfg/$f" ]]; then mkdir -p "$backup/$(dirname "$f")"; cp -a "$cfg/$f" "$backup/$f"; fi
done
for pair in DESKTOP:Desktop DOCUMENTS:Documents DOWNLOAD:Downloads MUSIC:Music PICTURES:Pictures VIDEOS:Videos TEMPLATES:Templates PUBLICSHARE:Public; do
  key=${pair%%:*}; name=${pair#*:}
  mkdir -p "$HOME/$name"
  xdg-user-dirs-update --set "$key" "$HOME/$name"
done
mkdir -p "$HOME/Projects"
python3 - "$cfg/gtk-3.0/bookmarks" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1]); lines=p.read_text().splitlines() if p.exists() else []
for name in ('Desktop','Documents','Downloads','Music','Pictures','Videos','Projects'):
    uri=(Path.home()/name).as_uri()
    if not any(line.split(' ',1)[0]==uri for line in lines): lines.append(uri)
p.write_text('\n'.join(lines)+'\n')
PY
printf 'XDG_USER_DIRECTORIES=PASS\nBackup: %s\n' "$backup"
