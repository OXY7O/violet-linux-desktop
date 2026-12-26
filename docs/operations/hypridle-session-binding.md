# Hypridle session binding correction

The SSH-launched preview subscribed to the SSH logind session rather than the active local Wayland session. A lock request targeting the graphical session did not launch Hyprlock. Run the bounded preview through the user systemd manager with explicit graphical XDG_SESSION_ID and Wayland environment. Verify the actual D-Bus subscription and lock event before accepting the correction. Idle notification delivery remains independently unverified. No production service activation or suspend changes.
