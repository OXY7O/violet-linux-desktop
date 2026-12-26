#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
src=configs/hypr/hyprland.lua
dst="$HOME/.config/hypr/hyprland.lua"
luac -p "$src"
Hyprland --verify-config --config "$(realpath "$src")"
backup=$(mktemp "$dst.backup.XXXXXX")
cp "$dst" "$backup"
install -m 600 "$src" "$dst"
if ! hyprctl -i 0 reload; then
    cp "$backup" "$dst"
    hyprctl -i 0 reload || true
    exit 1
fi
hyprctl -i 0 configerrors
echo CLEAN_STARTUP_CONFIG=DEPLOYED
