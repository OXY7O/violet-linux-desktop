#!/usr/bin/env bash
set -euo pipefail
if pgrep -x pkexec >/dev/null; then echo "STOP: finish or cancel pending authentication first"; exit 1; fi
root=$(cd "$(dirname "$0")/.." && pwd)
dst="${XDG_CONFIG_HOME:-$HOME/.config}/hyprpolkitagent/hyprpolkitagent.conf"
backup=$(mktemp -d "$HOME/.oxy7-polkit-appearance.XXXXXX")
if [[ -f "$dst" ]]; then cp -a "$dst" "$backup/"; fi
install -Dm644 "$root/configs/hyprpolkitagent/hyprpolkitagent.conf" "$dst"
systemctl --user restart hyprpolkitagent.service
systemctl --user is-active hyprpolkitagent.service
printf 'POLKIT_APPEARANCE_INSTALLED=PASS\nBackup: %s\n' "$backup"
