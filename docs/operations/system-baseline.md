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

## Baseline validation follow-up

| Check | Result |
| --- | --- |
| Main kernel, microcode package and firmware installed | PASS |
| LTS kernel and Mesa | PENDING (not installed) |
| Root and boot free space | PASS for current baseline |
| Btrfs device error counters | PASS (all zero) |
| Btrfs allocation details | PENDING (sudo authentication timed out) |
| NetworkManager and SSH enablement and runtime | PASS |
| SMART and EGL diagnostic utilities | PENDING (not found) |
| Physical disk health | PENDING |

A rotational disk indicator was observed. Confirm physical disk characteristics and health before storage tuning. Retain existing compression and compressed swap; do not enable SSD-specific maintenance based on assumptions. Zero Btrfs device errors do not establish physical disk health.

### Storage diagnostics

Authenticate sudo separately to avoid a password prompt timing out in a pasted command batch:

```bash
sudo -v
sudo btrfs filesystem usage /
```

Install the diagnostic utility using a full Arch package transaction:

```bash
sudo pacman -Syu --needed smartmontools
```

Identify the internal disk with lsblk before reading SMART. Replace the example device with the verified disk:

```bash
sudo smartctl -H -A /dev/sdX
```

Review overall health, reallocated sectors, pending sectors, uncorrectable sectors and interface errors where supported. Keep raw output private. Do not run destructive tests or repairs. If the package transaction updates the kernel, plan a controlled reboot after checking boot artifacts; do not assume the running kernel changed immediately.

## Storage validation result

- Btrfs allocation readback: PASS; no missing devices, sufficient unallocated space, data SINGLE and metadata/system DUP.
- SMART utility installation: PASS.
- SMART overall health and reported sector/interface error counters: PASS at inspection time.
- Disk age: REVIEW; retain external backups and monitor trends. SMART health is not a guarantee of reliability. Extended self-test and full surface integrity remain unverified.
- Retain existing compression and allocation profiles. No balance, repair or defragmentation is required by these findings. DUP is not protection against physical disk failure.

## Next stage: SSH authentication preparation

Keep the current SSH session and local console available. On the server, inspect effective authentication settings without changing them:

```bash
sudo sshd -t
sudo sshd -T | grep -E '^(pubkeyauthentication|passwordauthentication|kbdinteractiveauthentication|permitrootlogin|authorizedkeysfile) '
```

On the trusted client, inspect existing public keys before generating a new dedicated Ed25519 key. Never overwrite existing keys or publish key material. Install only the public key for the intended account, test a separate key-only SSH session, and only then consider disabling password authentication. Keep rollback access available. No authentication policy changes are part of this assessment.
