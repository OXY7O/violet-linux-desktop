#!/usr/bin/env bash
set -euo pipefail
echo '=== PACKAGE AVAILABILITY ==='
for p in noto-fonts-emoji greetd greetd-regreet regreet cage; do
    pacman -Si "$p" 2>/dev/null | grep -E '^(Name|Version|Repository) ' || true
done
echo '=== PENDING KERNEL UPGRADES (cached databases) ==='
pacman -Qu | grep -E '^(linux|linux-lts|linux-firmware|intel-ucode|hyprtoolkit|hyprpolkitagent) ' || true
echo '=== HYPRLAND STARTUP OPTIONS ==='
hyprctl -i 0 descriptions | grep -Ei -C 2 'disable.*(news|update|splash|hyprland_logo)|force_default_wallpaper' || true
echo '=== SESSION ENTRYPOINTS ==='
ls /usr/share/wayland-sessions
echo '=== VNC SESSION ENVIRONMENT ==='
systemctl --user show-environment | grep '^WAYLAND_DISPLAY='
echo '=== VNC SERVICE AVAILABILITY ==='
systemctl --user list-unit-files --no-pager | grep -i wayvnc || true
echo '=== DISPLAY MANAGER ==='
systemctl show display-manager.service -p LoadState -p ActiveState -p UnitFileState
echo DESKTOP_FINALIZATION_DISCOVERY=COMPLETE
