# Minimal Hyprland Desktop

Qualify a local active TTY session with systemd-logind before starting the compositor. Use native Mesa rendering and a minimal configuration with expensive visual effects disabled. Do not weaken DRM permissions or force software rendering. Keep SSH available for diagnosis. No display manager yet.

## Read-only preflight

```bash
systemctl is-active systemd-logind
loginctl list-sessions
loginctl seat-status seat0
pacman -Si hyprland kitty xdg-desktop-portal-hyprland xdg-desktop-portal-gtk polkit ttf-dejavu | grep -E '^(Repository|Name|Version|Installed Size)[[:space:]]*:'
df -h / /boot
free -h
```

Proposed packages: Hyprland, Kitty, Hyprland and GTK desktop portals, polkit framework and baseline fonts. Dependencies are resolved by Pacman. A graphical polkit authentication agent is a later desktop integration requirement. Package availability and local compositor compatibility remain unverified. Review transaction and create a fresh coordinated recovery checkpoint before installation. Do not publish raw session or hardware identifiers.

## Preflight acceptance and installation

Logind active, seat devices enumerated, all six proposed packages available from the official extra repository, memory and storage sufficient. No local active graphical session was demonstrated. Create a new paired checkpoint before installation, using the archive procedure in [Snapshot Recovery](snapshot-recovery.md) with a dynamically assigned snapshot number instead of the original baseline number. Keep package and boot changes quiescent.

```bash
sudo bash <<'EOF'
set -euo pipefail
umask 077
mountpoint -q /.snapshots
mountpoint -q /boot
test "$(findmnt -n -o FSROOT /.snapshots)" = "/@snapshots"
test ! -e /var/lib/pacman/db.lck
grub-script-check /boot/grub/grub.cfg
SNAP_ID="$(snapper -c root create --type single --description "OXY7 - Pre Hyprland Desktop" --userdata "important=yes" --print-number)"
SNAP="/.snapshots/$SNAP_ID/snapshot"
BASE="/.snapshots/recovery"
DEST="$BASE/baseline-$SNAP_ID"
test ! -e "$DEST"
btrfs property get -ts "$SNAP" ro | grep -Fxq 'ro=true'
install -d -m 700 "$BASE"
STAGE="$(mktemp -d "$BASE/.baseline-$SNAP_ID.XXXXXX")"
tar --one-file-system -czf "$STAGE/boot.tar.gz" -C /boot .
pacman -Q > "$STAGE/packages.txt"
ls -1 /usr/lib/modules > "$STAGE/kernel-modules.txt"
printf 'snapshot_id=%s\ncreated_at=%s\nrunning_kernel=%s\n' "$SNAP_ID" "$(date -Iseconds)" "$(uname -r)" > "$STAGE/checkpoint.txt"
tar -dzf "$STAGE/boot.tar.gz" -C /boot
test ! -e /var/lib/pacman/db.lck
diff -qr "$SNAP/var/lib/pacman/local" /var/lib/pacman/local
diff -qr "$SNAP/usr/lib/modules" /usr/lib/modules
(cd "$STAGE"; sha256sum boot.tar.gz packages.txt kernel-modules.txt checkpoint.txt > SHA256SUMS; sha256sum -c SHA256SUMS)
mv -T "$STAGE" "$DEST"
echo "SNAPSHOT_ID=$SNAP_ID"
echo PRE_DESKTOP_CHECKPOINT=PASS
EOF
```

Only after checkpoint success, review and execute the full upgrade transaction. Stop for unexpected removals or replacements.

```bash
sudo pacman -Syu --needed hyprland kitty xdg-desktop-portal-hyprland xdg-desktop-portal-gtk polkit ttf-dejavu
pacman -Q hyprland aquamarine kitty xdg-desktop-portal-hyprland xdg-desktop-portal-gtk polkit ttf-dejavu
Hyprland --version
systemctl --failed
sudo snapper -c root list
free -h
```

Installation, local compositor launch and post-install memory qualification remain pending. Do not launch the compositor through SSH. No display manager or DRM permission changes. The local paired checkpoint is not an external backup or verified boot restoration.

## Installation acceptance and first-launch preparation

Paired pre-desktop checkpoint passed all four archive checksums. The official package transaction installed 143 packages (616.70 MiB installed size), completed all 15 hooks, and package readback confirmed Hyprland 0.57.2 and Aquamarine 0.16.0. All five reported build/runtime library versions matched. No failed system units were reported. Installation: PASS. The compositor has not yet been launched; CLI memory measurements are not desktop performance evidence.

Inspect the installed configuration examples and supported CLI before authoring version-specific configuration:

```bash
pacman -Ql hyprland | grep -Ei '(\.conf$|\.lua$|example|config)'
Hyprland --help
ls -la ~/.config/hypr 2>/dev/null || true
systemctl status getty@tty1.service --no-pager -l
systemctl get-default
systemctl is-active NetworkManager sshd
```

Initial design: preferred display mode, scale 1, dwindle layout, 2 px border, violet accent, dark background, no blur, shadows or animations, Kitty terminal and manual local TTY launch. Validate configuration syntax against the installed version. No display manager or permission changes. Local input, display, renderer and compositor acceptance remain pending. Do not publish raw runtime output or personal identifiers.

## Native Lua configuration discovery

Installed Hyprland exposes a native Lua example at /usr/share/hypr/hyprland.lua, API metadata at /usr/share/hypr/stubs/hl.meta.lua and the --verify-config CLI option. No existing user configuration was observed. Local getty and remote access services were active. Retain the existing boot target. Use native Lua as the proposed configuration baseline rather than legacy syntax.

```bash
cat /usr/share/hypr/hyprland.lua
ls -lh /usr/share/hypr/stubs/hl.meta.lua
command -v start-hyprland || true
command -v luac || true
Hyprland --verify-config --config /usr/share/hypr/hyprland.lua
echo "CONFIG_VERIFY_EXIT=$?"
```

Inspect the actual example before authoring portable configs/hypr/hyprland.lua and optional modules. Proposed visual defaults: dwindle, inner gaps 5, outer gaps 10, border 2, rounding 6, scale 1, seven workspaces, no blur, shadows or animations. Validate syntax before local launch. No personal identifiers or device-specific selectors in public configuration. Runtime compatibility and default configuration validation remain pending.

## Native example acceptance and first launch

The installed Lua example returned config ok and exit zero. An offline IPC socket warning was observed; live IPC remains untested. The native launcher and luac were available. Repository foundation files are configs/hypr/hyprland.lua and configs/kitty/kitty.conf. Their APIs are derived from the installed example; custom offline and runtime validation remain pending. Workspace names are logical assignments, not persistent named workspace rules. Background color is applied to Kitty; desktop wallpaper is deferred.

Clone the feature branch into a new directory, validate the exact checked-out configuration, then install only if destination files do not already exist. Do not overwrite existing user configuration. Run as the ordinary user, not root.

```bash
git clone --branch feat/arch-migration-foundation --single-branch https://github.com/OXY7O/violet-linux-desktop.git "$HOME/violet-linux-desktop"
cd "$HOME/violet-linux-desktop"
git rev-parse HEAD
luac -p configs/hypr/hyprland.lua
Hyprland --verify-config --config "$PWD/configs/hypr/hyprland.lua"
```

After both validators pass, run:

```bash
cd "$HOME/violet-linux-desktop"
( set -eu; test ! -e "$HOME/.config/hypr/hyprland.lua"; test ! -e "$HOME/.config/kitty/kitty.conf"; install -Dm644 configs/hypr/hyprland.lua "$HOME/.config/hypr/hyprland.lua"; install -Dm644 configs/kitty/kitty.conf "$HOME/.config/kitty/kitty.conf" )
```

Log in physically at a local TTY as the ordinary user. Check `loginctl show-session "$XDG_SESSION_ID" -p Active -p Remote -p Seat` (expected yes, no, seat0). Run `start-hyprland`. Open Kitty with Super+Enter, test input and workspace switching, and run `hyprctl monitors`, `hyprctl configerrors`, `eglinfo -B` and `free -h` in the graphical terminal. Exit with Super+Shift+E. If launch fails, return to a local TTY using Ctrl+Alt+F2 and inspect sanitized crash evidence; do not force software rendering or change device permissions. Keep SSH available. No display manager or automatic startup yet.

## Configuration deployment acceptance and remote administration

The foundation revision was checked out at the expected commit, Lua syntax and native offline configuration validation passed, and both user configuration files were deployed. Local seat status was reported active and non-remote. Live compositor and IPC acceptance remain pending.

Start `start-hyprland` from the local ordinary-user TTY and test Super+Enter. From SSH inspect:

```bash
hyprctl instances
pgrep -a -x Hyprland
pacman -Si wayvnc wayland-utils | grep -E '^(Repository|Name|Version)[[:space:]]*:'
free -h
```

Evaluate WayVNC only after checking live compositor protocol support for screen capture and virtual input. Proposed transport is loopback-only VNC through authenticated SSH forwarding, not a LAN-exposed listener. No remote desktop service is installed or enabled by this step. Compatibility remains unverified. Do not publish raw session identifiers or private network details.

## Initial runtime and remote desktop qualification

Initial graphical output and live compositor instance discovery passed. Memory use remained below 1 GiB with no swap use. Input, renderer and full desktop acceptance remain pending. WayVNC and wayland-utils were available from official extra. Review the full transaction before installing; stop for unexpected replacements or kernel changes requiring a fresh paired checkpoint.

```bash
sudo pacman -Syu --needed wayvnc wayland-utils
# Substitute the live Wayland socket name reported by hyprctl instances.
export WAYLAND_DISPLAY=wayland-1
export XDG_RUNTIME_DIR="/run/user/$(id -u)"
test -S "$XDG_RUNTIME_DIR/$WAYLAND_DISPLAY" && echo WAYLAND_SOCKET=PASS
wayland-info | grep -Ei 'screencopy|virtual_pointer|virtual_keyboard|image_copy_capture|image_capture_source|ext_output'
wayvnc --help
hyprctl -i 0 monitors
hyprctl -i 0 configerrors
hyprctl -i 0 systeminfo
```

The example assumes a single live compositor instance and the indicated socket name. Inspect actual protocol availability before starting WayVNC. Use loopback-only binding and SSH forwarding; do not expose VNC to LAN. Installation and remote input/capture are not yet accepted. Sanitize system information before publishing.

## Remote desktop protocol acceptance and temporary session

Live IPC, native DRM display, hardware cursor, Lua configuration with no reported errors, screencopy, virtual keyboard and pointer, and image-copy capture protocol discovery passed. WayVNC CLI was available. Actual capture and remote input remain untested. Start a temporary ordinary-user session with a 20 FPS limit, fixed output resolution and loopback-only listener. Substitute the actual live socket name.

```bash
export WAYLAND_DISPLAY=wayland-1
export XDG_RUNTIME_DIR="/run/user/$(id -u)"
wayvnc --max-fps=20 --disable-resizing --render-cursor --name="OXY7 Violet Desktop" --log-level=info 127.0.0.1 5900
```

From a separate trusted Windows client, use an authenticated SSH tunnel (documentation address only; substitute the actual private target):

```powershell
ssh -N -T -o ExitOnForwardFailure=yes -L 127.0.0.1:5900:127.0.0.1:5900 operator@192.0.2.10
```

Connect the VNC viewer to 127.0.0.1 port 5900. Verify the server listener with `ss -ltnp 'sport = :5900'`, process with `pgrep -a -x wayvnc`, system health with `systemctl --failed` and memory with `free -h`. Confirm screen capture and keyboard/mouse control. Stop the temporary server with Ctrl+C. No persistent service, LAN listener, or SSH policy change is authorized by this step. Loopback binding is not isolation from other local users; do not leave an unauthenticated server running on an untrusted multi-user host. No raw runtime identifiers are published.

## Temporary WayVNC server acceptance

Process and TCP listener readback passed: loopback-only IPv4 port 5900, 20 FPS limit, automatic resizing disabled, no failed system units. System memory use was 837 MiB versus 830 MiB before launch; this is a system-wide observation, not isolated process overhead or active streaming performance. Swap use was zero. Client tunnel, capture and remote input acceptance remain pending. Keep the temporary server and tunnel open during testing; no persistent service or network exposure changes.

## Remote capture acceptance and desktop component discovery

Operator-provided client screenshot confirms remote graphical capture, a visible Kitty terminal and Violet border. Remote keyboard and pointer actions have not been independently confirmed. No screenshot or private identifiers are published. Temporary remote desktop remains in use; session-bound persistence and local-user authentication boundaries require review before enabling a service.

```bash
pacman -Si waybar hyprpaper fuzzel mako thunar hyprpolkitagent ttf-inter ttf-jetbrains-mono-nerd papirus-icon-theme | grep -E '^(Repository|Name|Version|Installed Size)[[:space:]]*:'
systemctl --user show-environment | grep -E '^(WAYLAND_DISPLAY|HYPRLAND_INSTANCE_SIGNATURE|XDG_CURRENT_DESKTOP|XDG_SESSION_TYPE)='
ss -tnp 'sport = :5900'
hyprctl -i 0 clients
```

Read-only discovery; do not publish raw environment or client output. No package installation or persistent remote service in this step.

## Desktop component preflight

Eight proposed packages were available from official extra; ttf-inter was not found. Discover the official Inter package before installation. Live VNC TCP connection and native Wayland Kitty window were confirmed. The user manager contains Wayland and Hyprland session variables; graphical-session.target lifecycle remains unverified. Do not enable a persistent VNC service yet.

```bash
pacman -Ss '^inter-font$|^otf-inter$|^ttf-inter$'
systemctl --user is-active graphical-session.target
systemctl --user list-units --type=target
sudo pacman -Syu --needed waybar hyprpaper fuzzel mako thunar hyprpolkitagent ttf-jetbrains-mono-nerd papirus-icon-theme
```

Review transaction before confirmation; stop for unexpected removals or kernel upgrades requiring a fresh paired checkpoint. Proposed visual baseline: top Waybar, 32 px height, opaque dark surface, violet active workspace, Inter UI font, JetBrains Mono Nerd terminal font, Papirus Dark icons, no dock or heavy effects. Installation and configuration remain pending. No raw runtime identifiers published.

## Waybar foundation

Inter package discovery passed (inter-font). Both graphical-session.target and hyprland-session.target were active. The reviewed 46-package transaction listed no kernel upgrade; completion remains pending. Install inter-font with a full upgrade after the desktop transaction completes. Waybar configuration and CSS are tracked under configs/waybar. Validate JSON and preview manually before adding autostart. Existing user files must not be overwritten. Run from the ordinary-user SSH session with the live user manager environment.

```bash
sudo pacman -Syu --needed inter-font
cd "$HOME/violet-linux-desktop"
git pull --ff-only
python -m json.tool configs/waybar/config.jsonc >/dev/null
( set -eu; test ! -e "$HOME/.config/waybar/config.jsonc"; test ! -e "$HOME/.config/waybar/style.css"; install -Dm644 configs/waybar/config.jsonc "$HOME/.config/waybar/config.jsonc"; install -Dm644 configs/waybar/style.css "$HOME/.config/waybar/style.css" )
systemd-run --user --unit=oxy7-waybar-preview --collect waybar -c "$HOME/.config/waybar/config.jsonc" -s "$HOME/.config/waybar/style.css"
 journalctl --user -u oxy7-waybar-preview -n 40 --no-pager
```

Stop preview with systemctl --user stop oxy7-waybar-preview. No persistent startup or VNC lifecycle change yet. Runtime rendering and module compatibility require visual QA.

## Waybar preview acceptance

Deployment at the expected revision and live preview passed. Logs confirmed configuration and CSS loading, Hyprland IPC, persistent workspace loading and a 32 px bar. Service memory was 10.6 MiB; total system memory was 954 MiB with no swap use. JetBrains Mono Nerd Font resolved correctly; Inter resolved to DejaVu Sans, so typography acceptance is incomplete. Install or verify inter-font and restart the preview after font resolution succeeds. Persistent startup remains pending.

```bash
sudo pacman -Syu --needed inter-font
fc-match Inter
fc-match "JetBrainsMono Nerd Font"
systemctl --user restart oxy7-waybar-preview
pacman -Q waybar hyprpaper fuzzel mako thunar hyprpolkitagent inter-font ttf-jetbrains-mono-nerd papirus-icon-theme
pacman -Ql hyprpaper | grep -Ei 'conf|lua|example'
hyprpaper --help
fuzzel --help
systemctl --user cat hyprland-session.target
systemctl --failed
```

Review package transactions before confirmation. Discover installed configuration interfaces before authoring wallpaper and launcher settings. No persistent service changes or private identifiers published.

## Typography acceptance and launcher foundation

Both intended fonts resolved successfully, all nine desktop packages were installed, and no failed system units were reported. Hyprland session target binds to graphical-session.target. Fuzzel supports offline config validation. Hyprpaper ships no example identified by the package listing; wallpaper configuration remains pending. New Fuzzel and Mako configurations, Kitty font and Hyprland launcher bindings are tracked in Git. Validate and back up existing deployed files before replacement. No persistent services yet.

```bash
cd "$HOME/violet-linux-desktop"
git pull --ff-only
fuzzel --check-config --config="$PWD/configs/fuzzel/fuzzel.ini"
luac -p configs/hypr/hyprland.lua
Hyprland --verify-config --config "$PWD/configs/hypr/hyprland.lua"
```

After validators pass, back up existing user configs and install the four repository files under their corresponding ~/.config paths. Reload with hyprctl -i 0 reload, check configerrors, and open a new Kitty window. Start Mako preview with systemd-run --user --unit=oxy7-mako-preview --collect mako. Test notifications with notify-send if installed. Verify launcher and file manager shortcuts. Wallpaper and persistent lifecycle integration are deferred.

## Visual refinement

Launcher and notification rendering observed. Increase launcher row height and prompt contrast; reduce border emphasis. Increase notification margin and enable application icons. Notification icons depend on sender metadata; test with an explicit icon. Papirus Dark remains the baseline pending icon-theme review. Fuzzel icon spacing and artwork replacement are not yet accepted.

```bash
cd "$HOME/violet-linux-desktop"
git pull --ff-only
fuzzel --check-config --config="$PWD/configs/fuzzel/fuzzel.ini"
# After validation, back up both deployed files before replacing them.
# Reload Mako and reopen Fuzzel for visual QA.
notify-send -i dialog-information "OXY7 Violet Edition" "Desktop notification is operational."
```
