#!/usr/bin/env bash
set -euo pipefail
[[ $(systemctl --user is-active hypridle.service || true) == inactive ]]
if pgrep -u "$(id -u)" -x hypridle >/dev/null; then echo 'STOP: existing idle daemon'; exit 1; fi
session=$(loginctl show-seat seat0 -p ActiveSession --value)
[[ -n "$session" ]]
[[ $(loginctl show-session "$session" -p User --value) == "$(id -u)" ]]
[[ $(loginctl show-session "$session" -p Type --value) == wayland ]]
export XDG_SESSION_ID="$session"
export XDG_RUNTIME_DIR="/run/user/$(id -u)"
export WAYLAND_DISPLAY=$(systemctl --user show-environment | sed -n 's/^WAYLAND_DISPLAY=//p')
export HYPRLAND_INSTANCE_SIGNATURE=$(systemctl --user show-environment | sed -n 's/^HYPRLAND_INSTANCE_SIGNATURE=//p')
[[ -S "$XDG_RUNTIME_DIR/$WAYLAND_DISPLAY" && -n "$HYPRLAND_INSTANCE_SIGNATURE" ]]
work=$(mktemp -d)
cleanup() {
    hyprctl dispatch 'hl.dsp.dpms({action = "on"})' || true
    rm -rf -- "$work"
}
trap cleanup EXIT
cat > "$work/idle.conf" <<EOF
general {
    lock_cmd = pidof hyprlock || hyprlock --grace 0
}
listener {
    timeout = 30
    on-timeout = loginctl lock-session $session
}
listener {
    timeout = 60
    on-timeout = if pgrep -u $(id -u) -x hyprlock >/dev/null; then hyprctl dispatch 'hl.dsp.dpms({action = "off"})'; fi
    on-resume = hyprctl dispatch 'hl.dsp.dpms({action = "on"})'
}
EOF
echo 'Idle test: leave physical input untouched for 65 seconds. Test ends after 180 seconds.'
rc=0
systemd-run --user --wait --pipe --collect --unit=oxy7-hypridle-preview --setenv="XDG_SESSION_ID=$session" --setenv="WAYLAND_DISPLAY=$WAYLAND_DISPLAY" --setenv="HYPRLAND_INSTANCE_SIGNATURE=$HYPRLAND_INSTANCE_SIGNATURE" /usr/bin/timeout --signal=TERM 180s /usr/bin/hypridle --verbose --config "$work/idle.conf" || rc=$?
[[ "$rc" == 0 || "$rc" == 124 || "$rc" == 130 ]]
echo HYPRIDLE_PREVIEW_ENDED
