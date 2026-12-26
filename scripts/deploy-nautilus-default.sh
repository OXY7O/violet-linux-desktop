#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
export DBUS_SESSION_BUS_ADDRESS="unix:path=${XDG_RUNTIME_DIR:?}/bus"
test -f /usr/share/applications/org.gnome.Nautilus.desktop
backup=$(mktemp -d "$HOME/.oxy7-file-manager-backup.XXXXXX")
printf 'Backup: %s\n' "$backup"
xdg-mime query default inode/directory > "$backup/default-directory"
for f in "$HOME/.config/mimeapps.list" "$HOME/.local/share/applications/mimeapps.list"; do
  if [[ -f "$f" ]]; then cp --parents "$f" "$backup/"; fi
done
bash "$root/scripts/deploy-nautilus-window.sh"
xdg-mime default org.gnome.Nautilus.desktop inode/directory
test "$(xdg-mime query default inode/directory)" = org.gnome.Nautilus.desktop
apps="$HOME/.local/share/applications"
mkdir -p "$apps"
for name in thunar.desktop thunar-bulk-rename.desktop thunar-settings.desktop; do
  src="/usr/share/applications/$name"
  dst="$apps/$name"
  [[ -f "$src" ]] || continue
  if [[ -f "$dst" ]]; then cp -a "$dst" "$backup/$name"; else cp "$src" "$dst"; fi
  python3 - "$dst" <<'PY'
import pathlib,sys
p=pathlib.Path(sys.argv[1]); lines=p.read_text().splitlines(); start=lines.index('[Desktop Entry]'); end=next((i for i in range(start+1,len(lines)) if lines[i].startswith('[')),len(lines)); lines[start+1:end]=[x for x in lines[start+1:end] if not x.startswith('NoDisplay=')]+['NoDisplay=true']; p.write_text('\n'.join(lines)+'\n')
PY
done
printf 'NAUTILUS_DEFAULT=PASS\n'
xdg-mime query default inode/directory
