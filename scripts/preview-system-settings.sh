#!/usr/bin/env bash
set -euo pipefail
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
if [[ -z "${WAYLAND_DISPLAY:-}" ]]; then
    WAYLAND_DISPLAY=$(systemctl --user show-environment | sed -n 's/^WAYLAND_DISPLAY=//p')
fi
if [[ -z "$WAYLAND_DISPLAY" || ! -S "$XDG_RUNTIME_DIR/$WAYLAND_DISPLAY" ]]; then
    echo "DISPLAY_UNAVAILABLE: Active Wayland socket not found" >&2
    exit 1
fi
export WAYLAND_DISPLAY GDK_BACKEND=wayland
exec python3 "$(dirname "$(realpath "$0")")/system-settings-preview.py" "$@"
