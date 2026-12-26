#!/usr/bin/env bash
set -euo pipefail
if [[ -f "${XDG_RUNTIME_DIR:?}/oxy7-quick-settings-visible" ]] && systemctl --user is-active --quiet oxy7-quick-settings-preview.service; then
    printf '%s\n' '{"text":"","class":"active"}'
else
    printf '%s\n' '{"text":"","class":"inactive"}'
fi
