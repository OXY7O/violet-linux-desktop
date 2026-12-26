#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root="${XDG_CONFIG_HOME:-$HOME/.config}"
backup="$HOME/.local/state/oxy7/backups/$(date +%Y%m%d-%H%M%S)/window-controls"
luac -p configs/hypr/hyprland.lua
for path in hypr/hyprland.lua gtk-3.0/settings.ini; do
  install -Dm600 "$root/$path" "$backup/$path"
  install -Dm644 "configs/$path" "$root/$path"
done
export DBUS_SESSION_BUS_ADDRESS="unix:path=${XDG_RUNTIME_DIR:-/run/user/$(id -u)}/bus"
if xfconf-query -c thunar -p /misc-use-csd > "$backup/thunar-csd.previous" 2>/dev/null; then
  xfconf-query -c thunar -p /misc-use-csd -s true
else
  echo absent > "$backup/thunar-csd.previous"
  xfconf-query -c thunar -p /misc-use-csd -n -t bool -s true
fi
xfconf-query -c thunar -p /misc-use-csd
echo WINDOW_CONTROLS_CONFIGURATION=PASS
