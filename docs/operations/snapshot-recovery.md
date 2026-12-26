# Btrfs Snapshot and Recovery

## Objective

Qualify Snapper before desktop installation. Plan manual snapshots, timeline snapshots, package transaction pre/post snapshots, bounded retention and cleanup, and a tested recovery procedure. Snapshots are not external backups. Separate subvolumes and the separate boot filesystem require explicit recovery coverage; root snapshots alone do not restore kernel artifacts or all user data.

## Read-only preflight

```bash
sudo btrfs subvolume list -t /
sudo btrfs subvolume get-default /
findmnt -t btrfs -o TARGET,FSTYPE,OPTIONS
sudo btrfs filesystem usage /
sudo btrfs qgroup show /
if [ -e /.snapshots ]; then sudo ls -ld /.snapshots; else echo SNAPSHOT_DIRECTORY=ABSENT; fi
pacman -Q snapper snap-pac grub-btrfs 2>/dev/null
systemctl list-timers --all --no-pager | grep -Ei 'snapper|btrfs'
```

Missing packages, disabled quotas and absent timers are acceptable discovery results. Do not enable quotas, create subvolumes, or install packages until the existing layout has been reviewed. Decide snapshot placement, retention and boot artifact consistency before enabling automation. Full root rollback must account for the existing explicit root subvolume selection and separate boot filesystem. External backup and recovery testing remain pending.
