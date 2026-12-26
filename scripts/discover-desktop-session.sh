#!/usr/bin/env bash
set -euo pipefail
echo '=== SESSION TARGETS ==='
for unit in graphical-session.target hyprland-session.target; do
    systemctl --user show "$unit" -p Id -p ActiveState -p SubState -p Wants -p BindsTo -p PartOf
done
echo '=== SESSION SERVICES ==='
systemctl --user list-units --all --type=service --no-pager | grep -Ei 'waybar|hyprpaper|mako|polkit|wayvnc|portal' || true
echo '=== INSTALLED UNIT FILES ==='
systemctl --user list-unit-files --no-pager | grep -Ei 'waybar|hyprpaper|mako|polkit|wayvnc|portal|hyprland-session' || true
echo '=== PROCESS COUNTS ==='
for name in waybar hyprpaper mako hyprpolkitagent wayvnc; do
    printf '%s: ' "$name"
    pgrep -c -x -u "$(id -u)" "$name" || true
done
echo '=== SESSION ENVIRONMENT PRESENCE ==='
for name in WAYLAND_DISPLAY HYPRLAND_INSTANCE_SIGNATURE XDG_CURRENT_DESKTOP; do
    if systemctl --user show-environment | grep -q "^$name="; then echo "$name=present"; else echo "$name=missing"; fi
done
echo '=== CONFIG AUTOSTART REFERENCES ==='
grep -nEi 'autostart|exec_once|exec-once|hl\.on|systemctl|waybar|hyprpaper|mako|polkit|wayvnc' "$HOME/.config/hypr/hyprland.lua" || true
echo '=== USER FAILED UNITS ==='
systemctl --user --failed --no-pager
echo SESSION_DISCOVERY=COMPLETE
