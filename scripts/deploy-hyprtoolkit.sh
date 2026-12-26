#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
dst="${XDG_CONFIG_HOME:-$HOME/.config}/hypr/hyprtoolkit.conf"
backup=$(mktemp -d "$HOME/.oxy7-hyprtoolkit-backup.XXXXXX")
if [[ -f "$dst" ]]; then cp -a "$dst" "$backup/"; fi
install -Dm644 "$root/configs/hypr/hyprtoolkit.conf" "$dst"
cmp "$root/configs/hypr/hyprtoolkit.conf" "$dst"
printf 'HYPRTOOLKIT_THEME_INSTALLED=PASS\nBackup: %s\n' "$backup"
