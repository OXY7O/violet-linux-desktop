# Native window controls

Enable Thunar misc-use-csd via xfconf, request GTK minimize/maximize/close buttons, and enable Hyprland border resize. Run bash scripts/deploy-window-controls.sh, reload Hyprland and reopen Thunar from the graphical session after closing active transfers. Test floating mode with Super+V. Minimize/restore semantics and default floating rules remain unverified and are not implemented by this change. Existing user configuration is backed up. GTK4 is not required.
