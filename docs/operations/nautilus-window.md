# Nautilus floating window candidate

The manual float toggle produced oversized geometry and overlapped the panel. Returning to tiled mode restored valid geometry. Apply an application-specific initial-map rule with float, size, center, border size and rounding. Validate the Lua configuration before deployment using `bash scripts/deploy-nautilus-window.sh`. Reopen Nautilus and inspect actual geometry. The rule is a candidate until runtime acceptance; if geometry or configuration fails, restore the printed backup and reload. Minimize remains unverified. No default association changes.
