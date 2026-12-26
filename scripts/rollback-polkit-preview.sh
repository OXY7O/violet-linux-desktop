#!/usr/bin/env bash
set -euo pipefail
if pgrep -x pkexec >/dev/null; then echo 'STOP: cancel pending request first'; exit 1; fi
unit=hyprpolkitagent.service
rm -f -- "${XDG_RUNTIME_DIR:?}/systemd/user/$unit.d/90-oxy7-preview.conf"
systemctl --user daemon-reload
systemctl --user restart "$unit"
systemctl --user is-active --quiet "$unit"
pid=$(systemctl --user show "$unit" -p MainPID --value)
[[ $(readlink "/proc/$pid/exe") == /usr/lib/hyprpolkitagent/hyprpolkitagent ]]
echo POLKIT_OFFICIAL_RESTORED=PASS
