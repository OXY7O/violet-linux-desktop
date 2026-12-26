#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root=$(pwd)
python3 - "$root" <<'PY'
import sys,tomllib
from pathlib import Path
for name in ("config.toml","regreet.toml"):
    with (Path(sys.argv[1])/"configs/greetd"/name).open("rb") as f:
        tomllib.load(f)
PY
export WAYLAND_DISPLAY="$(systemctl --user show-environment | sed -n 's/^WAYLAND_DISPLAY=//p')"
test -S "${XDG_RUNTIME_DIR:?}/$WAYLAND_DISPLAY"
logs=$(mktemp -d)
exec regreet --demo --config "$root/configs/greetd/regreet.toml" --style "$root/configs/greetd/regreet.css" --logs "$logs/log"
