#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root="$HOME/.local/share/icons/OXY7-Violet"
src=assets/icons/OXY7-Violet/scalable/apps/org.gnome.Nautilus.svg
test -f "$root/index.theme"
rsvg-convert "$src" >/dev/null
backup=$(mktemp -d "$HOME/.oxy7-launcher-backup.XXXXXX")
dst="$root/scalable/apps/org.gnome.Nautilus.svg"
if [[ -f "$dst" ]]; then cp -a "$dst" "$backup/"; fi
install -Dm644 "$src" "$dst"
gtk-update-icon-cache -f -t "$root"
echo "NAUTILUS_LAUNCHER_ICON=PASS"
printf 'Backup: %s\n' "$backup"
