# Compact greeter cursor preview

Run `bash scripts/preview-compact-cursor.sh /path/to/regreet` from SSH during an active Hyprland session. Inspect the nested Cage window via VNC. Stop with Ctrl+C; do not enter real credentials.

The temporary theme derives 16-pixel nominal artwork from locally installed Adwaita cursor frames, preserving animation delays and proportional hotspots. It advertises nominal size 24 to test a compact artwork workaround. No upstream assets are redistributed. The temporary search path and default alias are scoped to the preview. No system configuration or installed packages are modified.

Acceptance: normal pointer, text and busy cursors, accurate click hotspots, no regression in the login panel. If the workaround fails, stop and reassess; do not deploy. Actual greeter deployment and physical-seat validation are separate steps. This is not a confirmed upstream root-cause fix.
