#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ $(id -u) != 0 ]] || exit 1
source_sha=0e4492994e211b9af9365f16a9fda35d32e106bb
work=$(mktemp -d "$HOME/.oxy7-polkit-baseline.XXXXXX")
echo "Workspace: $work"
git clone --no-checkout https://github.com/hyprwm/hyprpolkitagent.git "$work/source"
git -C "$work/source" checkout --detach "$source_sha"
[[ $(git -C "$work/source" rev-parse HEAD) == "$source_sha" ]]
cmake -S "$work/source" -B "$work/build" -DCMAKE_BUILD_TYPE=Release
cmake --build "$work/build" --parallel 2
test -x "$work/build/hyprpolkitagent"
git -C "$work/source" diff --exit-code
systemctl --user is-active hyprpolkitagent.service
echo "UPSTREAM_SHA=$source_sha"
echo "POLKIT_BASELINE_BUILD=PASS"
