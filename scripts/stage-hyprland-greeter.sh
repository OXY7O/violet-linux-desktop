#!/usr/bin/env bash
set -euo pipefail
repo=$(cd "$(dirname "$0")/.." && pwd)
sudo -v
systemctl is-active sshd NetworkManager
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
sudo cat /etc/greetd/config.toml > "$work/original.toml"
release=$(python3 - "$work/original.toml" <<'PY'
import pathlib,re,sys,tomllib,shlex
c=tomllib.loads(pathlib.Path(sys.argv[1]).read_text())
assert c['default_session']['user']=='greeter'
args=shlex.split(c['default_session']['command'])
assert '/usr/bin/cage' in args
paths=[x for x in args if re.fullmatch(r'/opt/oxy7/regreet/[0-9a-f]{64}/regreet',x)]
assert len(paths)==1
print(pathlib.Path(paths[0]).parent)
PY
)
[[ $(sudo sha256sum "$release/regreet" | cut -d' ' -f1) == "${release##*/}" ]]
for f in regreet regreet.toml regreet.css violet-signature.svg; do
    sudo -u greeter test -r "$release/$f"
    [[ $(stat -c %u "$release/$f") == 0 ]]
    ! sudo -u greeter test -w "$release/$f"
done
sudo -u greeter test -r /usr/local/share/oxy7/greeter/oxy7-symbol.svg
dest=/opt/oxy7/greeter-v8
sudo mkdir -m 0755 "$dest"
cp "$repo/configs/greetd/hyprland.lua" "$work/hyprland.lua"
printf '\nhl.on("hyprland.start", function() hl.exec_cmd("%s/run-regreet") end)\n' "$dest" >> "$work/hyprland.lua"
cat > "$work/run-regreet" <<EOF
#!/usr/bin/env bash
set -u
: "\${HYPRLAND_INSTANCE_SIGNATURE:?}"
: "\${XDG_RUNTIME_DIR:?}"
"$release/regreet" --config "$release/regreet.toml" --style "$release/regreet.css" --logs "\$XDG_RUNTIME_DIR/oxy7-regreet.log"
rc=\$?
/usr/bin/hyprctl -i "\$HYPRLAND_INSTANCE_SIGNATURE" dispatch 'hl.dsp.exit()'
exit "\$rc"
EOF
cat > "$work/start" <<EOF
#!/usr/bin/env bash
set -eu
: "\${XDG_RUNTIME_DIR:?Missing PAM runtime directory}"
unset WAYLAND_DISPLAY DISPLAY HYPRLAND_INSTANCE_SIGNATURE AQ_BACKENDS
export HYPRLAND_NO_SD_VARS=1 XCURSOR_THEME=Adwaita XCURSOR_SIZE=24 HYPRCURSOR_SIZE=24
export XDG_CONFIG_HOME="\$XDG_RUNTIME_DIR/oxy7-config"
export XDG_CACHE_HOME="\$XDG_RUNTIME_DIR/oxy7-cache"
mkdir -p "\$XDG_CONFIG_HOME" "\$XDG_CACHE_HOME"
exec /usr/bin/start-hyprland -- --config "$dest/hyprland.lua"
EOF
bash -n "$work/start" "$work/run-regreet"
luac -p "$work/hyprland.lua"
Hyprland --verify-config --config "$work/hyprland.lua"
sudo install -o root -g root -m 0755 "$work/start" "$work/run-regreet" "$dest/"
sudo install -o root -g root -m 0644 "$work/hyprland.lua" "$dest/"
python3 - "$work/original.toml" "$work/candidate.toml" <<'PY'
import pathlib,re,sys,tomllib
s=pathlib.Path(sys.argv[1]).read_text()
s,n=re.subn(r'(?m)^command\s*=.*$', 'command = "/opt/oxy7/greeter-v8/start"',s)
assert n==1
tomllib.loads(s)
pathlib.Path(sys.argv[2]).write_text(s)
PY
backup=$(sudo mktemp -d /etc/greetd/oxy7-v8-backup.XXXXXX)
sudo install -m 0600 "$work/original.toml" "$backup/config.toml"
sudo install -m 0600 "$work/candidate.toml" "$backup/candidate.toml"
echo "BACKUP=$backup"
echo "Candidate staged only. Active greetd configuration unchanged."
echo REGREET_V8_STAGED=PASS
