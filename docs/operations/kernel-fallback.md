# Linux LTS Kernel and GRUB Fallback

## Objective

Retain the existing primary kernel and bootloader while qualifying an additional LTS kernel. Both kernels share the installed root filesystem. A fallback kernel is not a backup or snapshot.

## Pre-installation gate

```bash
sudo sshd -T | grep -Ei '^(permitrootlogin|pubkeyauthentication|passwordauthentication) '
uname -r
pacman -Q linux grub intel-ucode
findmnt /boot
df -h /boot
ls -lh /boot
sudo grub-script-check /boot/grub/grub.cfg
grep -E '^GRUB_(DEFAULT|TIMEOUT|TIMEOUT_STYLE|DISABLE_SUBMENU)=' /etc/default/grub
```

Confirm the intended boot filesystem is mounted, sufficient free space exists, the current GRUB configuration is valid, and SSH hardening remains effective. Review menu settings and ensure local console access before changing kernels. Do not reinstall GRUB or repartition the disk.

## Planned implementation

After the pre-installation gate passes, back up the current GRUB configuration, install linux-lts alongside linux using a full package upgrade, verify kernel and initramfs artifacts, generate and validate the GRUB configuration, and inspect entries for both kernels. Stop on any package or initramfs error. Perform controlled local-console boot tests of both kernels and verify networking and SSH after boot. Preserve the primary kernel and document rollback before rebooting.

## Status

- Primary kernel: previously observed installed.
- SSH hardening persistence: pending confirmation following rollback.
- Pre-installation gate: pending.
- LTS installation, GRUB menu validation and boot tests: not executed.

Publish only sanitized evidence in accordance with the public repository policy.

## Boot readiness and installation procedure

Boot mount, available capacity, primary kernel artifacts and visible GRUB menu were observed. No GRUB syntax errors were reported. SSH policy persistence remains unverified; confirm effective policy and independent key-only access before proceeding. Ensure physical console access.

```bash
sudo cp -a /boot/grub/grub.cfg "/boot/grub/grub.cfg.backup-$(date +%Y%m%d-%H%M%S)"
sudo cp -a /etc/default/grub "/etc/default/grub.backup-$(date +%Y%m%d-%H%M%S)"
sudo pacman -Syu --needed linux-lts
```

Stop on package or initramfs errors. Retain the primary kernel. Headers are not required unless an external module build requires them.

```bash
pacman -Q linux linux-lts
ls -lh /usr/lib/modules/
ls -lh /boot/vmlinuz* /boot/initramfs*
df -h /boot
```

After successful artifact validation:

```bash
sudo grub-mkconfig -o /boot/grub/grub.cfg
sudo grub-script-check /boot/grub/grub.cfg && echo GRUB_SYNTAX=PASS
sudo grep -E '^[[:space:]]*(menuentry|submenu|linux[[:space:]])' /boot/grub/grub.cfg
```

Do not reboot until both kernel entries and the intended default have been verified. A numeric default index can select a different kernel after regeneration. Installation and boot qualification remain pending operator evidence.

## Installation acceptance and default selection

Both kernel packages, module directories, kernel images and initramfs artifacts were observed. LTS initramfs generation and GRUB syntax validation passed. Boot capacity remains sufficient. Both kernel entries are present. The generated top-level entry selects LTS, so the numeric default of zero does not preserve the intended primary kernel.

After confirming the exact submenu and entry titles in the generated configuration, select the primary kernel explicitly:

```bash
sudo sed -i 's|^GRUB_DEFAULT=.*|GRUB_DEFAULT="Advanced options for Arch Linux>Arch Linux, with Linux linux"|' /etc/default/grub
sudo grub-mkconfig -o /boot/grub/grub.cfg
sudo grub-script-check /boot/grub/grub.cfg && echo GRUB_SYNTAX=PASS
grep '^GRUB_DEFAULT=' /etc/default/grub
sudo grep -E '^[[:space:]]*set default=' /boot/grub/grub.cfg
```

Review the generated default and both entries before rebooting. Use the local console to select LTS manually for qualification, then reboot to the primary default. After each boot check uname -r, systemctl --failed, NetworkManager and sshd active status, internet connectivity and independent SSH key login. Keep the installation USB available. Do not remove either kernel. Default selection and runtime tests remain pending. An os-prober warning is not a blocker for a confirmed single-OS installation; a generated firmware settings entry does not establish actual firmware boot mode.

## Explicit default validation and LTS boot qualification

Generated GRUB syntax and explicit primary kernel default: PASS. The conditional next_entry assignment is normal. Runtime boot selection remains unverified.

With physical console access, inspect the GRUB environment and optionally request a one-time LTS boot:

```bash
sudo grub-editenv /boot/grub/grubenv list
sudo grub-reboot "Advanced options for Arch Linux>Arch Linux, with Linux linux-lts"
sudo grub-editenv /boot/grub/grubenv list
```

Verify next_entry matches the intended LTS entry. If the environment is unavailable or the command fails, use manual GRUB menu selection instead. A successful environment write from Linux does not prove GRUB can clear next_entry at boot. Keep console access and check the environment after boot; if next_entry remains, clear it with sudo grub-editenv /boot/grub/grubenv unset next_entry before testing the permanent default.

```bash
sudo reboot
```

Reconnect using the enrolled SSH key and run:

```bash
uname -r
if [ -d /sys/firmware/efi ]; then echo UEFI; else echo "Legacy BIOS"; fi
systemctl --failed
systemctl is-active NetworkManager sshd
ping -c 3 archlinux.org
findmnt -no FSTYPE,OPTIONS /
sudo btrfs device stats /
zramctl
swapon --show
lspci -nnk | grep -A 3 -Ei 'vga|3d|display'
sudo sshd -T | grep -Ei '^(permitrootlogin|pubkeyauthentication|passwordauthentication) '
sudo grub-editenv /boot/grub/grubenv list
```

Confirm the running kernel is LTS, network reconnects without manual intervention, and storage, swap and SSH remain functional. Review results before the second reboot. Both runtime boot tests remain pending.

## LTS runtime acceptance

LTS kernel boot: PASS. Legacy BIOS, zero failed systemd units, active NetworkManager and sshd, successful internet ping, writable compressed Btrfs root, zero Btrfs device error counters, active ZRAM swap, i915 kernel driver binding and effective SSH root/password restrictions were observed. The one-time GRUB selection was consumed (next_entry empty). Mesa acceleration has not been tested. Independent client authentication method and unattended Wi-Fi reconnection were not explicitly evidenced in this output.

## Primary default boot qualification

With local console access available, reboot normally without manually selecting a menu entry:

```bash
sudo reboot
```

Reconnect using the enrolled key and repeat the runtime checks in the LTS qualification procedure, including effective SSH settings and GRUB environment. Verify that the running kernel is the installed rolling kernel rather than LTS. Confirm Wi-Fi reconnected without manual intervention and repeat the password-only rejection test. Primary default boot and final acceptance remain pending.

## Final dual-kernel acceptance

Primary rolling kernel default boot: PASS. Both kernels passed runtime checks for systemd health, network connectivity, SSH service and effective security policy, writable Btrfs root, zero device error counters, ZRAM and i915 binding. The GRUB one-time entry was consumed and the permanent default booted successfully. No further kernel reboot is required for this milestone. Independent post-reboot SSH client tests and unattended Wi-Fi reconnection are not explicitly evidenced; Mesa acceleration is outside this acceptance scope.
