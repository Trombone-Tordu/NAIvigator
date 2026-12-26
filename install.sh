#!/bin/sh
# Installe naivigator pour l'utilisateur courant (sans sudo, après install-sudo.sh).
set -eu
cd "$(dirname "$(readlink -f "$0")")"
PATH="$HOME/.local/bin:$PATH"
# say "english" "français" : langue du système
say() { case "${NAIVIGATOR_LANG:-${LC_ALL:-${LANG:-}}}" in fr*) echo "$2" ;; *) echo "$1" ;; esac; }
for c in Xvfb pulseaudio ffmpeg node npm curl unzip python3; do
  command -v "$c" >/dev/null || { say "Missing: $c" "Manque : $c"; exit 1; }
done

npm install --no-fund --no-audit @playwright/mcp@0.0.78
ls "$HOME"/.cache/ms-playwright/chromium-*/chrome-linux64/chrome >/dev/null 2>&1 ||
  npx playwright install chromium

if [ ! -x silverbullet ]; then
  tmp=$(mktemp -d)
  curl -fsSL -o "$tmp/sb.zip" \
    https://github.com/silverbulletmd/silverbullet/releases/latest/download/silverbullet-server-linux-x86_64.zip
  unzip -q "$tmp/sb.zip" silverbullet -d .
  rm -r "$tmp"
  chmod +x silverbullet
fi

mkdir -p "$HOME/.local/bin" "$HOME/.config/systemd/user" "$HOME/naivigator-notes"
chmod +x naivigator
ln -sfn "$PWD/naivigator" "$HOME/.local/bin/naivigator"
cat > "$HOME/.config/systemd/user/naivigator.service" <<EOF
[Unit]
Description=Browser for AI agents (naivigator)

[Service]
ExecStart=$PWD/naivigator run
EOF
systemctl --user daemon-reload
cat > mcp.json <<EOF
{"mcpServers": {"naivigator": {"command": "$PWD/naivigator",
  "args": ["mcp", "$(command -v node)"]}}}
EOF
say "Installed. Start with: naivigator start   (nothing runs at boot)" \
    "Installé. Démarrer : naivigator start   (rien n'est lancé au démarrage de la machine)"
