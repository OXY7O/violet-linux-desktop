# OXY7 — Violet Edition

**Desktop as Code** | Vanilla Arch Linux + Hyprland

A minimal, natural, violet-accented engineering workstation with reproducible configuration, controlled updates, and recovery procedures.

## Status

Base installation, network recovery and SSH remote login completed (operator-assisted validation). Automatic Wi-Fi reconnect, SSH hardening, recovery testing and VPN compatibility remain pending.

## Getting started

1. Read [Migration runbook](docs/migration/arch-linux.md).
2. Run the read-only assessment: `bash scripts/preflight.sh`.
3. Read [First boot](docs/operations/first-boot.md) and [Network recovery](docs/operations/network-recovery.md).
4. Read [System baseline](docs/operations/system-baseline.md).
5. Validate the migration gates in [issue #1](https://github.com/OXY7O/violet-linux-desktop/issues/1).

## Documentation workflow

Record each implementation stage in English, including prerequisites, commands, troubleshooting, expected results, rollback or recovery guidance where applicable, and sanitized validation evidence. Update documentation alongside configuration changes. Distinguish observed results, operator confirmations and untested checks. Follow the [public repository policy](docs/security/public-repository-policy.md).

## Target architecture

- Arch Linux x86_64, standard kernel plus LTS fallback.
- Retain the installed boot mode and Btrfs layout; encryption and Snapper remain subject to recovery review.
- Hyprland, Waybar, Fuzzel, Kitty, Thunar, Firefox and seven workspaces.
- Matte dark surfaces, restrained violet accents, no neon or glow.
- Git and Ansible for post-installation configuration.
- GlobalProtect-compatible client only after corporate approval and functional validation.

This public repository must never contain credentials, VPN endpoints, internal hostnames, private keys, raw inventory or personal identifiers. Example identity: operator@oxy7-orbital.
