# Phase 08 — Multimedia and connectivity

Begin with read-only inventory of audio stack, ALSA devices, PipeWire/WirePlumber services, Bluetooth controller and firmware, network connectivity and media acceleration. Do not install packages or change firmware before inventory. Validate audio playback, microphone, headset routing, Bluetooth if supported, and hardware video decoding within device capabilities. Preserve existing NetworkManager and SSH configuration. Record sanitized evidence only; no MAC addresses, SSIDs or host identifiers.

## Inventory acceptance and audio foundation

Intel HDA driver and ALSA card detected. PipeWire installed; WirePlumber, Pulse compatibility and ALSA utilities absent. Bluetooth controller detected and unblocked, but Broadcom patch firmware missing and BlueZ daemon absent. NetworkManager active; zero failed units.

Inspect full upgrade transaction with `sudo pacman -Syu --needed pipewire pipewire-audio pipewire-alsa pipewire-pulse wireplumber alsa-utils usbutils`. Stop before accepting kernel or microcode changes until paired recovery checkpoint is prepared. Use native user socket activation and WirePlumber; verify runtime graph and devices before visual audio controls. Bluetooth firmware remediation is separate; do not install unverified firmware or alter network configuration.

## Audio foundation acceptance

PASS: PipeWire 1.6.12, WirePlumber 0.5.21, ALSA and Pulse compatibility installed; native services active, default analog stereo sink and source present, ALC269VC playback/capture and HDMI devices enumerated, integrated camera detected, zero failed units. Pulse protocol is served by PipeWire. Physical playback, microphone capture and headphone routing remain pending. Bluetooth USB ID 0a5c:21e6 confirmed; firmware remediation deferred. No raw host identifiers or runtime cookies retained.

## Physical audio validation

Use `speaker-test -D default -c 2 -t wav -l 1` at moderate volume for stereo playback. Use a short local microphone recording with `arecord -D default -f S16_LE -r 48000 -c 1 -d 5` and replay using `aplay -D default`; remove temporary recording afterward. Inspect active ports with `pactl list sinks` before and after headphone insertion. Confirm audible output, capture quality and automatic routing manually.
