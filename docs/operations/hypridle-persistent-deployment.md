# Persistent idle deployment

Run bash scripts/deploy-hypridle.sh from the feature checkout with an unlocked active local Wayland session. The script backs up existing user files, uses the packaged service with a user drop-in, and rolls back on deployment errors. No package or system policy changes.

Check verbose startup logs for lock-notify sleep inhibition, correct graphical session binding, and 300/600 second listeners. Test logind lock, verify the lock client belongs to the graphical session rather than the idle service, then unlock. The display-off guard uses compositor monitor diagnostics; it is not a stable protocol API and requires runtime acceptance. Sleep inhibition is bounded by logind's delay timeout, not an absolute security guarantee. Automatic suspend remains disabled. Reboot persistence and automatic lock-before-sleep remain acceptance gates.

## Deployment evidence

PASS: backup created, packaged service enabled and active, dynamic local graphical session binding, matching D-Bus session, idle and lock notifier protocols bound, two production rules loaded, lock-notify sleep inhibition initialized and delay inhibitor acquired, zero failed system/user units. Automatic suspend is not configured. Production idle timing, lock process isolation, automatic lock-before-sleep and reboot persistence remain pending. No raw host logs retained.

## Production idle acceptance

Runtime PASS: persistent daemon active with zero restarts at test start; automatic lock observed at the first checkpoint, lock client in the graphical session scope rather than the idle service, display off at the second checkpoint with compositor lock retained. Observation window 615 seconds. Exact event timestamps and explicit post-wake visual report are not recorded. Automatic lock-before-sleep and reboot persistence remain pending. No raw host identifiers retained.
