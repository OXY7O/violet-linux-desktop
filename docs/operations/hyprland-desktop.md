# Minimal Hyprland Desktop

Qualify a local active TTY session with systemd-logind before starting the compositor. Use native Mesa rendering and a minimal configuration with expensive visual effects disabled. Do not weaken DRM permissions or force software rendering. Keep SSH available for diagnosis. No display manager yet.

## Read-only preflight

```bash
systemctl is-active systemd-logind
loginctl list-sessions
loginctl seat-status seat0
pacman -Si hyprland kitty xdg-desktop-portal-hyprland xdg-desktop-portal-gtk polkit ttf-dejavu | grep -E '^(Repository|Name|Version|Installed Size)[[:space:]]*:'
df -h / /boot
free -h
```

Proposed packages: Hyprland, Kitty, Hyprland and GTK desktop portals, polkit framework and baseline fonts. Dependencies are resolved by Pacman. A graphical polkit authentication agent is a later desktop integration requirement. Package availability and local compositor compatibility remain unverified. Review transaction and create a fresh coordinated recovery checkpoint before installation. Do not publish raw session or hardware identifiers.
