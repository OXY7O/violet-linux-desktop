# First Boot — Network and SSH

## Scope

Bootstrap networking and remote administration after a minimal Arch Linux installation. Supports either BIOS/GRUB or UEFI boot; inspect rather than assume the storage layout.

## 1. Confirm installed system

```bash
cat /etc/os-release
findmnt -no SOURCE,FSTYPE /
systemctl is-system-running
```

A live ISO is not an installed workstation. Confirm the root filesystem is on the intended installed storage.

## 2. Connect networking locally

```bash
pacman -Q networkmanager openssh git
sudo systemctl enable --now NetworkManager
sudo nmtui
```

Select Activate a connection and enter Wi-Fi credentials interactively. If NetworkManager is missing, use the existing working network or follow the [Live USB network recovery guide](network-recovery.md). Do not disable a working network remotely.

```bash
nmcli device status
ip -br address
ip route
getent ahostsv4 archlinux.org
```

Keep actual network details local.

## 3. Enable remote administration

If OpenSSH is missing, install it after internet connectivity is established:

```bash
sudo pacman -Syu --needed openssh git
sudo systemctl enable --now sshd
systemctl is-active sshd
sudo ss -lntp 'sport = :22'
```

If OpenSSH is already installed, enable the service without an unnecessary upgrade. Connect from a trusted LAN only; do not expose SSH via internet port forwarding. Verify the server host key locally before trusting it. Example only:

```bash
ssh operator@192.0.2.10
```

Set up SSH public-key authentication and test a second session before disabling password authentication. Keep the local console available as recovery.

## 4. Acceptance

- Installed root filesystem verified.
- NetworkManager and network connectivity verified.
- SSH active, LAN connection verified.
- Public-key authentication and hardening pending until tested.

See the [network recovery validation checkpoint](network-recovery.md#validation-checkpoint) for the recorded bootstrap results. Follow the public repository data handling policy. Publish only sanitized status.
