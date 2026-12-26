#!/usr/bin/env bash
set -euo pipefail
[[ $EUID -ne 0 ]] || { echo "Run as desktop user"; exit 1; }
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
units="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
bin="$HOME/.local/lib/violet"
install -d "$units" "$bin"
install -m 644 "$root/night-light-schedule.py" "$bin/night-light-schedule.py"
cat > "$units/violet-night-light.service" <<'EOF'
[Unit]
Description=Violet Night Light Schedule
After=hyprsunset.service
PartOf=graphical-session.target
ConditionEnvironment=HYPRLAND_INSTANCE_SIGNATURE

[Service]
Type=oneshot
ExecStart=/usr/bin/python3 %h/.local/lib/violet/night-light-schedule.py
EOF
cat > "$units/violet-night-light.timer" <<'EOF'
[Unit]
Description=Evaluate Violet Night Light Schedule
PartOf=graphical-session.target

[Timer]
OnCalendar=*-*-* *:*:00
OnActiveSec=5s
AccuracySec=1s

[Install]
WantedBy=graphical-session.target
EOF
systemctl --user daemon-reload
systemctl --user enable --now violet-night-light.timer
systemctl --user list-timers violet-night-light.timer --no-pager
