# Phase 07 — Runtime acceptance

PASS: manual lock and PAM, idle lock and display-off, isolated lock process lifecycle, deep S3 suspend/resume, automatic lock notification before sleep inhibitor release, persistent Hypridle and reboot persistence. After reboot the dynamically selected graphical session matched the daemon environment and D-Bus binding; both 300/600 second rules loaded, sleep inhibitor acquired, six desktop services active, zero failed units and no ACPI AML timeout observed. Boot: kernel 4.200 s, userspace 17.597 s, total 21.797 s. Explicit final visual submission remains unrecorded in chat. No repeat idle or suspend test required.

Residual findings: initial lock termination mechanism unproven; earlier Polkit crash open; automatic idle suspend intentionally disabled; logind delay inhibition bounded; userspace boot duration not attributed to a component. Runtime phase complete with visual confirmation pending.
