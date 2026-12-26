# Nautilus acceptance checkpoint

Operator confirmed neutral border after successful configuration parsing and reload. Native Wayland, dark appearance, generic Violet folders, centered floating geometry and maximize spacing were previously validated. Permanent float gaps readback passed. Visual baseline accepted for now; no further cosmetic changes required.

## Functional acceptance

Use a disposable directory created with `mktemp -d "$HOME/oxy7-file-qa.XXXXXX"`. Test creating a folder, copying, renaming, moving and deleting only disposable files, and image preview with a non-sensitive sample. Verify drag, resize, maximize/restore and close. Record minimize separately; native minimize is not yet demonstrated. Do not remove Thunar or change default associations until functional acceptance. No raw logs or screenshots in public repository.
