#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
for pkg in nautilus gtk4 libadwaita gvfs gsettings-desktop-schemas; do
  echo "=== $pkg ==="
  pacman -Si "$pkg" | grep -E '^(Repository|Name|Version|Depends On|Download Size|Installed Size) *:'
done
echo '=== KERNEL BASELINE ==='
pacman -Q linux linux-lts
echo '=== STORAGE ==='
df -h /
echo '=== MEMORY ==='
free -h
