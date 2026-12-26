#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
src="$root/assets/icons/OXY7-Violet"
dst="$HOME/.local/share/icons/OXY7-Violet"
test -f "$dst/index.theme"
backup=$(mktemp -d "$HOME/.oxy7-folder-backup.XXXXXX")
cp -a "$dst/index.theme" "$backup/"
if [[ -d "$dst/scalable/places" ]]; then cp -a "$dst/scalable/places" "$backup/"; fi
for icon in folder inode-directory; do
  rsvg-convert "$src/scalable/places/$icon.svg" > /dev/null
done
install -d "$dst/scalable/places"
install -m 644 "$src/scalable/places/"*.svg "$dst/scalable/places/"
python3 - "$dst/index.theme" <<'PY'
import configparser, pathlib, sys
p=pathlib.Path(sys.argv[1]); c=configparser.ConfigParser(interpolation=None); c.optionxform=str; c.read(p)
d=c['Icon Theme']['Directories'].split(',')
if 'scalable/places' not in d: d.append('scalable/places')
c['Icon Theme']['Directories']=','.join(d)
c['scalable/places']={'Size':'64','MinSize':'16','MaxSize':'256','Type':'Scalable','Context':'Places'}
with p.open('w') as f: c.write(f,space_around_delimiters=False)
PY
if command -v gtk-update-icon-cache >/dev/null; then gtk-update-icon-cache -f -t "$dst"; fi
printf 'VIOLET_FOLDER_DEPLOY=PASS\nBackup: %s\n' "$backup"
