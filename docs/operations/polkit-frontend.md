# OXY7 Polkit frontend

Native geometry trial rejected in visual QA. Upstream v0.2.0 tree 0e4492994e211b9af9365f16a9fda35d32e106bb separates Dialog.cpp from Agent and PolkitListener. Preserve all authentication callbacks, identity selection, prompt echo, status messages and details. Audit installed toolkit builder APIs before patching. Build unprivileged, do not overwrite packaged binary. Require visual and authentication QA before any service override. Keep official agent as fallback. No PAM or policy changes.

Run `bash scripts/discover-polkit-frontend.sh` to inventory build prerequisites and supported presentation APIs. Do not install packages or switch agents during discovery.
