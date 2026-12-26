#!/usr/bin/env bash
set -euo pipefail
export DBUS_SESSION_BUS_ADDRESS="unix:path=${XDG_RUNTIME_DIR:?}/bus"
backup=$(mktemp -d "$HOME/.oxy7-nautilus-backup.XXXXXX")
chmod 700 "$backup"
for key in color-scheme accent-color font-name icon-theme; do
  gsettings get org.gnome.desktop.interface "$key" > "$backup/$key"
done
gsettings get org.gnome.desktop.wm.preferences button-layout > "$backup/button-layout"
gsettings set org.gnome.desktop.interface color-scheme prefer-dark
gsettings set org.gnome.desktop.interface accent-color purple
gsettings set org.gnome.desktop.interface font-name 'Inter 10'
gsettings set org.gnome.desktop.interface icon-theme OXY7-Violet
gsettings set org.gnome.desktop.wm.preferences button-layout ':minimize,maximize,close'
for key in color-scheme accent-color font-name icon-theme; do
  printf '%s: ' "$key"
  gsettings get org.gnome.desktop.interface "$key"
done
gsettings get org.gnome.desktop.wm.preferences button-layout
printf 'Backup: %s\n' "$backup"
