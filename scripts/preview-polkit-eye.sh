#!/usr/bin/env bash
set -euo pipefail
unit=hyprpolkitagent.service
candidate=$(realpath -- "${1:?Specify candidate binary}")
[[ "$candidate" == "$HOME"/.oxy7-polkit-eye.*/build/hyprpolkitagent && -x "$candidate" ]]
[[ "$candidate" != *[[:space:]]* ]]
private=$(realpath -- "${2:?Specify private library directory}")
[[ "$private" == "$HOME"/.oxy7-polkit-toolkit.*/prefix/lib && "$private" != *[[:space:]]* ]]
[[ -f "$private/libhyprtoolkit.so.8" ]]
result=$(LC_ALL=C LD_LIBRARY_PATH="$private" ldd -r "$candidate" 2>&1)
if grep -E 'not found|undefined symbol' <<< "$result"; then exit 1; fi
grep -F "$private/libhyprtoolkit.so.8" <<< "$result" >/dev/null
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
printf '[Service]\nEnvironment=LD_LIBRARY_PATH=%s\nExecStart=\nExecStart=%s\n' "$private" "$candidate" > "$override"
systemctl --user daemon-reload
systemctl --user restart "$unit"
systemctl --user is-active --quiet "$unit"
pid=$(systemctl --user show "$unit" -p MainPID --value)
[[ $(readlink "/proc/$pid/exe") == "$candidate" ]]
grep -F "$private/libhyprtoolkit.so." "/proc/$pid/maps" >/dev/null
trap - ERR
echo POLKIT_PREVIEW=PASS
