#!/usr/bin/env bash
set -euo pipefail
unit=hyprpolkitagent.service
candidate=$(realpath -- "${1:?Specify candidate binary}")
[[ "$candidate" == "$HOME"/.oxy7-polkit-canonical.*/build/hyprpolkitagent && -x "$candidate" ]]
[[ "$candidate" != *[[:space:]]* ]]
if pgrep -x pkexec >/dev/null; then echo 'STOP: pending pkexec'; exit 1; fi
systemctl --user is-active --quiet "$unit"
[[ -z $(systemctl --user show "$unit" -p DropInPaths --value) ]]
dir="${XDG_RUNTIME_DIR:?}/systemd/user/$unit.d"
override="$dir/90-oxy7-preview.conf"
mkdir -p "$dir"
[[ ! -e "$override" ]]
rollback() {
    rm -f -- "$override"
    systemctl --user daemon-reload
    systemctl --user restart "$unit"
}
trap rollback ERR
printf '[Service]\nExecStart=\nExecStart=%s\n' "$candidate" > "$override"
systemctl --user daemon-reload
systemctl --user restart "$unit"
systemctl --user is-active --quiet "$unit"
pid=$(systemctl --user show "$unit" -p MainPID --value)
[[ $(readlink "/proc/$pid/exe") == "$candidate" ]]
trap - ERR
echo POLKIT_PREVIEW=PASS
