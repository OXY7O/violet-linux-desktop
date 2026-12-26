#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
src="$root/configs/hypr/hyprland.lua"
dst="$HOME/.config/hypr/hyprland.lua"
luac -p "$src"
Hyprland --verify-config --config "$src"
backup=$(mktemp "$HOME/.oxy7-hyprland-backup.XXXXXX")
cp -- "$dst" "$backup"
install -m 644 "$src" "$dst"
printf 'Backup: %s\n' "$backup"
if ! hyprctl -i 0 reload; then
  cp -- "$backup" "$dst"
  hyprctl -i 0 reload || true
  exit 1
fi
hyprctl -i 0 configerrors
