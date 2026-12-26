# Graphics Acceleration Qualification

## Scope

Qualify native DRM, Mesa hardware acceleration, EGL and GBM before installing Hyprland. For legacy Intel Ivy Bridge graphics, Mesa Crocus is the proposed OpenGL driver; actual renderer and compositor compatibility require runtime evidence. Vulkan is not a prerequisite for this qualification. Do not force software rendering or install a display manager before assessment. Keep the existing recovery checkpoint and create a coordinated checkpoint before kernel-changing package transactions.

## Read-only preflight

```bash
lspci -nnk -d ::0300
ls -l /dev/dri/
for CARD in /sys/class/drm/card[0-9]; do
 [ -e "$CARD/device/driver" ] || continue
 echo "$(basename "$CARD"): $(basename "$(readlink -f "$CARD/device/driver")")"
done
lsmod | grep -E '^(i915|drm|ttm|video)'
for STATUS in /sys/class/drm/card*-*/status; do
 [ -f "$STATUS" ] || continue
 printf '%s: ' "$(basename "$(dirname "$STATUS")")"
 cat "$STATUS"
done
pacman -Q mesa mesa-utils libglvnd libdrm wayland vulkan-intel intel-media-driver libva-intel-driver 2>/dev/null
sudo journalctl -k -b -p warning --no-pager | grep -Ei 'i915|drm|gpu|firmware' || true
echo "${XDG_SESSION_TYPE:-unset}"
```

Missing packages are acceptable at discovery. Review DRM nodes, connector state and kernel warnings. Do not publish raw hardware inventory or logs. SSH session type does not establish local desktop capability. Installation and renderer qualification remain pending.
