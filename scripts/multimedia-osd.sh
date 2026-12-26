#!/usr/bin/env bash
set -euo pipefail
runtime="${XDG_RUNTIME_DIR:?}/oxy7-osd"
umask 077
mkdir -p "$runtime"
exec 9>"$runtime/lock"
flock 9
case "${1:-}" in
  volume-up) wpctl set-volume -l 1 @DEFAULT_AUDIO_SINK@ 5%+; kind=speaker ;;
  volume-down) wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%-; kind=speaker ;;
  speaker-mute) wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle; kind=speaker ;;
  mic-mute) wpctl set-mute @DEFAULT_AUDIO_SOURCE@ toggle; kind=mic ;;
  brightness-up) brightnessctl -d intel_backlight set 5%+ >/dev/null; kind=brightness ;;
  brightness-down)
    current=$(brightnessctl -d intel_backlight get)
    max=$(brightnessctl -d intel_backlight max)
    [[ $current =~ ^[0-9]+$ && $max =~ ^[1-9][0-9]*$ ]] || exit 1
    step=$(( (max + 10) / 20 ))
    floor=$(( (max + 19) / 20 ))
    target=$(( current - step ))
    if (( current > floor )); then
      if (( target < floor )); then target=$floor; fi
      brightnessctl -d intel_backlight set "$target" >/dev/null
    fi
    kind=brightness ;;
  *) exit 2 ;;
esac
# Do not change lock-screen policy or display OSD when lock state is uncertain.
monitors=$(hyprctl monitors) || exit 0
if grep -qi 'solitaryBlockedBy:.*session lock' <<< "$monitors"; then exit 0; fi
if pgrep -u "$(id -u)" -x hyprlock >/dev/null; then exit 0; fi
hints=()
case "$kind" in
  brightness)
    current=$(brightnessctl -d intel_backlight get)
    max=$(brightnessctl -d intel_backlight max)
    value=$(( (current * 100 + max / 2) / max ))
    summary="Brightness $value%"; icon=display-brightness
    hints=(-h "int:value:$value") ;;
  speaker|mic)
    if [[ $kind == speaker ]]; then target=@DEFAULT_AUDIO_SINK@; else target=@DEFAULT_AUDIO_SOURCE@; fi
    state=$(wpctl get-volume "$target")
    if [[ $kind == mic ]]; then
      if [[ $state == *'[MUTED]'* ]]; then summary='Microphone Muted'; icon=microphone-sensitivity-muted
      else summary='Microphone Active'; icon=microphone-sensitivity-high; fi
    elif [[ $state == *'[MUTED]'* ]]; then summary='Speaker Muted'; icon=audio-volume-muted
    else
      value=$(awk '{printf "%d", $2*100+0.5}' <<< "$state")
      summary="Volume $value%"; icon=audio-volume-high
      (( value <= 100 )) || value=100
      hints=(-h "int:value:$value")
    fi ;;
esac
replace=()
if [[ -r "$runtime/id" ]]; then
  read -r id < "$runtime/id" || true
  if [[ ${id:-} =~ ^[0-9]+$ ]]; then replace=(-r "$id"); fi
fi
if id=$(notify-send -p -a OXY7-OSD -e -t 1500 -i "$icon" "${hints[@]}" "${replace[@]}" "$summary"); then
  if [[ $id =~ ^[0-9]+$ ]]; then printf '%s\n' "$id" > "$runtime/id"; fi
fi
