#!/usr/bin/env bash
set -euo pipefail
missing=0
for tool in cmake c++ pkg-config git; do
    command -v "$tool" || missing=1
done
if command -v pkg-config >/dev/null; then
    for dep in hyprutils hyprtoolkit hyprgraphics hyprlang pixman-1 libdrm 'sdbus-c++ >= 2'; do
        pkg-config --exists "$dep" || { echo "Missing: $dep"; missing=1; }
    done
fi
if (( missing )); then
    echo POLKIT_BUILD_READY=BLOCKED
    exit 1
fi
echo POLKIT_BUILD_READY=PASS
