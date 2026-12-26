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
