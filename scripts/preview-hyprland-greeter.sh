#!/usr/bin/env bash
set -euo pipefail
repo=$(cd "$(dirname "$0")/.." && pwd)
candidate=$(realpath "${1:?ReGreet binary required}")
[[ -x "$candidate" ]]
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
parent=$(systemctl --user show-environment | sed -n 's/^WAYLAND_DISPLAY=//p')
[[ -n "$parent" && -S "$XDG_RUNTIME_DIR/$parent" ]]
export WAYLAND_DISPLAY="$parent"
unset HYPRLAND_INSTANCE_SIGNATURE DISPLAY
export XCURSOR_THEME=Adwaita XCURSOR_SIZE=24 HYPRCURSOR_SIZE=24
export AQ_BACKENDS=wayland
# Prevent nested compositor from updating the real desktop session environment.
export HYPRLAND_NO_SD_VARS=1
cp "$repo/configs/greetd/hyprland.lua" "$work/hyprland.lua"
printf '\nhl.on("hyprland.start", function() hl.exec_cmd(%s) end)\n' "$(python3 - "$candidate" "$repo" "$work" <<'PY'
import json,shlex,sys
binary,repo,work=sys.argv[1:]
print(json.dumps(shlex.join([binary,'--demo','--config',repo+'/configs/greetd/regreet.toml','--style',repo+'/configs/greetd/regreet.css','--logs',work+'/regreet.log']) + "; rc=$?; hyprctl -i \"$HYPRLAND_INSTANCE_SIGNATURE\" dispatch 'hl.dsp.exit()'; exit $rc"))
PY
)" >> "$work/hyprland.lua"
luac -p "$work/hyprland.lua"
Hyprland --verify-config --config "$work/hyprland.lua"
echo "Preview only. Stop with Ctrl+C; never enter real credentials."
start-hyprland -- --config "$work/hyprland.lua"
