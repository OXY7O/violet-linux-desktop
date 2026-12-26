#!/usr/bin/env bash
set -euo pipefail
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
dir="$HOME/.config/hypr"
assets="$HOME/.local/share/oxy7/lockscreen"
mkdir -p "$dir" "$assets"
backup=$(mktemp -d "$HOME/.oxy7-hyprlock-backup.XXXXXX")
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
for f in hyprland.lua hyprlock.conf; do
    if [[ -e "$dir/$f" ]]; then cp -a "$dir/$f" "$backup/"; fi
done
for f in background.png logo.png; do
    if [[ -e "$assets/$f" ]]; then cp -a "$assets/$f" "$backup/"; fi
done
rsvg-convert "$repo/configs/greetd/violet-signature.svg" -o "$work/background.png"
rsvg-convert -w 104 -h 104 "$repo/assets/branding/oxy7-symbol.svg" -o "$work/logo.png"
sed -e "s|@OXY7_BACKGROUND@|$assets/background.png|g" -e "s|@OXY7_LOGO@|$assets/logo.png|g" "$repo/configs/hypr/hyprlock.conf" > "$work/hyprlock.conf"
# Preserve local compositor settings; append only the new binding.
cp "$dir/hyprland.lua" "$work/hyprland.lua"
if ! grep -Fxq 'hl.bind(mod .. " + L", hl.dsp.exec_cmd("hyprlock --grace 0"))' "$work/hyprland.lua"; then
    if grep -Eq 'bind.*\+ L"' "$work/hyprland.lua"; then echo 'STOP: possible existing lock binding'; exit 1; fi
    printf '\n%s\n' 'hl.bind(mod .. " + L", hl.dsp.exec_cmd("hyprlock --grace 0"))' >> "$work/hyprland.lua"
fi
luac -p "$work/hyprland.lua"
Hyprland --verify-config --config "$work/hyprland.lua"
install -m 644 "$work/background.png" "$work/logo.png" "$assets/"
install -m 644 "$work/hyprlock.conf" "$work/hyprland.lua" "$dir/"
sig=$(systemctl --user show-environment | sed -n 's/^HYPRLAND_INSTANCE_SIGNATURE=//p')
[[ -n "$sig" ]]
hyprctl -i "$sig" reload
hyprctl -i "$sig" configerrors
echo "BACKUP=$backup"
echo HYPRLOCK_PERSISTENT_CONFIG=DEPLOYED
