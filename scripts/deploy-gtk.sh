#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root="${XDG_CONFIG_HOME:-$HOME/.config}"
backup="$HOME/.local/state/oxy7/backups/$(date +%Y%m%d-%H%M%S)/gtk"
for path in gtk-3.0/settings.ini gtk-3.0/gtk.css gtk-4.0/settings.ini; do
  if [[ -e "$root/$path" ]]; then install -Dm600 "$root/$path" "$backup/$path"; fi
  install -Dm644 "configs/$path" "$root/$path"
done
echo GTK_CONFIGURATION_DEPLOYMENT=PASS
