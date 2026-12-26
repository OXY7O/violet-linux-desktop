# GTK and Thunar integration

Use native Adwaita-dark as the GTK3 base with OXY7 palette overrides and the installed OXY7-Violet icon theme (Papirus-Dark fallback). GTK4 receives font, icon and dark preference only; libadwaita appearance is not guaranteed by these settings. The deployment replaces the three managed user configuration files after backup. Inspect existing custom settings before deployment. Close Thunar windows and ensure no file transfers are active before quitting Thunar. Launch a new instance from the graphical session. No system packages or compositor settings are changed. Visual and runtime acceptance pending.

Run `bash scripts/deploy-gtk.sh` from the repository.
