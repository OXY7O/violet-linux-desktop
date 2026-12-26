#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root="$HOME/.local/share/icons/OXY7-Violet"
apps="$HOME/.local/share/applications"
mkdir -p "$HOME/.local/state/oxy7/backups"
backup=$(mktemp -d "$HOME/.local/state/oxy7/backups/icon-refinement.XXXXXX")
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
command -v rsvg-convert >/dev/null || { echo "Missing rsvg-convert"; exit 1; }
fuzzel --check-config --config="$PWD/configs/fuzzel/fuzzel.ini"
python - "$tmp" "$root" <<'PY'
import pathlib,sys,re,xml.etree.ElementTree as ET
tmp,root=map(pathlib.Path,sys.argv[1:])
for p in pathlib.Path("assets/icons/OXY7-Violet").rglob("*.svg"):
    ET.parse(p)
for name,icon in {"thunar-bulk-rename.desktop":"oxy7-bulk-rename","thunar-settings.desktop":"oxy7-thunar-preferences","xgps.desktop":"oxy7-gps","xgpsspeed.desktop":"oxy7-gps"}.items():
    p=pathlib.Path("/usr/share/applications")/name
    if not p.exists(): continue
    existing=pathlib.Path.home()/".local/share/applications"/name
    source=existing if existing.exists() else p
    data=source.read_text()
    data,n=re.subn(r"(?m)^Icon=.*$", "Icon="+icon,data,count=1)
    if n!=1: raise SystemExit("Missing icon key: "+name)
    (tmp/name).write_text(data)
(tmp/"mako").write_text(pathlib.Path("configs/mako/config").read_text().replace("@OXY7_ICON_ROOT@",str(root)))
PY
mkdir -p "$tmp/png"
for svg in assets/icons/OXY7-Violet/scalable/status/*.svg; do
    name=${svg##*/}
    rsvg-convert -w 24 -h 24 "$svg" -o "$tmp/png/${name%.svg}.png"
    cp "$tmp/png/${name%.svg}.png" "$tmp/png/oxy7-${name%.svg}.png"
done
mkdir -p "$apps" "$(dirname "$root")"
if [[ -d "$root" ]]; then cp -a "$root" "$backup/"; fi
for f in fuzzel/fuzzel.ini mako/config; do
    if [[ -f "$HOME/.config/$f" ]]; then install -Dm600 "$HOME/.config/$f" "$backup/$f"; fi
done
for f in "$tmp"/*.desktop; do
    name=${f##*/}
    if [[ -f "$apps/$name" ]]; then install -Dm600 "$apps/$name" "$backup/applications/$name"; fi
    install -m644 "$f" "$apps/$name"
done
cp -a assets/icons/OXY7-Violet "$(dirname "$root")/"
mkdir -p "$root/24x24/status"
install -m644 "$tmp/png/"*.png "$root/24x24/status/"
install -Dm644 configs/fuzzel/fuzzel.ini "$HOME/.config/fuzzel/fuzzel.ini"
install -Dm644 "$tmp/mako" "$HOME/.config/mako/config"
makoctl reload
echo "VIOLET_PRECISION_DEPLOYMENT=PASS"
echo "Backup: $backup"
