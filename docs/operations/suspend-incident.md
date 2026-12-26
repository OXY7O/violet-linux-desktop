# Suspend incident — recovery and investigation

Deep S3 suspend and kernel resume observed. The compositor survived, but the lock client disappeared and crashed-lockscreen protection remained. No Hyprlock coredump was found. Authenticated emergency recovery restored tty1, display power and cleared the stale lock; all five desktop services reported active. Visual recovery pending.

The temporary idle preview was still active at preflight, violating the intended isolation boundary. Its bounded transient service may have terminated a descendant lock process; this is a hypothesis, not a confirmed cause. Inspect transient unit termination timestamps and compositor logs before another suspend. A separate earlier Hyprpolkitagent segfault requires investigation.

Automatic suspend remains blocked. No kernel, ACPI, PAM or logind changes. Future suspend preflight must fail closed if any idle preview is active. Do not repeat previously accepted idle or manual lock QA without a relevant change.

## Timeline reconciliation

The bounded preview exited with expected GNU timeout status 124 approximately one second before suspend was requested. Kernel deep suspend, user.slice freeze/thaw and resume succeeded. This strengthens the preview descendant termination hypothesis but does not prove the lock client's cgroup membership or termination signal. Current Polkit service is running with zero restarts in its current unit state; earlier crash remains open.

A single isolated retest is justified after preview absence is enforced, a fresh manual lock is visually confirmed, and its PID and cgroup are recorded outside the preview unit. Compare the same PID after resume. Stop on failure; no automatic suspend or persistent idle activation yet.

## Isolated retest acceptance

PASS: strict preflight, fresh manual lock in the graphical session scope, deep S3 suspend/resume, identical lock PID and cgroup after resume, compositor still locked before authentication, seven visual checks, five desktop services active, zero failed system/user units. No kernel, graphics, ACPI or PAM changes. Original termination mechanism remains unproven. Automatic lock-before-sleep is a separate acceptance case.
