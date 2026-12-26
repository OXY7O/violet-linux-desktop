#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
h="$HOME/.config/hypr/hyprland.lua"
m="$HOME/.config/mako/config"
p="$HOME/.local/lib/oxy7/multimedia-osd.sh"
backup=$(mktemp -d "$HOME/.oxy7-osd-backup.XXXXXX")
cp "$h" "$backup/hyprland.lua"
cp "$m" "$backup/mako.conf"
if [[ -e $p ]]; then cp "$p" "$backup/helper"; fi
rollback() {
  cp "$backup/hyprland.lua" "$h"
  cp "$backup/mako.conf" "$m"
  if [[ -e $backup/helper ]]; then cp "$backup/helper" "$p"; else rm -f "$p"; fi
  makoctl reload || true
  hyprctl -i 0 reload || true
}
trap 'rollback' ERR
trap 'rollback; exit 130' INT
trap 'rollback; exit 143' TERM
bash -n "$root/scripts/multimedia-osd.sh"
mkdir -p "$(dirname "$p")"
install -m 700 "$root/scripts/multimedia-osd.sh" "$p"
python3 - "$h" "$m" "$root" <<'PY'
import pathlib, sys
h,m,root=map(pathlib.Path,sys.argv[1:])
local=h.read_text()
canonical=(root/'configs/hypr/hyprland.lua').read_text()
marker='-- OXY7 multimedia keys\n'
if local.count(marker)!=1 or canonical.count(marker)!=1:
    raise SystemExit('Unexpected multimedia block')
before, block=local.split(marker)
new=canonical.split(marker)[1]
lines=block.splitlines()
if len(lines)!=6 or not all(x.startswith('hl.bind("XF86') for x in lines):
    raise SystemExit('Unexpected local multimedia bindings')
h.write_text(before+marker+new)
if '[app-name="OXY7-OSD"]' in m.read_text():
    raise SystemExit('Existing OSD criteria; inspect before deployment')
with m.open('a') as f:
    f.write('\n'+(root/'configs/mako/osd-preview.conf').read_text())
PY
luac -p "$h"
Hyprland --verify-config --config "$h"
makoctl reload
hyprctl -i 0 reload
errors=$(hyprctl -i 0 configerrors)
if [[ -n $errors ]]; then printf '%s\n' "$errors"; false; fi
trap - ERR INT TERM
echo "BACKUP=$backup"
echo "OSD_DEPLOYMENT=PASS"
