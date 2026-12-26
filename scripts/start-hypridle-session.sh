#!/usr/bin/env bash
set -euo pipefail
session=$(loginctl show-seat seat0 -p ActiveSession --value)
[[ -n "$session" ]]
[[ $(loginctl show-session "$session" -p User --value) == "$(id -u)" ]]
[[ $(loginctl show-session "$session" -p Type --value) == wayland ]]
[[ $(loginctl show-session "$session" -p Remote --value) == no ]]
[[ $(loginctl show-session "$session" -p Class --value) == user ]]
export XDG_SESSION_ID="$session"
: "${WAYLAND_DISPLAY:?}" "${HYPRLAND_INSTANCE_SIGNATURE:?}" "${XDG_RUNTIME_DIR:?}"
[[ -S "$XDG_RUNTIME_DIR/$WAYLAND_DISPLAY" ]]
hyprctl monitors >/dev/null
exec /usr/bin/hypridle --verbose
