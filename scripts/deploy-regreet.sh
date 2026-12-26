#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
candidate=$(realpath "${1:?candidate required}")
digest="${2:?approved SHA256 required}"
[[ "$digest" =~ ^[a-f0-9]{64}$ ]]
[[ $(sha256sum "$candidate" | cut -d' ' -f1) == "$digest" ]]
! systemctl is-active --quiet greetd.service
! systemctl is-enabled --quiet greetd.service
systemctl is-active --quiet sshd.service
systemctl is-active --quiet NetworkManager.service
sudo -v
root=/opt/oxy7/regreet
release="$root/$digest"
sudo install -d -m 0755 "$root"
sudo mkdir -m 0755 "$release"
sudo install -o root -g root -m 0755 "$candidate" "$release/regreet"
[[ $(sudo sha256sum "$release/regreet" | cut -d' ' -f1) == "$digest" ]]
sudo install -o root -g root -m 0644 configs/greetd/{regreet.toml,regreet.css,violet-signature.svg} "$release/"
sudo -u greeter test -r "$release/violet-signature.svg"
sudo -u greeter "$release/regreet" --version
backup=$(sudo mktemp -d /etc/greetd/oxy7-backup.XXXXXX)
sudo cp -a /etc/greetd/config.toml "$backup/config.toml"
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
printf '[terminal]\nvt = 1\n\n[default_session]\ncommand = "/usr/bin/cage -s -- %s/regreet --config %s/regreet.toml --style %s/regreet.css"\nuser = "greeter"\n' "$release" "$release" "$release" > "$tmp"
sudo install -o root -g root -m 0644 "$tmp" /etc/greetd/config.toml
if ! sudo systemctl enable greetd.service; then
    sudo cp -a "$backup/config.toml" /etc/greetd/config.toml
    exit 1
fi
echo "BACKUP=$backup"
systemctl is-enabled greetd.service
pacman -Qkk greetd-regreet
echo REGREET_PERSISTENT_DEPLOYMENT=PASS
