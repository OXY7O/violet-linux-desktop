#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
lib=/usr/lib/libgtk4-layer-shell.so
[[ -r "$lib" ]] || { echo "Layer shell library missing" >&2; exit 1; }
[[ -n ${WAYLAND_DISPLAY:-} ]] || { echo "Wayland display missing" >&2; exit 1; }
export GDK_BACKEND=wayland
export LD_PRELOAD="$lib"
exec python3 "$root/scripts/quick-settings-preview.py" "$@"
