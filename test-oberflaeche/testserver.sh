#!/bin/bash
# Nur für einen Testserver: startet Home Assistant (auch nach jedem Neustart)
# und legt das Dashboard "Raumklima Test" mit der neuen Einstellungsseite an.
set -u
URL=https://raw.githubusercontent.com/Goldi5/Raumklima-2/2b96a70da7352c9ed2064d7331998ad3dab35f18/test-oberflaeche/raumklima-neu.js
SUMME=994b5e9c586fdf5bfc8c59845420e2517c2c77ad0dea90326bd35a6f3dca2a01
SYS=${SYS:-/etc/systemd/system}
ende() { echo "ABBRUCH: $*"; exit 1; }
suche() { find / \( -path /proc -o -path /sys -o -path /var/lib/docker/overlay2 -o -path /var/lib/containerd \) -prune -o "$@" -print 2>/dev/null | head -1; }

A=$(suche -path "*/.storage/auth_provider.homeassistant"); [ -n "$A" ] || ende "keine Home-Assistant-Konfiguration gefunden"
K=${A%/.storage/*}; Y=$K/configuration.yaml; [ -f "$Y" ] || ende "$Y fehlt"
WER=$(stat -c %U "$K/.storage"); GRP=$(stat -c %G "$K/.storage")
H=$(suche -path "*/bin/hass"); D=$(docker ps -a --format '{{.Names}} {{.Image}}' 2>/dev/null | grep -Ei 'home-?assistant' | head -1 | cut -d' ' -f1)
echo "Konfiguration: $K (Benutzer $WER)"; echo "Programm: ${H:-Docker ${D:-nicht gefunden}}"
[ -n "$H$D" ] || ende "Home Assistant selbst nicht gefunden"

mkdir -p "$K/www"; T=$K/www/raumklima-neu.js
curl -fsSL "$URL" -o "$T" 2>/dev/null || wget -qO "$T" "$URL" || python3 -c 'import sys,urllib.request as u;u.urlretrieve(*sys.argv[1:])' "$URL" "$T" || ende "Karte konnte nicht geladen werden"
echo "$SUMME  $T" | sha256sum -c --quiet || ende "geladene Karte ist beschädigt"
cat > "$K/raumklima-test.yaml" <<'IN'
title: Raumklima Test
views:
  - title: Beispiel
    path: beispiel
    type: panel
    cards:
      - type: custom:raumklima-settings-neu-card
        demo: true
  - title: Echte Räume
    path: echt
    type: panel
    cards:
      - type: custom:raumklima-settings-neu-card
IN
chown "$WER:$GRP" "$K/www" "$T" "$K/raumklima-test.yaml"

if grep -q raumklima-neu.js "$Y"; then echo "Dashboard ist schon eingetragen."
elif grep -q '^lovelace:' "$Y" || grep -q 'extra_module_url' "$Y" || grep -Eq '^frontend:[[:space:]]*[^[:space:]#]' "$Y"; then
  echo "HINWEIS: configuration.yaml hat schon eigene Oberflächen-Einträge, ich ändere sie nicht."
else
  cp -p "$Y" "$Y.vor-raumklima-test"
  [ -z "$(tail -c1 "$Y")" ] || echo >> "$Y"
  if grep -q '^frontend:' "$Y"; then sed -i '/^frontend:/a\  extra_module_url:\n    - /local/raumklima-neu.js' "$Y"
  else printf '\nfrontend:\n  extra_module_url:\n    - /local/raumklima-neu.js\n' >> "$Y"; fi
  cat >> "$Y" <<'IN'

lovelace:
  dashboards:
    raumklima-test:
      mode: yaml
      filename: raumklima-test.yaml
      title: Raumklima Test
      icon: mdi:flask-outline
      show_in_sidebar: true
IN
  echo "Dashboard eingetragen, alte Datei: $Y.vor-raumklima-test"
fi

if [ -n "$H" ]; then
  U=$(grep -lsE 'hass|homeassistant' "$SYS"/*.service | head -1)
  if [ -z "$U" ]; then
    U=$SYS/home-assistant.service
    cat > "$U" <<IN
[Unit]
Description=Home Assistant
Wants=network-online.target
After=network-online.target

[Service]
User=$WER
WorkingDirectory=$K
Environment=PATH=$(dirname "$H"):/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
ExecStart=$H -c $K
Restart=on-failure
RestartForceExitStatus=100
RestartSec=5

[Install]
WantedBy=multi-user.target
IN
  fi
  N=$(basename "$U"); echo "Dienst: $N"
  systemctl daemon-reload; systemctl enable "$N" 2>/dev/null; systemctl restart "$N"
else
  docker update --restart unless-stopped "$D" >/dev/null; docker restart "$D" >/dev/null
fi

echo "Home Assistant startet, ich warte bis zu 5 Minuten ..."
for _ in $(seq "${WARTE:-100}"); do
  if (exec 3<>/dev/tcp/127.0.0.1/8123) 2>/dev/null; then echo "FERTIG: http://$(hostname -I | cut -d' ' -f1):8123/raumklima-test/beispiel"; exit 0; fi; sleep 3
done
echo "Home Assistant antwortet noch nicht. Letzte Meldungen:"
if [ -n "$H" ]; then journalctl -u "$N" -n 25 --no-pager; else docker logs --tail 25 "$D"; fi; exit 1
