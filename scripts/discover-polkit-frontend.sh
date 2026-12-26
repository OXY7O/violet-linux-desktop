#!/usr/bin/env bash
set -euo pipefail
echo '=== PACKAGE BASELINE ==='
pacman -Q hyprpolkitagent hyprtoolkit hyprutils hyprgraphics hyprlang
echo '=== BUILD TOOLS ==='
for tool in cmake c++ pkg-config git; do command -v "$tool" || true; done
echo '=== BUILD DEPENDENCIES ==='
for dep in hyprutils hyprtoolkit hyprgraphics hyprlang pixman-1 libdrm sdbus-c++; do
    printf '%s: ' "$dep"
    pkg-config --modversion "$dep" || true
done
echo '=== PRESENTATION API ==='
for name in Button Textbox Image Text; do
    f="/usr/include/hyprtoolkit/element/$name.hpp"
    if [[ -f "$f" ]]; then
        echo "--- $name ---"
        grep -nE 'Builder|padding|margin|color|Color|icon|Icon|rounding|font|size|noBg|noBorder' "$f" || true
    fi
done
echo '=== OFFICIAL AGENT ==='
systemctl --user is-active hyprpolkitagent.service
echo 'POLKIT_FRONTEND_DISCOVERY=PASS'
