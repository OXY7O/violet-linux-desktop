# Superseded candidate

Nautilus was selected instead of Dolphin. No Dolphin installation was reported. See [Nautilus evaluation](nautilus-evaluation.md).

# Dolphin candidate evaluation

Thunar visual acceptance was rejected (1/10). Evaluate Dolphin with Qt6 and Breeze, without installing the Plasma desktop. Retain Thunar and existing default associations until acceptance. Hybrid window management remains the target, not a verified capability. Qt Wayland client decorations and minimize/restore behavior require separate testing; do not assume Dolphin provides them under Hyprland.

## Stage 1: read-only package discovery

```bash
for pkg in dolphin qt6-wayland breeze qt6ct; do
  LC_ALL=C pacman -Si "$pkg" | grep -E '^(Repository|Name|Version|Depends On|Download Size|Installed Size) *:'
done
pacman -Q linux linux-lts
```

Review dependency and transaction scope before installation. Use a full synchronized upgrade, not a partial upgrade; if kernel or boot changes are involved, create a fresh paired root/boot recovery checkpoint first. Do not install Plasma or replace default file manager yet.

## Acceptance

Validate native Wayland, window decorations, floating move/resize, maximize/restore, minimize/restore, file operations, previews, resource use, and Violet appearance. Record actual results. No public raw workstation logs or screenshots.
