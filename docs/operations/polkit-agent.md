# Graphical Polkit agent discovery

Inspect the existing hyprpolkitagent package, user service and running processes before enabling anything. Run `pacman -Q hyprpolkitagent polkit`, `pacman -Ql hyprpolkitagent | grep -E '(service|/bin/|/libexec/)'`, `systemctl --user list-unit-files '*polkit*'`, and `systemctl --user status hyprpolkitagent.service --no-pager`. Do not start a second agent or weaken authorization policy. Validate graphical authentication in the active local session before making startup persistent.

## Runtime acceptance

Discovery confirmed installed packages, active system Polkit, inactive disabled user agent and no detected duplicate. Inspect `systemctl --user cat hyprpolkitagent.service` and verify `hyprland-session.target` is active. Start the existing user service with `systemctl --user start hyprpolkitagent.service`. Inspect status and recent journal. From a terminal launched inside the graphical session, run `pkexec /usr/bin/id -u`; verify graphical authentication and output 0, then test cancellation separately if authentication is requested. Do not change authorization policy or enable persistence before acceptance. Stop the user service to roll back the trial.
