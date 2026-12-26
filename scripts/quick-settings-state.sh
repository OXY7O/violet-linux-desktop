#!/usr/bin/env bash
set -euo pipefail
if busctl --user --no-pager status org.oxy7.QuickSettingsPreview >/dev/null 2>&1; then
    printf '%s\n' '{"text":"","class":"active"}'
else
    printf '%s\n' '{"text":"","class":"inactive"}'
fi
