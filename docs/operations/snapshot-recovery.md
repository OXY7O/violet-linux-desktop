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

## Snapper installation acceptance and dedicated mount

Snapper 0.13.2 installed; no configurations or snapshot directory existed, timers were disabled, and all Btrfs device error counters were zero. Package installation: PASS.

Create the root configuration and inspect its initial empty snapshot subvolume:

```bash
sudo snapper -c root create-config /
sudo snapper list-configs
sudo btrfs subvolume show /.snapshots
sudo snapper -c root list
```

Stop if snapshots already exist. Keep timers disabled. Create the dedicated top-level subvolume and replace only the empty initial snapshot subvolume:

```bash
(
 set -euo pipefail
 ROOT_DEV="$(findmnt -n -o SOURCE /)"
 ROOT_DEV="${ROOT_DEV%%\[*}"
 sudo mkdir -p /mnt/oxy7-btrfs
 sudo mount -o subvolid=5 "$ROOT_DEV" /mnt/oxy7-btrfs
 trap 'sudo umount /mnt/oxy7-btrfs' EXIT
 sudo test ! -e /mnt/oxy7-btrfs/@snapshots
 sudo test -z "$(sudo ls -A /.snapshots)"
 sudo btrfs subvolume create /mnt/oxy7-btrfs/@snapshots
 sudo btrfs subvolume delete /.snapshots
 sudo mkdir -m 750 /.snapshots
)
```

Configure the persistent mount using the actual filesystem UUID locally, never publish it:

```bash
(
 set -euo pipefail
 UUID="$(findmnt -n -o UUID /)"
 test -n "$UUID"
 if findmnt --fstab --mountpoint /.snapshots >/dev/null; then exit 1; fi
 sudo cp -a /etc/fstab "/etc/fstab.backup-$(date +%Y%m%d-%H%M%S)"
 printf 'UUID=%s /.snapshots btrfs rw,relatime,compress=zstd:3,space_cache=v2,subvol=@snapshots 0 0\n' "$UUID" | sudo tee -a /etc/fstab >/dev/null
 sudo systemctl daemon-reload
 sudo mount /.snapshots
 sudo chmod 750 /.snapshots
)
```

Validate:

```bash
findmnt -no TARGET,FSTYPE,OPTIONS /.snapshots
sudo btrfs subvolume list -t /
sudo findmnt --verify
sudo stat -c '%a %U:%G %n' /.snapshots
sudo snapper list-configs
sudo snapper -c root list
sudo btrfs device stats /
```

Stop on errors; do not reboot with an invalid fstab. If the mount fails, restore the just-created fstab backup after checking no unrelated edits occurred, reload systemd, and reconcile the snapshot directory before retrying. Do not delete a populated snapshot subvolume. Dedicated mount and configuration acceptance remain pending. Do not enable timers or create snapshots until validation passes.

## Dedicated topology acceptance

Root configuration, dedicated top-level snapshot subvolume, mounted snapshot filesystem, fstab verification, root-owned mode 750 and zero device error counters were observed: PASS. Mount persistence across reboot remains untested.

## Retention and baseline qualification

Back up the root configuration and apply the proposed count-based retention:

```bash
sudo cp -a /etc/snapper/configs/root "/etc/snapper/configs/root.backup-$(date +%Y%m%d-%H%M%S)"
sudo snapper -c root set-config TIMELINE_CREATE=yes TIMELINE_CLEANUP=yes TIMELINE_MIN_AGE=1800 TIMELINE_LIMIT_HOURLY=4 TIMELINE_LIMIT_DAILY=7 TIMELINE_LIMIT_WEEKLY=2 TIMELINE_LIMIT_MONTHLY=1 TIMELINE_LIMIT_YEARLY=0 NUMBER_CLEANUP=yes NUMBER_MIN_AGE=1800 NUMBER_LIMIT=10 NUMBER_LIMIT_IMPORTANT=5 EMPTY_PRE_POST_CLEANUP=yes EMPTY_PRE_POST_MIN_AGE=1800
sudo snapper -c root get-config
sudo snapper -c root create --type single --description "OXY7 - Base System Baseline" --userdata "important=yes" --print-number
sudo snapper -c root list
sudo btrfs subvolume list -s /
sudo ls -la /.snapshots
sudo btrfs device stats /
````
The baseline has no automatic cleanup algorithm and must be reviewed manually for retention. Keep timers disabled until qualification completes. Quotas remain disabled; number limits do not cap bytes.

## Isolated file recovery test

```bash
(
 set -euo pipefail
 TEST_DIR="$(sudo mktemp -d /etc/oxy7-recovery-test.XXXXXX)"
 TEST_FILE="$TEST_DIR/probe.txt"
 printf 'OXY7_RECOVERY_TEST=ORIGINAL\n' | sudo tee "$TEST_FILE" >/dev/null
 SNAP_ID="$(sudo snapper -c root create --description "OXY7 - File Recovery Test" --cleanup-algorithm number --print-number)"
 printf 'OXY7_RECOVERY_TEST=MODIFIED\n' | sudo tee "$TEST_FILE" >/dev/null
 sudo cat "/.snapshots/$SNAP_ID/snapshot$TEST_FILE"
 sudo cp -a "/.snapshots/$SNAP_ID/snapshot$TEST_FILE" "$TEST_FILE"
 sudo grep -Fxq 'OXY7_RECOVERY_TEST=ORIGINAL' "$TEST_FILE"
 echo FILE_RECOVERY_TEST=PASS
 sudo rm "$TEST_FILE"
 sudo rmdir "$TEST_DIR"
 sudo snapper -c root delete "$SNAP_ID"
 echo TEST_CLEANUP=PASS
)
```
Stop on failure and reconcile only the test directory and identified test snapshot before retrying. Never delete the baseline as test cleanup. This verifies file-level recovery only, not bootable root rollback. Retention readback, baseline creation and recovery test remain pending operator evidence. Separate boot artifact recovery, external backup and automation remain pending.

## Baseline and file recovery acceptance

Retention configuration readback matched the proposed policy. The first important baseline snapshot was created without a cleanup algorithm. Isolated file recovery and test cleanup both returned PASS; Btrfs device error counters remained zero. Full root rollback and mount persistence remain untested.

## Paired boot recovery checkpoint design

The separate VFAT boot filesystem is not included in root snapshots. Restoring root alone after a kernel update may mismatch kernel images and modules. Propose a paired checkpoint containing a root snapshot, matching boot archive, package manifest and SHA-256 checksums. Before pairing the existing baseline, stop package changes and assess consistency:

```bash
sudo btrfs property get -ts /.snapshots/1/snapshot ro
sudo diff -qr /.snapshots/1/snapshot/var/lib/pacman/local /var/lib/pacman/local && echo PACKAGE_DATABASE_MATCH=PASS
sudo diff -qr /.snapshots/1/snapshot/usr/lib/modules /usr/lib/modules && echo KERNEL_MODULES_MATCH=PASS
findmnt /boot
sudo du -sh /boot
ls -lh /boot/vmlinuz* /boot/initramfs* /boot/intel-ucode.img
sudo grub-script-check /boot/grub/grub.cfg && echo GRUB_SYNTAX=PASS
```

Snapshot number 1 is the observed initial baseline; verify the description before using it on another installation. These comparisons are necessary checks, not proof of historical boot artifact identity. If consistency cannot be established, create a fresh coordinated checkpoint while package and boot changes are quiescent. Archive creation, checksum verification, recovery rehearsal, external backup and package snapshot automation remain pending. Do not enable automatic package snapshots yet.

## Boot consistency assessment and archive creation

Baseline read-only status, package database comparison, kernel module comparison and GRUB syntax passed. Both kernel images, initramfs images and microcode were present. Historical boot identity is not independently proven. Keep package and boot changes quiescent during archive creation.

Store the archive outside Snapper-managed numbered directories, under /.snapshots/recovery/baseline-1. Use root-only permissions. The following procedure creates a staged archive, verifies it against the mounted boot filesystem and checksums the artifacts before publication locally:

```bash
sudo bash <<'EOF'
set -euo pipefail
umask 077
SNAP_ID=1
SNAP="/.snapshots/$SNAP_ID/snapshot"
BASE="/.snapshots/recovery"
DEST="$BASE/baseline-$SNAP_ID"
mountpoint -q /.snapshots
mountpoint -q /boot
test "$(findmnt -n -o FSROOT /.snapshots)" = "/@snapshots"
test ! -e /var/lib/pacman/db.lck
test ! -e "$DEST"
btrfs property get -ts "$SNAP" ro | grep -Fxq 'ro=true'
diff -qr "$SNAP/var/lib/pacman/local" /var/lib/pacman/local
diff -qr "$SNAP/usr/lib/modules" /usr/lib/modules
grub-script-check /boot/grub/grub.cfg
install -d -m 700 "$BASE"
STAGE="$(mktemp -d "$BASE/.baseline-$SNAP_ID.XXXXXX")"
tar --one-file-system -czf "$STAGE/boot.tar.gz" -C /boot .
pacman -Q > "$STAGE/packages.txt"
ls -1 /usr/lib/modules > "$STAGE/kernel-modules.txt"
printf 'snapshot_id=%s\ncreated_at=%s\nrunning_kernel=%s\n' "$SNAP_ID" "$(date -Iseconds)" "$(uname -r)" > "$STAGE/checkpoint.txt"
tar -dzf "$STAGE/boot.tar.gz" -C /boot
test ! -e /var/lib/pacman/db.lck
diff -qr "$SNAP/var/lib/pacman/local" /var/lib/pacman/local
diff -qr "$SNAP/usr/lib/modules" /usr/lib/modules
(cd "$STAGE"; sha256sum boot.tar.gz packages.txt kernel-modules.txt checkpoint.txt > SHA256SUMS; sha256sum -c SHA256SUMS)
mv -T "$STAGE" "$DEST"
echo PAIRED_RECOVERY_CHECKPOINT=PASS
EOF
```

Readback:

```bash
sudo bash <<'EOF'
set -euo pipefail
cd /.snapshots/recovery/baseline-1
cat checkpoint.txt
du -sh .
ls -lh
sha256sum -c SHA256SUMS
tar -tzf boot.tar.gz | grep -E '^\./(vmlinuz|initramfs|intel-ucode|grub/grub.cfg)'
btrfs device stats /
echo RECOVERY_ARCHIVE_VALIDATION=PASS
EOF
```

Stop on errors and reconcile staging before retrying. Never publish archive contents or manifests containing private runtime details. This is a local file-level boot archive, not a disk image, boot sector backup, external backup or proof of bootable restoration. The archive is manually retained independently of Snapper cleanup. Package automation and recovery rehearsal remain pending.

## Paired checkpoint acceptance

Local baseline checkpoint creation and archive readback returned PASS. All four manifest checksums verified, both kernel images and initramfs images, microcode and GRUB configuration were present, and device error counters remained zero. Archive size was approximately 92 MiB. This is not an external backup or proof of bootability.

## Non-destructive recovery rehearsal

Run the following isolated rehearsal without changing the active root, boot filesystem or GRUB configuration:

```bash
sudo bash <<'EOF'
set -euo pipefail
umask 077
SNAP="/.snapshots/1/snapshot"
CHECKPOINT="/.snapshots/recovery/baseline-1"
LAB="/.snapshots/recovery/rehearsal-1"
mountpoint -q /.snapshots
test "$(findmnt -n -o FSROOT /.snapshots)" = "/@snapshots"
test ! -e "$LAB"
(cd "$CHECKPOINT"; sha256sum -c SHA256SUMS)
btrfs property get -ts "$SNAP" ro | grep -Fxq 'ro=true'
mkdir -m 700 "$LAB"
btrfs subvolume snapshot "$SNAP" "$LAB/root"
btrfs property get -ts "$LAB/root" ro | grep -Fxq 'ro=false'
mkdir "$LAB/boot"
tar -xzf "$CHECKPOINT/boot.tar.gz" -C "$LAB/boot"
tar -dzf "$CHECKPOINT/boot.tar.gz" -C "$LAB/boot"
diff -qr "$SNAP/var/lib/pacman/local" "$LAB/root/var/lib/pacman/local"
echo PACKAGE_DATABASE_RESTORE=PASS
diff -qr "$SNAP/usr/lib/modules" "$LAB/root/usr/lib/modules"
ls -1 "$LAB/root/usr/lib/modules" | diff - "$CHECKPOINT/kernel-modules.txt"
echo KERNEL_MODULES_RESTORE=PASS
for FILE in vmlinuz-linux vmlinuz-linux-lts initramfs-linux.img initramfs-linux-lts.img intel-ucode.img grub/grub.cfg; do
 test -s "$LAB/boot/$FILE"
 echo "$FILE: OK"
done
grub-script-check "$LAB/boot/grub/grub.cfg"
echo GRUB_SYNTAX=PASS
test ! -e "$SNAP/etc/oxy7-rehearsal-probe"
test ! -e "$LAB/root/etc/oxy7-rehearsal-probe"
printf 'OXY7_RECOVERY_REHEARSAL\n' > "$LAB/root/etc/oxy7-rehearsal-probe"
grep -Fxq 'OXY7_RECOVERY_REHEARSAL' "$LAB/root/etc/oxy7-rehearsal-probe"
test ! -e "$SNAP/etc/oxy7-rehearsal-probe"
test ! -e /etc/oxy7-rehearsal-probe
echo CLONE_ISOLATION=PASS
btrfs device stats /
echo RECOVERY_REHEARSAL=PASS
EOF
```

Keep the rehearsal workspace for inspection and controlled cleanup. Stop on errors; do not rerun blindly. This rehearsal validates clone creation, archive extraction, content comparisons and isolation, not actual boot or restoration of nested subvolumes, VFAT metadata, boot sectors or partition tables. Full offline recovery, external backup and automation remain pending.

## Recovery rehearsal acceptance and controlled cleanup

Source checksums, writable clone, extracted boot archive, package database and kernel module comparisons, six required boot artifacts, GRUB syntax and clone isolation all passed. Device error counters remained zero. Non-destructive rehearsal: PASS. Actual recovery boot remains untested.

Clean up only the identified rehearsal workspace, preserving the baseline and paired archive:

```bash
sudo bash <<'EOF'
set -euo pipefail
LAB="/.snapshots/recovery/rehearsal-1"
SNAP="/.snapshots/1/snapshot"
CHECKPOINT="/.snapshots/recovery/baseline-1"
mountpoint -q /.snapshots
test "$(findmnt -n -o FSROOT /.snapshots)" = "/@snapshots"
test -d "$LAB/root"
test -d "$LAB/boot"
test ! -L "$LAB"
test ! -L "$LAB/boot"
btrfs property get -ts "$SNAP" ro | grep -Fxq 'ro=true'
btrfs property get -ts "$LAB/root" ro | grep -Fxq 'ro=false'
grep -Fxq 'OXY7_RECOVERY_REHEARSAL' "$LAB/root/etc/oxy7-rehearsal-probe"
(cd "$CHECKPOINT"; sha256sum -c SHA256SUMS)
btrfs subvolume delete "$LAB/root"
rm -r --one-file-system -- "$LAB/boot"
rmdir "$LAB"
test ! -e "$LAB"
test -d "$SNAP"
test -f "$CHECKPOINT/boot.tar.gz"
echo REHEARSAL_CLEANUP=PASS
EOF
```

## Native timeline scheduling

Enable only timeline and cleanup timers. Timeline snapshots are root-only and must not be treated as paired boot recovery checkpoints. Keep boot and backup timers disabled. Package transaction integration remains deferred pending a consistent boot artifact strategy.

```bash
sudo systemctl enable --now snapper-timeline.timer snapper-cleanup.timer
sudo systemctl start snapper-timeline.service
systemctl is-enabled snapper-timeline.timer snapper-cleanup.timer
systemctl is-active snapper-timeline.timer snapper-cleanup.timer
systemctl list-timers --all 'snapper*' --no-pager
systemctl show snapper-timeline.service -p Result -p ExecMainStatus
sudo snapper -c root list
sudo btrfs device stats /
```

Expected: both timers enabled and active, timeline service successful, a timeline snapshot present and baseline retained. Cleanup execution and reboot persistence require separate evidence. Stop on errors; do not blindly repeat cleanup. External backup and full offline boot recovery remain pending.

## Scheduling and rehearsal cleanup acceptance

Controlled rehearsal cleanup passed and baseline artifacts were retained. Both native timeline and cleanup timers were enabled and active. Manual invocation of the native timeline service returned success and exit status zero, producing a timeline snapshot. Baseline remained present and device error counters were zero. Cleanup timer activation was observed, but cleanup service success and actual retention deletion are not yet proven.

## Persistence qualification

Before reboot, inspect cleanup service result and journal and verify fstab:

```bash
systemctl show snapper-cleanup.service -p Result -p ExecMainStatus
sudo journalctl -u snapper-cleanup.service -b -n 20 --no-pager
sudo findmnt --verify
```

If no errors are present, perform a normal reboot. After reconnecting, verify:

```bash
uname -r
systemctl --failed
findmnt --mountpoint /.snapshots -o TARGET,FSTYPE,FSROOT,OPTIONS
systemctl is-enabled snapper-timeline.timer snapper-cleanup.timer
systemctl is-active snapper-timeline.timer snapper-cleanup.timer
sudo snapper -c root list
sudo btrfs property get -ts /.snapshots/1/snapshot ro
sudo bash -c 'cd /.snapshots/recovery/baseline-1 && sha256sum -c SHA256SUMS'
sudo btrfs device stats /
```

Expected: primary kernel, no failed units, dedicated snapshot mount, both timers enabled and active, baseline read-only, archive checksums valid and zero device errors. Persistence remains pending. Local snapshot qualification is distinct from full bootable offline recovery and external backup. Package integration remains deferred; before kernel-changing transactions use a coordinated root and boot checkpoint. Do not claim actual retention deletion without evidence.

## Local recovery final acceptance

Cleanup service returned success and exit status zero; journal confirmed number, timeline and empty-pre-post cleanup execution. Fstab verification passed. Following normal reboot, the primary kernel booted with no failed units, the dedicated snapshot mount persisted, both timers remained enabled and active, the baseline remained read-only, all four archive checksums verified and device error counters remained zero. Local snapshot recovery qualification: PASS. Actual retention deletion, full offline boot restoration, external backup and package transaction integration remain outstanding. Do not treat root-only snapshots as bootable checkpoints. Before kernel-changing transactions create a coordinated root and boot checkpoint.
