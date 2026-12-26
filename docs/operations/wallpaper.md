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

## Native lossless revision

The user reported blur in the WebP preview. The replacement is a vector reconstruction rendered to 1366 x 768 PNG, SHA256 df6e993d2cec93c151f227f4ebc216e51de89985a0267b4d8dffe4defbbde4c9. Transfer oxy7-violet-1366x768.png to the home directory and run the deployment script. Restart only Hyprpaper. The previous WebP remains available locally. Visual QA and VNC compression diagnosis remain pending. Public artwork ingestion is deferred pending trademark review.

## Visual acceptance

Operator accepted the native lossless wallpaper on 2026-12-26. Visual acceptance is operator-reported; independent runtime evidence and session autostart remain pending. No further cosmetic revision is required. Public asset ingestion remains deferred.
