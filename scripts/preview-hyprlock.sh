#!/usr/bin/env bash
set -euo pipefail
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
command -v rsvg-convert >/dev/null
rsvg-convert "$repo/configs/greetd/violet-signature.svg" -o "$work/background.png"
rsvg-convert -w 104 -h 104 "$repo/assets/branding/oxy7-symbol.svg" -o "$work/logo.png"
sed -e "s|@OXY7_BACKGROUND@|$work/background.png|g" -e "s|@OXY7_LOGO@|$work/logo.png|g" "$repo/configs/hypr/hyprlock.conf" > "$work/hyprlock.conf"
display=$(systemctl --user show-environment | sed -n 's/^WAYLAND_DISPLAY=//p')
[[ "$display" =~ ^wayland-[0-9]+$ ]]
export XDG_RUNTIME_DIR="/run/user/$(id -u)"
[[ -S "$XDG_RUNTIME_DIR/$display" ]]
if pgrep -u "$(id -u)" -x hyprlock >/dev/null; then
    echo 'STOP: existing lock process' >&2
    exit 1
fi
export WAYLAND_DISPLAY="$display"
unset DISPLAY
echo 'Manual lock test: use physical keyboard to authenticate. Keep SSH available.'
hyprlock --config "$work/hyprlock.conf" --display "$display" --grace 0
echo HYPRLOCK_PROCESS_EXIT=0
