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
