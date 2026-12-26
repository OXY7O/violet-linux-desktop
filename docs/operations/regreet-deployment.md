# Persistent greeter deployment

Install the operator-approved candidate and assets under a root-owned digest-specific /opt/oxy7/regreet directory. Preserve the official package and back up greetd config. Enable without starting; reboot only with physical console access and SSH recovery. Select the plain Hyprland session first, matching the tested start-hyprland entrypoint. WayVNC starts only after desktop login. Rollback over SSH: disable greetd, restore the recorded config backup, reboot. No PAM changes. Actual login and session lifecycle pending.
