#!/bin/sh
# La seule partie qui demande sudo : un serveur de son, et le droit pour le
# Chromium de Playwright d'activer son bac à sable (Ubuntu 24.04+).
# Ne supprime et ne met à jour aucun paquet (vérifié avec apt-get -s).
set -eu
apt-get install -y --no-install-recommends --no-upgrade pulseaudio pulseaudio-utils

cat > /etc/apparmor.d/naivigator-chromium <<'EOF'
abi <abi/4.0>,
include <tunables/global>

profile naivigator-chromium /home/*/.cache/ms-playwright/chromium-*/chrome-linux64/chrome flags=(unconfined) {
  userns,
}
EOF
apparmor_parser -r /etc/apparmor.d/naivigator-chromium
case "${LC_ALL:-${LANG:-}}" in
  fr*) echo "OK : son et bac à sable prêts." ;;
  *) echo "OK: sound and sandbox are ready." ;;
esac
