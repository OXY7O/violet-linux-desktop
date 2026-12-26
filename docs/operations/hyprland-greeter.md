# ReGreet v8 compositor evaluation

The compact cursor preview failed visual acceptance. Keep the working Cage deployment as fallback. Evaluate a dedicated Hyprland configuration without desktop shortcuts, user services, or application launchers. Run scripts/check-hyprland-greeter.sh over SSH from the existing desktop session. This only checks configuration and prerequisites; it does not launch a compositor or change greetd.

Next gate: verify the installed Lua startup and exit APIs, then test a root-owned greeter launcher under the greeter account with isolated runtime and configuration, explicit session cleanup and physical-console recovery. Never import the greeter environment into the desktop user manager. Preserve PAM and the existing session selector. Do not enable the candidate until the launcher lifecycle and rollback are defined. Physical login, logout, cursor appearance and resource usage remain unverified.
