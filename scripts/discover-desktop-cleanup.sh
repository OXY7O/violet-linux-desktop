#!/usr/bin/env bash
set -euo pipefail
echo "=== NAUTILUS LAUNCHER ==="
grep -E '^(Name|Icon|Exec)=' /usr/share/applications/org.gnome.Nautilus.desktop
echo "=== THUNAR REMOVAL PREVIEW ==="
pacman -Rns --print --print-format '%n %v' thunar
echo "=== XFCE PACKAGES ==="
pacman -Q | grep -E '^(thunar|xfce|libxfce|xfconf|exo|tumbler)' || true
echo "=== XFCE LAUNCHER ==="
for f in /usr/share/applications/*xfce*; do
  [[ -f "$f" ]] || continue
  printf '%s\n' "${f##*/}"
  grep -E '^(Name|Icon)=' "$f" || true
done
echo "=== POLKIT THEME RESOURCES ==="
pacman -Ql hyprpolkitagent
echo "=== POLKIT SERVICE ==="
systemctl --user is-active hyprpolkitagent.service
