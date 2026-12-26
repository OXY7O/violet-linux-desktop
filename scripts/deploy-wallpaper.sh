#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source_file="$HOME/oxy7-violet-default.webp"
if [[ -f assets/wallpapers/oxy7-violet-default.webp ]]; then source_file=assets/wallpapers/oxy7-violet-default.webp; fi
printf '%s  %s\n' 4c147416814aa17d77d434c5e5c4ceb4a023bc9bbd3a6872952ac68267e6cec2 "$source_file" | sha256sum -c -
wall="$HOME/.local/share/oxy7/wallpapers/oxy7-violet-default.webp"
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
