#!/usr/bin/env bash
set -euo pipefail
umask 077
unit=hyprpolkitagent.service
runtime="${XDG_RUNTIME_DIR:?}/systemd/user/$unit.d/90-oxy7-preview.conf"
persistent="$HOME/.config/systemd/user/$unit.d/90-oxy7-violet.conf"
[[ -f "$runtime" && ! -e "$persistent" ]]
if pgrep -x pkexec >/dev/null; then echo 'STOP: close pending request'; exit 1; fi
pid=$(systemctl --user show "$unit" -p MainPID --value)
candidate=$(readlink "/proc/$pid/exe")
[[ "$candidate" == "$HOME"/.oxy7-polkit-eye.*/build/hyprpolkitagent ]]
private=$(sed -n 's/^Environment=LD_LIBRARY_PATH=//p' "$runtime")
[[ "$private" == "$HOME"/.oxy7-polkit-toolkit.*/prefix/lib ]]
grep -F "$private/libhyprtoolkit.so." "/proc/$pid/maps" >/dev/null
root="$HOME/.local/lib/oxy7/polkit"
mkdir -p "$root" "$(dirname "$persistent")"
release=$(mktemp -d "$root/release.XXXXXX")
install -m 700 "$candidate" "$release/hyprpolkitagent"
mkdir "$release/lib"
cp -L "$private/libhyprtoolkit.so.8" "$release/lib/libhyprtoolkit.so.8"
chmod 600 "$release/lib/libhyprtoolkit.so.8"
result=$(LC_ALL=C LD_LIBRARY_PATH="$release/lib" ldd -r "$release/hyprpolkitagent" 2>&1)
if grep -E 'not found|undefined symbol' <<< "$result"; then exit 1; fi
grep -F "$release/lib/libhyprtoolkit.so.8" <<< "$result" >/dev/null
backup=$(mktemp)
cp "$runtime" "$backup"
rollback() {
    rm -f "$persistent"
    cp "$backup" "$runtime"
    systemctl --user daemon-reload
    systemctl --user restart "$unit"
    rm -f "$backup"
}
trap rollback ERR
printf '[Service]\nEnvironment=LD_LIBRARY_PATH=%s/lib\nExecStart=\nExecStart=%s/hyprpolkitagent\n' "$release" "$release" > "$persistent"
rm "$runtime"
systemctl --user daemon-reload
systemctl --user restart "$unit"
systemctl --user is-active --quiet "$unit"
pid=$(systemctl --user show "$unit" -p MainPID --value)
test "$(readlink "/proc/$pid/exe")" = "$release/hyprpolkitagent"
grep -F "$release/lib/libhyprtoolkit.so.8" "/proc/$pid/maps" >/dev/null
trap - ERR
rm -f "$backup"
echo POLKIT_PERSISTENT_DEPLOYMENT=PASS
echo "Session autostart deferred to session management phase."
