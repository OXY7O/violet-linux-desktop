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

## Preflight acceptance and proposed topology

Existing root, home, log and package-cache subvolumes are separately mounted. Default subvolume is the top-level filesystem. Compression is enabled, metadata uses DUP, data uses SINGLE, and available capacity is sufficient. Quotas are disabled; no snapshot directory, packages or timers were reported. Preflight: PASS.

Propose a dedicated top-level @snapshots subvolume mounted at /.snapshots. Preserve the existing layout and default subvolume. Root snapshots exclude separate home, log, package cache and nested portable/machine subvolumes. The separate VFAT boot filesystem requires coordinated kernel/initramfs recovery. Do not enable automated package snapshots until this recovery boundary is addressed.

Proposed retention: hourly 4, daily 7, weekly 2, monthly 1, yearly 0, number limit 10, important limit 5. Timeline and cleanup timers are planned, quotas remain disabled, home snapshots and GRUB snapshot integration are deferred. Count-based retention does not enforce a disk-space ceiling; monitor free space. External backup remains pending.

## Initial package installation

```bash
sudo pacman -Syu --needed snapper
snapper --version
pacman -Q snapper
sudo snapper list-configs
systemctl list-unit-files 'snapper*' --no-pager
sudo btrfs device stats /
if [ -e /.snapshots ]; then sudo ls -ld /.snapshots; else echo SNAPSHOT_DIRECTORY=ABSENT; fi
```

Stop on installation errors. Do not create a Snapper configuration, enable timers or create subvolumes yet. Review package readback and any changes caused by the full system upgrade, including kernel updates, before configuring the dedicated snapshot mount. Installation and recovery tests remain pending.
