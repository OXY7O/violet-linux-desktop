#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source_file="$HOME/oxy7-violet-1366x768.png"
if [[ -f assets/wallpapers/oxy7-violet-1366x768.png ]]; then source_file=assets/wallpapers/oxy7-violet-1366x768.png; fi
printf '%s  %s\n' df6e993d2cec93c151f227f4ebc216e51de89985a0267b4d8dffe4defbbde4c9 "$source_file" | sha256sum -c -
wall="$HOME/.local/share/oxy7/wallpapers/oxy7-violet-1366x768.png"
config="$HOME/.config/hypr/hyprpaper.conf"
backup="$HOME/.local/state/oxy7/backups/$(date +%Y%m%d-%H%M%S)"
if [[ -f "$config" ]]; then install -Dm600 "$config" "$backup/hypr/hyprpaper.conf"; fi
install -Dm644 "$source_file" "$wall"
mkdir -p "$(dirname "$config")"
python - "$wall" "$config" <<'PY'
from pathlib import Path
import sys
Path(sys.argv[2]).write_text(Path("configs/hypr/hyprpaper.conf").read_text().replace("@OXY7_WALLPAPER@",sys.argv[1]))
PY
echo WALLPAPER_DEPLOYMENT=PASS
