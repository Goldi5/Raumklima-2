#!/bin/bash
# Nur für einen Testserver: startet Home Assistant (auch nach jedem Neustart)
# und legt das Dashboard "Neue Einstellungen" an.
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
F=raumklima-neue-einstellungen.yaml
cat > "$K/$F" <<'IN'
title: Neue Einstellungen
views:
  - title: Beispiel
    path: beispiel
    type: panel
    cards:
      - type: custom:raumklima-settings-neu-card
        demo: true
IN
chown "$WER:$GRP" "$K/www" "$T" "$K/$F"

PY=python3; [ -n "$H" ] && [ -x "$(dirname "$H")/python3" ] && PY=$(dirname "$H")/python3
command -v "$PY" >/dev/null || ende "python3 fehlt"
cp -p "$Y" "$Y.sicherung-$(date +%H%M%S)"
"$PY" - "$Y" "$F" <<'IN' || ende "configuration.yaml nicht geändert, bitte die Zeilen darüber schicken"
import re, sys
pfad, datei = sys.argv[1:]
alt = s = open(pfad, encoding="utf-8").read()
if not s.endswith("\n"):
    s += "\n"
# erster Versuch: gleicher Name wie ein vorhandenes Dashboard, deshalb wieder heraus
s = s.replace("""
lovelace:
  dashboards:
    raumklima-test:
      mode: yaml
      filename: raumklima-test.yaml
      title: Raumklima Test
      icon: mdi:flask-outline
      show_in_sidebar: true
""", "")

def nach(muster, text):
    global s
    m = re.search(muster, s, re.M)
    if m:
        s = s[: m.end()] + text + s[m.end():]
    return bool(m)

def abbruch(was):
    print(f"{was} ist anders aufgebaut als erwartet:")
    print("\n".join(z for z in alt.splitlines() if re.match(r"(lovelace|frontend):|\s+(dashboards|extra_module_url|resources|mode):", z)))
    sys.exit(1)

ENDE = r"[ \t]*(?:#.*)?\n"
if "raumklima-neu.js" not in s:
    m = re.search(r"^  extra_module_url:" + ENDE + r"( *)- ", s, re.M)
    if m:
        nach(r"^  extra_module_url:" + ENDE, f"{m[1]}- /local/raumklima-neu.js\n")
    elif "extra_module_url" in s:
        abbruch("extra_module_url")
    elif not nach(r"^frontend:" + ENDE, "  extra_module_url:\n    - /local/raumklima-neu.js\n"):
        if re.search(r"^frontend:", s, re.M):
            abbruch("frontend")
        s += "\nfrontend:\n  extra_module_url:\n    - /local/raumklima-neu.js\n"
if "neue-einstellungen:" not in s:
    d = f"    neue-einstellungen:\n      mode: yaml\n      filename: {datei}\n      title: Neue Einstellungen\n      icon: mdi:flask-outline\n      show_in_sidebar: true\n"
    if not nach(r"^  dashboards:" + ENDE, d) and not nach(r"^lovelace:" + ENDE, "  dashboards:\n" + d):
        if re.search(r"^lovelace:", s, re.M):
            abbruch("lovelace")
        s += "\nlovelace:\n  dashboards:\n" + d
try:
    import yaml
except ImportError:
    yaml = None
if yaml:
    class L(yaml.SafeLoader):
        pass
    L.add_multi_constructor("!", lambda l, t, n: None)
    try:
        c = yaml.load(s, L)
        assert "neue-einstellungen" in c["lovelace"]["dashboards"]
        assert "/local/raumklima-neu.js" in c["frontend"]["extra_module_url"]
    except Exception as e:
        print("Prüfung fehlgeschlagen:", e)
        sys.exit(1)
if s != alt:
    open(pfad, "w", encoding="utf-8").write(s)
print("Dashboard „Neue Einstellungen“ ist eingetragen.")
IN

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
  if (exec 3<>/dev/tcp/127.0.0.1/8123) 2>/dev/null; then echo "FERTIG: http://$(hostname -I | cut -d' ' -f1):8123/neue-einstellungen/beispiel"; exit 0; fi; sleep 3
done
echo "Home Assistant antwortet noch nicht. Letzte Meldungen:"
if [ -n "$H" ]; then journalctl -u "$N" -n 25 --no-pager; else docker logs --tail 25 "$D"; fi; exit 1
