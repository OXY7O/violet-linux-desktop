#!/usr/bin/env bash
set -euo pipefail
if pgrep -x pkexec >/dev/null; then echo 'STOP: close pending request'; exit 1; fi
rm -f "$HOME/.config/systemd/user/hyprpolkitagent.service.d/90-oxy7-violet.conf"
bash "$(dirname "$0")/rollback-polkit-preview.sh"
