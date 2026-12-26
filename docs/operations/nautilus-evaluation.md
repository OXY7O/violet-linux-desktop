# Nautilus candidate evaluation

Operator selected Nautilus after reviewing the Violet concept. Retain Thunar until acceptance. Use native GTK4 and libadwaita without GNOME Shell or Plasma. Target floating 1000 x 620, native dark appearance, purple accent where supported, Violet icons, native window controls. Minimize/restore requires compositor validation; do not claim support before testing.

## Package discovery

Run `bash scripts/discover-nautilus.sh`. Review dependencies and storage before installation. Use a full synchronized upgrade; if kernel or boot changes are involved, prepare a fresh paired root/boot recovery checkpoint first. Do not change default file associations yet.

## Acceptance

Verify native Wayland, visual appearance, floating move/resize, maximize/restore, close, minimize/restore, thumbnails and file operations. Target operator rating at least 8/10. No raw workstation logs or screenshots in the public repository.
