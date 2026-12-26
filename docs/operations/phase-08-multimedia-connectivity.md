# Phase 08 — Multimedia and connectivity

Begin with read-only inventory of audio stack, ALSA devices, PipeWire/WirePlumber services, Bluetooth controller and firmware, network connectivity and media acceleration. Do not install packages or change firmware before inventory. Validate audio playback, microphone, headset routing, Bluetooth if supported, and hardware video decoding within device capabilities. Preserve existing NetworkManager and SSH configuration. Record sanitized evidence only; no MAC addresses, SSIDs or host identifiers.

## Inventory acceptance and audio foundation

Intel HDA driver and ALSA card detected. PipeWire installed; WirePlumber, Pulse compatibility and ALSA utilities absent. Bluetooth controller detected and unblocked, but Broadcom patch firmware missing and BlueZ daemon absent. NetworkManager active; zero failed units.

Inspect full upgrade transaction with `sudo pacman -Syu --needed pipewire pipewire-audio pipewire-alsa pipewire-pulse wireplumber alsa-utils usbutils`. Stop before accepting kernel or microcode changes until paired recovery checkpoint is prepared. Use native user socket activation and WirePlumber; verify runtime graph and devices before visual audio controls. Bluetooth firmware remediation is separate; do not install unverified firmware or alter network configuration.
