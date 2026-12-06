# Arch Linux Migration Runbook

Status: Draft — physical validation pending.

## 1. Pre-installation gates

- Confirm corporate VPN policy. Arch Linux is not an officially supported GlobalProtect platform; the alternative globalprotect-openconnect package is available in Arch Extra. Do not bypass endpoint compliance, HIP or certificate checks. If the official agent is mandatory, select a vendor-supported OS instead.
- Test the approved VPN client on a separate Arch installation before erasing the current system. Validate authentication, MFA, DNS, routing, internal access, reconnect and any required endpoint compliance.
- Back up home data, work repositories (including uncommitted changes), application settings, credentials and recovery keys to encrypted external storage. Test sample restores. Do not commit backup contents to this public repository.
- Prepare verified Arch installation media and a separate recovery path for the current OS.
- Run the read-only assessment script. Review target disk, partitioning, other OS installations, UEFI, Secure Boot and GPU requirements before any disk writes.

## 2. Target architecture (proposed)

| Component | Baseline |
|---|---|
| OS | Vanilla Arch Linux x86_64 |
| Installation | Guided archinstall, minimal profile |
| Host example | oxy7-orbital |
| User example | operator |
| Storage | GPT/UEFI, LUKS2, Btrfs; layout to be reviewed |
| Kernel | linux, linux-lts |
| Bootloader | systemd-boot if UEFI and compatible with the selected layout |
| Network | NetworkManager |
| Recovery | Snapper configuration, external backups and boot/recovery testing |
| Desktop | Hyprland, Waybar, Fuzzel, Kitty, Thunar |
| Audio | PipeWire / WirePlumber |
| Configuration | Git + Ansible |
| VPN | Approved client only |

Secure Boot, hardware drivers, swap, hibernation and dual boot remain hardware-specific. Do not disable Secure Boot without checking policy. Snapshots are not external backups; bootable rollback requires separate configuration and testing.

## 3. Boot the official installation media

Download from https://archlinux.org/download/ and follow the official signature verification and USB preparation instructions. Writing an ISO erases the selected USB device; confirm its identity first.

Boot the installer, then run these non-destructive checks:

```bash
cat /sys/firmware/efi/fw_platform_size
lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS
ip -brief link
timedatectl status
ping -c 3 archlinux.org
```

For Wi-Fi, follow the live medium networking instructions. A failed ICMP test alone does not prove internet connectivity.

## 4. Guided installation

Only after all pre-installation gates pass:

```bash
archinstall
```

Review the installer summary before selecting Install. Choose the explicitly verified target disk; the default partitioning option can erase its contents. Select a minimal profile, compatible bootloader, encryption and Btrfs layout, standard and LTS kernels, NetworkManager, and a non-root administrative user. Choose locale, timezone and microcode appropriate to the device. Do not save passwords or encryption passphrases in this repository.

## 5. First boot and acceptance

```bash
cat /etc/os-release
uname -r
findmnt /
lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS
systemctl is-active NetworkManager
systemctl --failed
pacman -Q linux linux-lts
```

Verify networking, administrative access and both kernel boot entries. Configure and test recovery before customizing the desktop. Perform full system upgrades, not partial upgrades. Install desktop packages and apply dotfiles only after the base system passes. Validate VPN again on the actual workstation before retiring the recovery path.

## 6. Evidence

Track sanitized PASS/FAIL results in issue #1. No raw logs containing personal identifiers, internal network details or secrets may be uploaded publicly.

## References

- https://wiki.archlinux.org/title/Installation_guide
- https://wiki.archlinux.org/title/Archinstall
- https://wiki.archlinux.org/title/Hyprland
- https://archlinux.org/packages/extra/x86_64/globalprotect-openconnect/
- https://docs.paloaltonetworks.com/compatibility-matrix/reference/globalprotect/where-can-i-install-the-globalprotect-app
