#!/bin/sh
# Installe naivigator pour l'utilisateur courant (sans sudo, après install-sudo.sh).
set -eu
cd "$(dirname "$(readlink -f "$0")")"
PATH="$HOME/.local/bin:$PATH"
for c in Xvfb pulseaudio ffmpeg node npm curl unzip python3; do
  command -v "$c" >/dev/null || { echo "Manque : $c"; exit 1; }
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
Description=Navigateur pour agent IA (naivigator)

[Service]
ExecStart=$PWD/naivigator run
EOF
systemctl --user daemon-reload
cat > mcp.json <<EOF
{"mcpServers": {"naivigator": {"command": "$(command -v node)",
  "args": ["$PWD/node_modules/@playwright/mcp/cli.js", "--cdp-endpoint", "http://127.0.0.1:9222"]}}}
EOF
echo "Installé. Démarrer : naivigator start   (rien n'est lancé au démarrage de la machine)"
