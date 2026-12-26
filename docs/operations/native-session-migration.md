# Native session migration

Discovery reported one process per component, active graphical and Hyprland targets, session environment present, no failed user units. Native Waybar, Hyprpaper and Mako definitions use graphical-session.target; all required configs present. Migrate these three services with rollback to prior launch methods on failure. Polkit autostart is separate because the supplied unit output was truncated. Preserve portal, WayVNC and SSH. Visual QA and session restart remain pending.
