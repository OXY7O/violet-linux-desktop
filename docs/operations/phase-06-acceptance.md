# Phase 06 — Desktop session management acceptance

Status: PASS (operator-reported runtime and visual acceptance).

- Dedicated Hyprland greeter with official watchdog launcher: PASS.
- Nested cursor, branding, panel and desktop isolation: PASS (5/5).
- Targeted demo termination and compositor cleanup: PASS.
- Persistent staging and activation: PASS; Cage configuration retained for rollback.
- Physical login and authentication handoff: PASS.
- Logout, greeter appearance, relogin, desktop restoration and VNC reconnection: PASS (6/6).
- Cold boot: 12.062 seconds; warm reboot: 12.401 seconds; zero AML loop timeouts and zero failed system/user units on both checks.

An intermittent ACPI incident previously produced 29 AML loop timeout messages and a 160.325-second boot. Cold power recovery and subsequent warm reboot succeeded without kernel or firmware changes. Exact firmware root cause and recurrence risk remain unresolved. A desktop portal segmentation fault was observed separately; follow-up required. No raw logs or machine identifiers retained here.

Next: Phase 07 — Hyprlock and Hypridle. Validate manual lock and authentication before enabling automatic idle actions or suspend integration.
