# Graphical Polkit agent discovery

Inspect the existing hyprpolkitagent package, user service and running processes before enabling anything. Run `pacman -Q hyprpolkitagent polkit`, `pacman -Ql hyprpolkitagent | grep -E '(service|/bin/|/libexec/)'`, `systemctl --user list-unit-files '*polkit*'`, and `systemctl --user status hyprpolkitagent.service --no-pager`. Do not start a second agent or weaken authorization policy. Validate graphical authentication in the active local session before making startup persistent.
