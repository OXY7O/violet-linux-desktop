# Canonical runtime preview

V2 compilation reported PASS. Before switching agents, review Arch package source and downstream patches against pinned upstream. Do not assume package equivalence. Inspect `pacman -Qi hyprpolkitagent` and `systemctl --user cat hyprpolkitagent.service`. Keep the official service active until review is complete. Preview must use a temporary runtime-only override, a single agent, no pending authentication requests, and explicit rollback. No persistent deployment until visual and authentication QA pass.
