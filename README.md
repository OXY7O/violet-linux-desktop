# OXY7 — Violet Edition

**Desktop as Code** | Vanilla Arch Linux + Hyprland

A minimal, natural, violet-accented engineering workstation with reproducible configuration, controlled updates, and recovery procedures.

## Status

Base installation and network recovery in progress. Post-reboot networking, SSH and VPN compatibility remain unverified.

## Getting started

1. Read [Migration runbook](docs/migration/arch-linux.md).
2. Run the read-only assessment: `bash scripts/preflight.sh`.
3. Read [First boot](docs/operations/first-boot.md) and [Network recovery](docs/operations/network-recovery.md).
4. Validate the migration gates in [issue #1](https://github.com/OXY7O/violet-linux-desktop/issues/1).

## Target architecture

- Arch Linux x86_64, standard kernel plus LTS fallback.
- UEFI, LUKS2, Btrfs and Snapper, subject to hardware and recovery review.
- Hyprland, Waybar, Fuzzel, Kitty, Thunar, Firefox and seven workspaces.
- Matte dark surfaces, restrained violet accents, no neon or glow.
- Git and Ansible for post-installation configuration.
- GlobalProtect-compatible client only after corporate approval and functional validation.

This public repository must never contain credentials, VPN endpoints, internal hostnames, private keys, raw inventory or personal identifiers. Example identity: operator@oxy7-orbital.
