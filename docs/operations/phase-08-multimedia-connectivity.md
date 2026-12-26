# Phase 08 — Multimedia and connectivity

Begin with read-only inventory of audio stack, ALSA devices, PipeWire/WirePlumber services, Bluetooth controller and firmware, network connectivity and media acceleration. Do not install packages or change firmware before inventory. Validate audio playback, microphone, headset routing, Bluetooth if supported, and hardware video decoding within device capabilities. Preserve existing NetworkManager and SSH configuration. Record sanitized evidence only; no MAC addresses, SSIDs or host identifiers.

## Inventory acceptance and audio foundation

Intel HDA driver and ALSA card detected. PipeWire installed; WirePlumber, Pulse compatibility and ALSA utilities absent. Bluetooth controller detected and unblocked, but Broadcom patch firmware missing and BlueZ daemon absent. NetworkManager active; zero failed units.

Inspect full upgrade transaction with `sudo pacman -Syu --needed pipewire pipewire-audio pipewire-alsa pipewire-pulse wireplumber alsa-utils usbutils`. Stop before accepting kernel or microcode changes until paired recovery checkpoint is prepared. Use native user socket activation and WirePlumber; verify runtime graph and devices before visual audio controls. Bluetooth firmware remediation is separate; do not install unverified firmware or alter network configuration.

## Audio foundation acceptance

PASS: PipeWire 1.6.12, WirePlumber 0.5.21, ALSA and Pulse compatibility installed; native services active, default analog stereo sink and source present, ALC269VC playback/capture and HDMI devices enumerated, integrated camera detected, zero failed units. Pulse protocol is served by PipeWire. Physical playback, microphone capture and headphone routing remain pending. Bluetooth USB ID 0a5c:21e6 confirmed; firmware remediation deferred. No raw host identifiers or runtime cookies retained.

## Physical audio validation

Use `speaker-test -D default -c 2 -t wav -l 1` at moderate volume for stereo playback. Use a short local microphone recording with `arecord -D default -f S16_LE -r 48000 -c 1 -d 5` and replay using `aplay -D default`; remove temporary recording afterward. Inspect active ports with `pactl list sinks` before and after headphone insertion. Confirm audible output, capture quality and automatic routing manually.

## Physical audio acceptance

Operator-confirmed 9/9 PASS: stereo speaker channels, clarity, microphone capture and replay, headphone detection, automatic routing, speaker muting and restoration. No custom audio configuration required.

## Bluetooth baseline

Install official packages using `sudo pacman -Syu --needed bluez bluez-utils`, inspecting the transaction for kernel or microcode changes before confirmation. Enable the native Bluetooth service and inspect controller availability with `bluetoothctl list` and `bluetoothctl show`. Inspect existing firmware files and kernel diagnostics before selecting any external firmware. Missing Broadcom patch remains open; no unverified firmware installation. Redact controller addresses and device names from public evidence.

## Physical multimedia keys — prioritized before Bluetooth

Operator reports physical volume and mute controls not working. Inspect existing Hyprland Lua bindings, input devices, kernel ThinkPad support, LED and backlight interfaces before changes. Proposed bindings: XF86AudioRaiseVolume/LowerVolume using wpctl with 5% steps and 100% cap, XF86AudioMute and XF86AudioMicMute toggles, brightness keys using native backlight tooling after discovery. Verify actual key events, repeat behavior and LED synchronization; Violet OSD is a separate design step. Do not modify kernel permissions or firmware during discovery.

## Multimedia key discovery and BlueZ baseline evidence

ThinkPad ACPI, extra buttons, internal keyboard, video bus, Intel backlight and native speaker/microphone mute LED interfaces detected. Existing multimedia bindings absent. Install diagnostic tools with `sudo pacman -Syu --needed wev evtest brightnessctl`, inspecting kernel changes before confirmation. Use focused native Wayland wev window for key symbol discovery; use evtest only if events are missing, without exclusive grab. Inspect LED triggers without writing sysfs. BlueZ 5.88 enabled and active, controller powered, PipeWire A2DP endpoints registered. Broadcom patch absent; pairing untested. Bluetooth configuration directory mode warning remains for inspection, no permission changes authorized. No raw host identifiers retained.

## Native multimedia binding candidate

Six native Lua bindings added; volume capped at 100%, mute toggles non-repeating, microphone toggle unavailable while locked. Intel backlight floor 222 raw units (approximately 5% on reference hardware); future portable deployment must derive floor from maximum brightness. Native audio LED triggers detected; actual synchronization pending. Compare local configuration with canonical file, back up, validate Lua and Hyprland configuration before reload. Physical key events and permissions remain to be verified. BlueZ package integrity clean; directory mode warning remains nonblocking.

## Brightness functional acceptance

PASS: six multimedia bindings loaded without configuration errors; physical brightness up/down confirmed by operator, kernel Video Bus events observed, graphical-session absolute and relative brightness changes verified. SSH write access restricted as expected for this test context; no permission changes required. Initial physical failure mechanism not conclusively established. Audio key repeat, mute LED synchronization and brightness repeat remain pending. Hardware-specific minimum remains a portability finding.

## Physical multimedia key final acceptance

Operator-confirmed 10/10 PASS: volume increase/decrease/repeat, speaker mute/unmute and LED, microphone mute/unmute and LED, brightness increase/decrease/repeat. Native graphical-session access and kernel LED triggers suffice; no permission changes or LED daemon required. Physical key acceptance complete; OSD and locked-session behavior remain separate validation scopes.

## OSD design candidate

Evaluate native Mako notification replacement with synchronous command result readback, existing Violet icons and progress indication before introducing a dedicated layer-shell daemon. Target bottom-center, approximately 1500 ms dismissal, no focus capture, no stacking during repeat, and no lock-screen security changes. Inspect installed Mako capabilities and existing configuration before selecting implementation. Preserve ordinary notification placement and behavior. No new dependency or runtime change approved by this record.

## Mako OSD capability and temporary preview

Installed Mako supports per-application anchor, layer, timeout and progress hint; libnotify supports replacement IDs. Native progress fills the background rather than drawing a separate thin bar. Temporary preview restores original configuration on exit and does not modify multimedia controls. Preview uses sample values, not actual hardware state. Icon resolution, visual appearance, ordinary notification isolation and locked-session behavior require separate validation.

## OSD visual acceptance and integration candidate

Operator confirmed all five preview notifications and 7/7 visual checks. Native Mako selected. Candidate helper serializes hardware changes, reads actual values, replaces one notification, and suppresses OSD on observed lock state while retaining original key flags. Lock-state checks are best-effort, not an authentication boundary; compositor lock isolation must be validated. Deployment preserves local settings and backs up affected files. Runtime acceptance pending, including rapid repeat, notification replacement, expired IDs, lock behavior and reboot. Hardware-specific brightness floor retained pending portability work.

## OSD integration acceptance

Operator confirmed 10/10 integration checks PASS, including actual values, mute feedback, repeat/replacement, dismissal, ordinary notification isolation and locked-session behavior. Title Case requested for OSD titles; text-only refinement staged. Reboot persistence remains pending under Phase 08.11.

## Network baseline discovery

Operator confirmed Title Case deployment accepted. NetworkManager enabled and active, Wi-Fi connected with full connectivity, radio enabled, wpa_supplicant installed, zero failed system and user units. Ethernet unavailable and not functionally tested. Waybar has basic network status without connection UI. libsecret installed; no keyring/secret user unit detected, which does not conclusively establish Secret Service availability. Preserve current connection and profiles. Candidate GTK4/libnm panel requires dependency and authorization discovery; no network mutations or new packages authorized by this record. VPN qualification remains separate.

## Native desktop panel discovery

GTK4, libadwaita and libnm installed; GTK4 layer shell and Python GObject available in package metadata. SSH-context NetworkManager permissions include auth/no; graphical-session permissions remain unverified. No active Secret Service observed. Layer-shell discovery from SSH returned no output, inconclusive without explicit graphical display. Operator approved native panel direction and familiar desktop top navigation. Read-only prototype first; no package installation or network changes yet.

## Brightness decrease regression

Graphical isolated tests: absolute 50% PASS, relative decrease to 45% PASS, relative decrease with -n 222 unchanged at 45% FAIL. The option-specific failure is isolated; internal brightnessctl behavior not yet established. Replace the fixed minimum argument with a calculated absolute target, rounded 5% step and ceiling 5% floor. At or below floor, decrease is a no-op. No permission changes. Targeted runtime regression acceptance pending.

## Brightness regression acceptance

Operator confirmed 6/6 PASS after deployment of the dynamic absolute brightness floor: decrease, increase, continuous decrease, minimum 5%, maximum 100%, and actual-value OSD. Regression resolved; no repeated functional testing required. Reboot persistence remains part of Phase 08.11. Resume top bar preview v2.
