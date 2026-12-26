# Quick Settings Wi-Fi acceptance

Accepted 2026-12-26 by operator on X230, reported against v11.6.5 (`a0d2b4e350940847b30ecc2ff3cf2bc42b8c8912`). Exact runtime SHA was not independently supplied.

## Targeted acceptance (6/6 PASS)

- Saved networks button absent
- Network list layout accepted
- Saved indicator retained
- Back returns to Quick Settings
- Connect and Disconnect work
- Refresh works

Prior operator-reported authentication acceptance: v11.6.1, 11/11 PASS. Saved profile management acceptance: v11.6.3, 11/11 PASS; retained as prototype, not exposed in Quick Settings.

## Architectural boundary

Quick Settings provides immediate actions: radio toggle, discovery, connect/disconnect, authentication and refresh. System Settings owns saved profile administration, forget, persistent auto-connect management and advanced network configuration. Saved status remains visible. Do not expose a settings shortcut before its destination exists. Apply the same boundary to Bluetooth and other services.

This is preview acceptance, not production integration or exhaustive regression certification.
