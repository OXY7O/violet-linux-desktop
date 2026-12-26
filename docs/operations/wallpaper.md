# Wallpaper integration

Approved OXY7 Violet default wallpaper: oxy7-violet-default.webp, 1672 x 941, SHA256 4c147416814aa17d77d434c5e5c4ceb4a023bc9bbd3a6872952ac68267e6cec2. The binary is supplied separately pending repository ingestion and trademark review. Transfer it to the home directory using SFTP. Run the following as the desktop user from the repository:

```bash
bash scripts/deploy-wallpaper.sh
```

Preview via the active graphical session:

```bash
hyprctl -i 0 dispatch 'hl.dsp.exec_cmd("hyprpaper")'
```

Hyprpaper 0.8.5 configuration and runtime rendering require local acceptance. Do not start a duplicate instance. Autostart deferred to session integration. No system files modified.
