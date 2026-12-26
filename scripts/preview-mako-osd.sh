#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
target="$HOME/.config/mako/config"
backup=$(mktemp)
cp -- "$target" "$backup"
restore() {
    cat "$backup" > "$target"
    rm -f "$backup"
    makoctl reload
}
trap restore EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
if grep -Fq '[app-name="OXY7-OSD"]' "$target"; then
    echo "Existing OSD criteria; refusing preview."
    exit 1
fi
printf '\n' >> "$target"
cat "$root/configs/mako/osd-preview.conf" >> "$target"
makoctl reload
id=$(notify-send -p -a OXY7-OSD -e -t 1500 -i audio-volume-high -h int:value:65 'Volume 65%')
sleep 3
notify-send -a OXY7-OSD -e -t 1500 -r "$id" -i display-brightness -h int:value:80 'Brightness 80%'
sleep 3
notify-send -a OXY7-OSD -e -t 1500 -i audio-volume-muted 'Speaker muted'
sleep 3
notify-send -a OXY7-OSD -e -t 1500 -i microphone-sensitivity-muted 'Microphone muted'
sleep 3
notify-send -a OXY7-Preview 'Ordinary notification' 'Existing placement and style should be unchanged.'
sleep 5
echo "OSD_PREVIEW_COMPLETE"
