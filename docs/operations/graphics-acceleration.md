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

## Preflight acceptance and package selection

Native i915 binding, DRM card and render node availability, and internal display detection passed. No GPU-related warnings were observed in the supplied filtered output. Graphics userspace packages were absent. Wireless regulatory database and Bluetooth firmware warnings were observed; the latter is deferred to peripheral qualification.

Select Mesa, diagnostic utilities, legacy Intel VA-API support, Wayland libraries and the wireless regulatory database. Defer Vulkan, newer Intel media driver, legacy Xorg DDX, Xorg server and display manager. Runtime renderer and compositor compatibility are not yet proven.

```bash
sudo pacman -Syu --needed mesa mesa-utils libva-intel-driver libva-utils wayland wireless-regdb
```

Review the transaction at the confirmation prompt before accepting. If kernel or boot-changing packages are included, decline and create a fresh coordinated recovery checkpoint before proceeding. If declining after repository synchronization, do not install packages using a partial upgrade; resume with a full system upgrade. Package availability and transaction execution remain pending. Do not publish raw hardware identifiers or logs.

## Installation evidence and renderer qualification

Operator output showed successful initramfs generation for both existing kernel versions and the fontconfig cache update hook. Complete package readback and hardware acceleration remain pending. Preserve the earlier paired checkpoint; regenerated boot artifacts may differ from it.

```bash
pacman -Q mesa mesa-utils libva-intel-driver libva-utils wayland wireless-regdb
ls -lh /usr/lib/dri/crocus_dri.so /usr/lib/dri/i965_drv_video.so
pacman -Q linux linux-lts intel-ucode
systemctl --failed
EGL_PLATFORM=surfaceless eglinfo -B
vainfo --display drm --device /dev/dri/renderD128
ls -lh /boot/vmlinuz* /boot/initramfs*
sudo grub-script-check /boot/grub/grub.cfg && echo GRUB_SYNTAX=PASS
sudo snapper -c root list
sudo btrfs device stats /
```

Adjust the render node to the discovered device on other installations. Expect Crocus hardware rendering and legacy i965 VA-API support; inspect surfaceless and device EGL results rather than treating absent X11 or Wayland sessions as GPU failures. Software-only rendering is not acceptance. GBM and local compositor qualification remain separate. Do not reboot or install the compositor until evidence is reviewed. Do not publish raw hardware or runtime logs.

## Hardware acceleration acceptance

All six selected packages were present. EGL surfaceless and hardware device initialization reported native Intel rendering, OpenGL 4.2, OpenGL ES 3.0 and EGL 1.5. The legacy i965 VA-API driver initialized successfully and advertised H.264 and MPEG-2 decode/encode, VC-1 and JPEG decode. Actual media playback is untested. A separate software renderer was enumerated; hardware rendering was independently observed. GBM card access was denied in the remote session; local active seat qualification remains pending. Do not weaken DRM permissions to bypass seat management. Both kernel versions remained unchanged, initramfs was regenerated, GRUB syntax passed, no failed units were reported and Btrfs counters remained zero. Hardware graphics qualification: PASS; compositor and local GBM/KMS qualification pending.
