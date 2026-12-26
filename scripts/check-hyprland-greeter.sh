#!/usr/bin/env bash
set -euo pipefail
repo=$(cd "$(dirname "$0")/.." && pwd)
config="$repo/configs/greetd/hyprland.lua"
echo "=== COMPOSITOR ==="
pacman -Q hyprland greetd greetd-regreet
command -v Hyprland
command -v start-hyprland
echo "=== LUA VALIDATION ==="
luac -p "$config"
Hyprland --verify-config --config "$config"
echo "=== LAUNCHER OPTIONS ==="
Hyprland --help
echo "=== GREETER SESSION ENVIRONMENT ==="
getent passwd greeter | cut -d: -f1,6,7
sudo -u greeter test -r /usr/local/share/oxy7/greeter/oxy7-symbol.svg
echo "=== RECOVERY ==="
systemctl is-active sshd NetworkManager
echo HYPRLAND_GREETER_PREFLIGHT=PASS
