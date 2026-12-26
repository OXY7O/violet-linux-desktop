# Phase 07 — Lock screen and power management

## Foundation

Install official Arch packages using `sudo pacman -Syu --needed hyprlock hypridle`. Inspect the transaction before accepting; if kernel or microcode updates are proposed, stop and prepare a paired root and boot recovery checkpoint first. Do not enable idle services yet.

After installation, inspect package versions, packaged PAM configuration, CLI help and user service definitions. Identify the actual local graphical session rather than assuming an SSH session is graphical.

## Acceptance sequence

1. Manual Hyprlock preview and Violet styling.
2. Verify password authentication, invalid password rejection, session isolation and recovery access.
3. Persistent manual lock binding.
4. Hypridle integration and lock-before-display-off behavior.
5. Controlled suspend/resume with lock-before-sleep verification; retain physical recovery access.
6. Enable approved automatic idle policy only after acceptance.

Proposed policy (not yet activated): lock after 300 seconds, display off after 600 seconds, battery-only suspend after 1800 seconds. Existing logind lid policy is unchanged. Deep sleep availability does not prove successful resume. Do not enable hibernation or change PAM as part of the foundation.

Portal services were observed running after an earlier crash; recurrence remains unverified. Previous intermittent ACPI timeout warrants controlled sleep testing.
