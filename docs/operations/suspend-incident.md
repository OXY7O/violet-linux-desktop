# Suspend incident — recovery and investigation

Deep S3 suspend and kernel resume observed. The compositor survived, but the lock client disappeared and crashed-lockscreen protection remained. No Hyprlock coredump was found. Authenticated emergency recovery restored tty1, display power and cleared the stale lock; all five desktop services reported active. Visual recovery pending.

The temporary idle preview was still active at preflight, violating the intended isolation boundary. Its bounded transient service may have terminated a descendant lock process; this is a hypothesis, not a confirmed cause. Inspect transient unit termination timestamps and compositor logs before another suspend. A separate earlier Hyprpolkitagent segfault requires investigation.

Automatic suspend remains blocked. No kernel, ACPI, PAM or logind changes. Future suspend preflight must fail closed if any idle preview is active. Do not repeat previously accepted idle or manual lock QA without a relevant change.
