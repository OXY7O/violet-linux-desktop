# Recovering Network Connectivity on a Minimal Arch Linux Installation

## Purpose

Recover an installed Arch Linux system that detects a wireless interface but lacks NetworkManager, iwd or wpa_supplicant. Use an Arch installation USB and arch-chroot to install missing packages without reinstalling, formatting or repartitioning.

## 0. Diagnose the installed system

Run locally before choosing recovery:

```bash
findmnt -no SOURCE,FSTYPE /
ip -br link
pacman -Q networkmanager iwd wpa_supplicant dhcpcd openssh git
command -v iwctl
command -v wpa_supplicant
command -v nmcli
lspci -nnk | grep -A 4 -Ei 'network|wireless'
rfkill list
```

Some diagnostic utilities may be absent on a minimal installation. A detected wireless interface alone does not establish WPA authentication or internet connectivity. If blocked, unblock Wi-Fi with sudo rfkill unblock wifi (when available), and bring the detected interface up with sudo ip link set INTERFACE up. If no supplicant is installed, use a working wired connection, USB tethering, or the Live USB procedure below. Packages available on the ISO are not necessarily installed on the internal disk.

## 1. Boot the installation media

Boot the official Arch ISO. The root@archiso prompt identifies the live environment, not the installed system. Do not run archinstall.

## 2. Connect the live environment to Wi-Fi

```bash
iwctl
```

Inside iwctl:

```text
device list
station wlan0 scan
station wlan0 get-networks
station wlan0 connect "YOUR_SSID"
exit
```

Replace wlan0 with the detected interface. Enter the passphrase interactively; never include it in command arguments or public logs.

```bash
ping -c 3 archlinux.org
```

## 3. Identify the installed disk

```bash
lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS
```

The following commands are examples for an unencrypted Btrfs installation with a separate VFAT boot partition. Replace device names only after verifying the installed disk. Do not select the installation USB. For encrypted volumes, LVM or other layouts, adapt the procedure before proceeding.

## 4. Inspect Btrfs subvolumes

```bash
mount -o ro,subvolid=5 /dev/sdX2 /mnt
btrfs subvolume list /mnt
ls -la /mnt
umount /mnt
```

The example layout uses @, @home, @log and @pkg. Do not assume these names exist on every installation.

## 5. Mount the installed system

```bash
mount -o subvol=@ /dev/sdX2 /mnt
cat /mnt/etc/os-release
cat /mnt/etc/fstab
```

Confirm the installed OS and match each device and subvolume to fstab. Stop if the layout differs. For the example layout only:

```bash
mount -o subvol=@home /dev/sdX2 /mnt/home
mount -o subvol=@log /dev/sdX2 /mnt/var/log
mount -o subvol=@pkg /dev/sdX2 /mnt/var/cache/pacman/pkg
mount /dev/sdX1 /mnt/boot
findmnt -R /mnt
```

The boot mount point must match fstab; other systems may use /efi or /boot/efi. Mount all required filesystems before updating packages, particularly the kernel. Do not modify fstab or reinstall the bootloader for this recovery.

## 6. Enter chroot and install packages

```bash
arch-chroot /mnt
ping -c 3 archlinux.org
pacman -Syu --needed networkmanager openssh git
```

Use a full upgrade rather than a partial upgrade. Review the transaction and stop on errors, including kernel or initramfs generation failures. Service reload hooks may be skipped normally inside chroot.

```bash
pacman -Q networkmanager openssh git
systemctl enable NetworkManager
systemctl enable sshd
systemctl is-enabled NetworkManager sshd
ls -lh /boot
```

Both services should report enabled. Enabling is not the same as starting them; runtime validation occurs after reboot. Check that the installed kernel and initramfs are present on the intended boot filesystem.

## 7. Return to the installed system

Only after successful package and mount validation:

```bash
exit
umount -R /mnt
reboot
```

Remove the installation media when appropriate and boot the internal disk. Stop if unmounting fails; do not force unmount.

## 8. Configure persistent Wi-Fi

Log in locally and run:

```bash
sudo nmtui
```

Choose Activate a connection, select the wireless network and enter its passphrase interactively.

```bash
systemctl is-active NetworkManager sshd
nmcli device status
ip -br address
ip route
getent ahostsv4 archlinux.org
ping -c 3 archlinux.org
```

Keep network details local. Avoid competing network managers.

## 9. Verify SSH from a trusted LAN

```bash
sudo ss -lntp 'sport = :22'
sudo ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
```

Verify the host fingerprint locally before accepting it on the client. Example using a documentation-only address:

```bash
ssh operator@192.0.2.10
```

Use the actual local account and address privately. Do not expose SSH to the internet. Follow the [first-boot guide](first-boot.md) for public-key authentication and subsequent hardening.

From a Windows PowerShell terminal or MobaXterm, connect using the same SSH command. After login, run:

```bash
uname -r
uptime
```

## Validation checkpoint

| Check | Status |
| --- | --- |
| Live USB Wi-Fi and internet | PASS |
| Installed filesystem and Btrfs layout inspected | PASS |
| Root and auxiliary subvolumes mounted | PASS |
| Package transaction and initramfs generation | PASS (observed console completion) |
| NetworkManager and SSH enablement | PASS (observed symlink creation) |
| Explicit package and enablement readback | PASS (console evidence) |
| Kernel and initramfs present in boot directory | PASS |
| Recursive unmount | PASS (no error observed) |
| Installed-system reboot and local login | PASS |
| NetworkManager and SSH runtime services | PASS (both active) |
| Wi-Fi interface and IPv4 address | PASS |
| DNS and internet connectivity | PASS (3/3 ICMP replies, zero packet loss) |
| SSH remote login | PASS (operator confirmation) |
| Wi-Fi automatic reconnect after another reboot | NOT TESTED |
| SSH host fingerprint verification and key-only hardening | NOT VERIFIED |

This checkpoint records a sanitized operator-assisted recovery, not a claim of complete workstation acceptance. Follow the [public repository policy](../security/public-repository-policy.md). Never publish raw screenshots, actual network identifiers, UUIDs, credentials or machine-specific inventory.

## References

- [ArchWiki: Installation guide](https://wiki.archlinux.org/title/Installation_guide)
- [ArchWiki: Chroot](https://wiki.archlinux.org/title/Chroot)
- [ArchWiki: NetworkManager](https://wiki.archlinux.org/title/NetworkManager)
