# Hypridle corrected preview acceptance

Operator-reported QA: PASS (7/7). Explicit graphical session context corrected the SSH-session D-Bus subscription. Automatic lock at 30 seconds, display off at 60 seconds, input wake, continued lock, successful authentication and desktop/VNC restoration accepted. No raw runtime identifiers retained.

## Controlled suspend baseline

Wait for the temporary idle preview to finish. Save work, ensure physical access and keep AC power connected. Lock using Super+L and physically verify the lock screen before requesting `sudo systemctl suspend` over SSH. Wake physically and verify authentication remains required, then inspect kernel sleep entry/exit, ACPI errors and system/user service health. This tests manually prelocked suspend only, not automatic lock-before-sleep. Automatic suspend and production idle service remain disabled until separate validation. No PAM or logind changes.
