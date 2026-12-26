# Persistent idle deployment

Run bash scripts/deploy-hypridle.sh from the feature checkout with an unlocked active local Wayland session. The script backs up existing user files, uses the packaged service with a user drop-in, and rolls back on deployment errors. No package or system policy changes.

Check verbose startup logs for lock-notify sleep inhibition, correct graphical session binding, and 300/600 second listeners. Test logind lock, verify the lock client belongs to the graphical session rather than the idle service, then unlock. The display-off guard uses compositor monitor diagnostics; it is not a stable protocol API and requires runtime acceptance. Sleep inhibition is bounded by logind's delay timeout, not an absolute security guarantee. Automatic suspend remains disabled. Reboot persistence and automatic lock-before-sleep remain acceptance gates.
