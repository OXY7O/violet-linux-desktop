# Polkit source baseline

Build readiness reported PASS. Use upstream v0.2.0 at commit `0e4492994e211b9af9365f16a9fda35d32e106bb` as the initial unmodified source baseline. This is not a claim of equivalence to the Arch package revision or its downstream patches.

Run `bash scripts/build-polkit-baseline.sh` as the normal user. The script builds in a fresh private directory with two parallel jobs. It does not install or launch the candidate, change authentication policy, or replace the active agent. Stop on any failure. Record the source SHA and build result only; do not publish raw workstation logs.

Presentation changes follow only after baseline compilation succeeds. Review upstream and downstream differences before any deployment.
