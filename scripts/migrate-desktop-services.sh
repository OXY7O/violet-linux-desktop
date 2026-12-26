#!/usr/bin/env bash
set -euo pipefail
export SYSTEMD_PAGER=cat
systemctl --user is-active --quiet graphical-session.target hyprland-session.target
for f in waybar/config.jsonc waybar/style.css hypr/hyprpaper.conf mako/config; do
    test -s "$HOME/.config/$f"
done
for unit in waybar hyprpaper mako; do
    [[ $(systemctl --user show "$unit.service" -p UnitFileState --value) == disabled ]]
    if systemctl --user is-active --quiet "$unit.service"; then echo "STOP: native $unit already active"; exit 1; fi
    [[ $(pgrep -c -x -u "$(id -u)" "$unit") == 1 ]]
done
systemctl --user is-active --quiet oxy7-waybar-preview.service
systemctl --user is-active --quiet oxy7-mako-preview.service
paper=$(pgrep -x -u "$(id -u)" hyprpaper)
rollback() {
    systemctl --user disable --now waybar.service hyprpaper.service mako.service || true
    if ! pgrep -x -u "$(id -u)" waybar >/dev/null; then
        systemd-run --user --unit=oxy7-waybar-preview --collect /usr/bin/waybar -c "$HOME/.config/waybar/config.jsonc" -s "$HOME/.config/waybar/style.css" || true
    fi
    if ! pgrep -x -u "$(id -u)" mako >/dev/null; then
        systemd-run --user --unit=oxy7-mako-preview --collect /usr/bin/mako || true
    fi
    if ! pgrep -x -u "$(id -u)" hyprpaper >/dev/null; then
        hyprctl -i 0 dispatch 'hl.dsp.exec_cmd("hyprpaper")' || true
    fi
    echo SESSION_MIGRATION=FAIL
}
trap rollback ERR
systemctl --user stop oxy7-waybar-preview.service oxy7-mako-preview.service
kill -TERM "$paper"
for i in {1..50}; do
    if ! kill -0 "$paper" 2>/dev/null; then break; fi
    sleep 0.1
done
! kill -0 "$paper" 2>/dev/null
systemctl --user start waybar.service hyprpaper.service mako.service
for unit in waybar hyprpaper mako; do
    systemctl --user is-active --quiet "$unit.service"
    [[ $(pgrep -c -x -u "$(id -u)" "$unit") == 1 ]]
    pid=$(systemctl --user show "$unit.service" -p MainPID --value)
    [[ "$pid" == "$(pgrep -x -u "$(id -u)" "$unit")" ]]
done
systemctl --user enable waybar.service hyprpaper.service mako.service
trap - ERR
echo SESSION_MIGRATION=PASS
systemctl --user show hyprpolkitagent.service -p ExecStart -p DropInPaths -p UnitFileState -p ActiveState
systemctl --user --failed --no-pager
