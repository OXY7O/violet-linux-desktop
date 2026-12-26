# System Baseline and Hardware Assessment

## Purpose

Assess a minimal Arch installation before hardening, recovery configuration and desktop deployment. Run the following commands locally or through a verified SSH session. Keep raw output private.

## Read-only assessment

```bash
cat /etc/os-release
uname -r
if [ -d /sys/firmware/efi ]; then echo UEFI; else echo "Legacy BIOS"; fi
lscpu
free -h
lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS
swapon --show
zramctl
lspci -nnk | grep -A 4 -Ei 'vga|3d|display'
systemctl --failed
```

## Sanitized validation checkpoint

| Check | Result |
| --- | --- |
| Installed Arch Linux and x86_64 architecture | PASS |
| Boot mode identified | PASS |
| Root filesystem and separate boot mount identified | PASS |
| Btrfs subvolume layout | PASS |
| Compressed swap active | PASS |
| Graphics kernel driver bound | PASS |
| Systemd failed units | PASS (none reported) |
| CPU mitigation completeness | REVIEW (reported residual exposure) |
| Disk health and filesystem integrity | PENDING |
| Userspace graphics acceleration | PENDING |
| LTS kernel and fallback boot | PENDING |
| Backup and snapshot recovery | PENDING |

Do not publish raw hardware inventory, exact device identifiers, hostnames, addresses, or console screenshots. The checkpoint records observed results, not full hardware qualification.

## Baseline decisions

- Retain the working boot mode and bootloader; do not convert to UEFI as part of desktop setup.
- Retain Btrfs and existing compressed swap configuration until measurements justify changes.
- Evaluate an LTS fallback kernel, available boot space and bootloader configuration before installation.
- Evaluate Snapper and external backup/restore independently. Snapshots are not backups.
- Retain the detected kernel graphics driver. Qualify Mesa/EGL and the Wayland compositor on the actual machine; a bound kernel driver does not prove userspace acceleration.
- Prefer a lightweight Hyprland configuration without blur, heavy shadows or complex animations. Evaluate Sway only if Hyprland qualification fails; no compositor change is authorized by this document.
- Keep NetworkManager and OpenSSH. Establish and test key authentication before disabling password login.
- Review microcode and CPU mitigation status; do not disable mitigations for performance.
- Treat PipeWire/WirePlumber and power management as proposed components pending qualification.

## Next read-only checks

```bash
pacman -Q linux linux-lts intel-ucode amd-ucode mesa linux-firmware
df -h / /boot
findmnt -no FSTYPE,OPTIONS /
sudo btrfs filesystem usage /
sudo btrfs device stats /
lsblk -d -o NAME,ROTA,TRAN
systemctl is-enabled NetworkManager sshd
systemctl is-active NetworkManager sshd
command -v smartctl
command -v eglinfo
```

Missing packages or utilities are assessment findings, not automatic authorization to install them. Do not start disk repair, balance, scrub, kernel changes or service changes at this stage. If SMART tools are present, identify the internal disk before reading its health information; keep serial numbers and raw output private.

## Publication

Follow the [public repository policy](../security/public-repository-policy.md). Record only sanitized outcomes and generic implementation guidance.
