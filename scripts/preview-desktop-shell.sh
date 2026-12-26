#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
target="$HOME/.config/waybar"
backup=$(mktemp -d "$HOME/.oxy7-waybar-preview.XXXXXX")
exec 9>"${XDG_RUNTIME_DIR:?}/oxy7-waybar-preview.lock"
flock -n 9
systemctl --user is-active --quiet waybar.service
cp "$target/config.jsonc" "$backup/config.jsonc"
cp "$target/style.css" "$backup/style.css"
restore() {
    if busctl --user --no-pager status org.oxy7.QuickSettingsPreview >/dev/null 2>&1; then
        busctl --user call org.oxy7.QuickSettingsPreview /org/oxy7/QuickSettingsPreview org.freedesktop.Application Activate "a{sv}" 0 || true
    fi
    cp "$backup/config.jsonc" "$target/config.jsonc"
    cp "$backup/style.css" "$target/style.css"
    systemctl --user restart waybar.service
    echo "PREVIEW_RESTORED=$backup"
}
trap restore EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
python3 -m json.tool "$root/configs/waybar/preview-shell.jsonc" >/dev/null
cp "$root/configs/waybar/preview-shell.jsonc" "$target/config.jsonc"
cp "$root/configs/waybar/preview-shell.css" "$target/style.css"
systemctl --user restart waybar.service
sleep 2
systemctl --user is-active --quiet waybar.service
echo "TOP_BAR_PREVIEW=ACTIVE (120 seconds; Ctrl+C restores)"
sleep 120
