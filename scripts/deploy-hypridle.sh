#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
[[ $(id -u) != 0 ]]
! pgrep -u "$(id -u)" -x hypridle
! pgrep -u "$(id -u)" -x hyprlock
! systemctl --user is-active --quiet oxy7-hypridle-preview.service
[[ $(systemctl --user is-enabled hypridle.service || true) == disabled ]]
systemctl --user is-active --quiet graphical-session.target
bash -n "$root/scripts/start-hypridle-session.sh"
backup=$(mktemp -d "$HOME/.oxy7-hypridle-backup.XXXXXX")
chmod 700 "$backup"
paths=(.config/hypr/hypridle.conf .local/lib/oxy7/start-hypridle-session.sh .config/systemd/user/hypridle.service.d/90-oxy7-session.conf)
for p in "${paths[@]}"; do
    if [[ -e "$HOME/$p" || -L "$HOME/$p" ]]; then
        mkdir -p "$backup/$(dirname "$p")"
        cp -a "$HOME/$p" "$backup/$p"
    fi
done
echo "Backup: $backup"
rollback() {
    systemctl --user disable --now hypridle.service || true
    for p in "${paths[@]}"; do
        rm -f "$HOME/$p"
        if [[ -e "$backup/$p" || -L "$backup/$p" ]]; then cp -a "$backup/$p" "$HOME/$p"; fi
    done
    systemctl --user daemon-reload
    echo HYPRIDLE_DEPLOYMENT_ROLLED_BACK
}
trap rollback ERR
install -Dm600 "$root/configs/hypr/hypridle.conf" "$HOME/${paths[0]}"
install -Dm700 "$root/scripts/start-hypridle-session.sh" "$HOME/${paths[1]}"
install -Dm644 "$root/configs/systemd/user/hypridle.service.d/90-oxy7-session.conf" "$HOME/${paths[2]}"
systemctl --user daemon-reload
systemctl --user start hypridle.service
sleep 3
systemctl --user is-active --quiet hypridle.service
pid=$(systemctl --user show hypridle.service -p MainPID --value)
[[ "$pid" != 0 ]]
tr '\0' '\n' < "/proc/$pid/environ" | grep '^XDG_SESSION_ID='
systemctl --user enable hypridle.service
trap - ERR
echo HYPRIDLE_DEPLOYMENT=PASS
