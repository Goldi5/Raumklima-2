# Installation & Einrichtung

## Voraussetzungen

- Home Assistant **2026.5** oder neuer (für die Dashboard-Strategie; die Integration selbst läuft ab 2025.10)
- **Marketplace** in Home Assistant (früher [HACS](https://hacs.xyz))
- Pro Raum: ein Heizkörperthermostat als `climate`-Entität und ein Temperaturfühler. Luftfeuchte-Sensor und Fensterkontakte sind optional, aber empfohlen; ein CO₂-Sensor ebenfalls optional.
- Für Abwesenheit: Personen mit Handy-Ortung (Home-Assistant-App) und eine Zone für die Wohnung.

## Installation über den Marketplace

1. **Marketplace** → ⋮ → **Benutzerdefinierte Repositories** → `https://github.com/Goldi5/Raumklima-2`, Kategorie **Integration**.
2. **Raumklima** suchen und herunterladen.
3. Home Assistant neu starten.

Die Dashboard-Karten werden automatisch mitgeladen – keine extra Ressource nötig.

## Ersten Raum anlegen

**Einstellungen → Geräte & Dienste → Integration hinzufügen → Raumklima**

1. **Thermostat** wählen.
2. **Fühler & Fenster** – Raumklima schlägt Temperatur-, Feuchte- und CO₂-Fühler sowie Fensterkontakte aus demselben Bereich vor. Kurz prüfen, fertig. Mehrere Heizkörper im Raum? Die übrigen Thermostate unter **Weitere Thermostate im Raum** wählen – sie bekommen dieselben Befehle, jedes mit eigener Prüfung und eigenem Korrekturwert. Fensterkontakte gehen beliebig viele (Pause, sobald eins offen ist).
3. **Der Raum** – Raumtyp (setzt passende Standards), optional Wunschtemperatur und Absenkwerte. Technik (Kalibrierung, Preset, Verzögerungen) wird erkannt und liegt aufklappbar unter **Erweitert**.
4. **Nur beim ersten Raum: Für die ganze Wohnung** – wer wohnt hier, Zone der Wohnung, wer bekommt Benachrichtigungen, Wetterquelle, Bauart.

Danach erscheint der Raum als Gerät, und es gibt einen zweiten Eintrag **Allgemein** für alles, was die ganze Wohnung betrifft.

> **Tipp:** Vorher die eingebaute Fenstererkennung des TRV (`window_detection`) ausschalten und alte Automationen für dasselbe TRV deaktivieren.

## Weitere Räume

Wie oben, nur ohne Schritt 4 – Empfänger, Anwesenheit und Heizsaison gelten automatisch für alle Räume.

## Dashboard

- **Fertig in vier Schritten:**
  1. *Einstellungen → Dashboards → **Dashboard hinzufügen***.
  2. Wähle in der Liste **Raumklima** und tippe auf **Weiter**.
  3. Gib ihm einen Namen (z. B. „Heizung") und ein Symbol, dann **Erstellen**. Der Name ist frei wählbar,
     „Raumklima" muss es nicht heißen (und ist vielleicht schon vergeben).
  4. Fertig: Die Reiter *Räume*, *Energie*, *Verlauf & Lernen*, *Bericht*, *Protokoll* und *Einstellungen*
     werden automatisch aufgebaut und wachsen mit, wenn Räume dazukommen.

  Die Karte wird als Ressource automatisch eingetragen; eine vorhandene ältere Ressource wird auf die
  neue Version umgestellt.

  > **Raumklima steht nicht in der Liste?** Lade die Seite neu (am Computer **Strg + F5**, in der App:
  > *Einstellungen → Companion App → Frontend-Cache zurücksetzen*). Die Karten werden beim Start von
  > Home Assistant geladen – nach Installation oder Update einmal neu starten.
- **Bestehendes Dashboard umstellen:** Oben rechts **Bearbeiten** (Stift) → **Dreipunkte-Menü → Rohe
  Konfiguration bearbeiten** → den gesamten Inhalt ersetzen durch:

  ```yaml
  strategy:
    type: custom:raumklima
  ```

  **Speichern** – die Ansichten werden neu aufgebaut.
- **Zweite Wohnung:** *Wohnung anlegen* erzeugt das passende Dashboard gleich mit (Pfad `heizung-<name>`,
  Raumklima-Strategie, auf diese Wohnung gefiltert). Der Umschalter oben springt dann direkt dorthin.

  Fehlt das Dashboard (etwa weil die Wohnung vor 0.24 angelegt wurde), steht in *Einstellungen → Wohnung →
  Dashboard* der Knopf **anlegen**; die Seite prüft das beim Öffnen auch von selbst. Filter in einer eigenen
  Konfiguration: `strategy: {type: custom:raumklima, home: <Wohnung>}` – dort passt die ID der Wohnung
  ebenso wie ihr Name.
- **Raum einer Wohnung zuordnen:** gibt es mehrere Wohnungen, fragt der Assistent beim Anlegen nach der
  Wohnung. Einen bestehenden Raum umhängen: *Einstellungen → Raum → Wohnung* (die Zeile erscheint nur bei
  mehreren Wohnungen) oder *Einstellungen → Geräte & Dienste → Raumklima → Raum → Konfigurieren* – der Raum
  arbeitet danach sofort mit Bewohnern, Zone und Empfängern der anderen Wohnung.
- **Fensterkontakte oder Dachluken:** Als Fenster werden Kontakte (`binary_sensor`) **und** Luken/Dachfenster
  (`cover`) akzeptiert. Eine Luke gilt als offen, wenn sie `open`/`opening` meldet oder ihre Position über
  0 % liegt — eine Kuppel, die zum Lüften aufgeht, zählt also wie ein offenes Fenster.
- **Raum ohne Heizung (nur überwachen):** *Integration hinzufügen* → **„Nur überwachen (ohne Heizung)"**.
  Für Räume, die nur gemessen werden sollen – Fußbodenheizung ohne Aktor, Mietwohnung, Keller. Verlangt nur
  einen Temperaturfühler (Feuchte, CO₂ und Fensterkontakte sind optional); es wird nichts geschaltet.
- **Zweite Wohnung in der Integration:** *Einstellungen → Geräte & Dienste → Raumklima → Integration
  hinzufügen* bietet „Raum in einer bestehenden Wohnung" oder „Neue Wohnung" (Name, Bewohner, Zone,
  Empfänger). Jede Wohnung hat eigene Räume und ein eigenes Dashboard; Karten richten sich nach dem
  Dashboard, auf dem sie liegen – eine Wohnung zeigt also nicht die Räume der anderen.
- **Zeitplan je Raum:** im Reiter *Einstellungen* → Raum → **Zeitplan** (bis zu 30 Zeitfenster mit
  Wochentagen, Von/Bis und Zieltemperatur).
- **Reihenfolge der Räume:** nach **Stockwerk → Bereich → Name**; Räume ohne Stockwerk stehen am Ende.
  Anders sortieren: in der Dashboard-Konfiguration `strategy: {type: custom:raumklima, sort: area}` (nach
  Bereich) oder `sort: name` (nach Name) – Standard ist `floor`.
- **Eigene Dashboards:** die Karten einzeln einsetzen – siehe [Bedienung](bedienung.md).

## Welche Thermostate funktionieren?

Raumklima steuert **jedes Heizkörperthermostat, das in Home Assistant als `climate`-Entität erscheint** und dessen Temperatur sich einstellen lässt – egal ob über Zigbee, Z-Wave, WLAN, Bluetooth, Matter/Thread oder eine Cloud.

| | Wofür | Wenn es fehlt |
|---|---|---|
| **Temperatur einstellbar** (Pflicht) | Steuerung | geht nicht |
| **Eigene Temperaturmessung** | Ausgleich: wie viel wärmer es direkt am Heizkörper ist | Raumklima regelt ohne Ausgleich nach dem Raumfühler |
| **Offset-Einstellung** (Zahl wie „Temperatur-Kalibrierung“) | Korrektur direkt im Thermostat | automatisch **Sollwert-Ausgleich** – Raumklima stellt das Thermostat entsprechend höher/tiefer; geht mit jedem Gerät |
| **Ventilstellung** | Bericht, Hinweis „Heizkörper kommt kaum hinterher“ | nur diese Auswertungen fehlen |
| **Ausschalten** (Preset „aus“, Modus „aus“) | Pause bei offenem Fenster, Heizpause | Raumklima stellt die niedrigste Temperatur ein |

**Vor dem Start am Thermostat ausschalten:** eigene **Zeitpläne**, eigene **Fenstererkennung** und **Boost**/Automatik-Modi – sonst arbeiten Thermostat und Raumklima gegeneinander. Alte Automationen für dieselben Thermostate deaktivieren.

### Hinweise je Gerätetyp

- **Zigbee (z. B. Tuya, Aqara, Danfoss, Bosch, Moes):** meist mit Offset-Einstellung und eigener Temperatur – ideal. Tuya-Geräte über Zigbee2MQTT melden den Offset oft erst nach dem ersten Setzen; das erledigt Raumklima automatisch.
- **Shelly (Shelly TRV, Shelly BLU TRV über BLU-Gateway):** erscheinen über die offizielle Shelly-Integration als `climate`-Entität. Ob Offset und Ventilstellung an Home Assistant weitergegeben werden, hängt von Modell und Firmware ab – ohne Offset greift der Sollwert-Ausgleich.
- **Matter & Thread (z. B. Eve Thermo, Bosch, Aqara):** meist keine Presets, aber Modus „aus“ – *Ausschalten über* auf **Automatisch** lassen. Oft ohne Offset → **Sollwert-Ausgleich**. Batteriebetriebene Thread-Geräte melden sich nur alle paar Sekunden: Kommt oft „Thermostat reagiert nicht“, unter *Technik* *Befehl prüfen nach* auf 30–40 s erhöhen. **Neue IKEA-Matter-Modelle (z. B. Liljebagge)** melden `hvac_action` oft dauerhaft auf `heating`; Raumklima ignoriert das per Workaround, sobald der Raumfühler den Sollwert erreicht hat – bis die Firmware/Integration den Leerlauf korrekt meldet.
- **Cloud-Geräte (z. B. Tado, Netatmo):** funktionieren, reagieren aber verzögert. Raumklima prüft jeden Befehl und wiederholt ihn – bei häufigen Meldungen *Befehl prüfen nach* erhöhen. Ohne Internet keine Steuerung.
- **Homematic, Z-Wave & Co.:** wie oben – Hauptsache `climate`-Entität. Bei Funk mit Duty-Cycle (Homematic) lieber nicht zu oft verstellen; die Bremse gegen zu viele Befehle schützt zusätzlich.

### Geprüfte Thermostate

| Thermostat | Anbindung | Status |
|---|---|---|
| Tuya TRV602Z | Zigbee2MQTT | ✅ getestet (Offset, Ventilstellung, Presets) |
| Moes BRT-100-TRV | Zigbee2MQTT | ✅ getestet (Ventilstellung über eigenes Positions-Sensor, Presets, Bereich 0–35 °C) |
| Aqara Smart Radiator E1 | Zigbee2MQTT | ✅ getestet (kein Heiz-Zustand am Gerät – Status aus der Nachfrage) |
| Homematic IP WTH-2 + eTRV | Homematic IP (CCU) | ✅ getestet (Gruppe bleibt bestehen, Ventilstellung am eTRV) |
| Shelly TRV / BLU TRV | Shelly | ❔ noch nicht getestet – Erfahrungsbericht willkommen |
| Sonoff TRVZB | ZHA | ✅ Erfahrungsbericht (Offset über `number.…_lokaler_temperatur_offset`; keine Ventilstellung, keine Presets) |
| Eve Thermo, Aqara, Bosch (Matter) | Matter/Thread | ❔ noch nicht getestet |
| Bosch Smart Home (SHc) | Bosch Smart Home | ❔ Erfahrungsbericht – kein Preset, Ausschalten über den Modus |

Eigenheiten je Gerät – schlafende Thermostate, fehlender Offset, Presets, Ventilstellung – stehen unter **[Geräte & Thermostate](geraete.md)**.

Dein Thermostat läuft (oder nicht)? Bitte als [Issue](https://github.com/Goldi5/Raumklima-2/issues) melden – mit Modell, Anbindung und was funktioniert. So wächst diese Liste.

## Aktualisieren

### Beta-Versionen ausprobieren

Zwischen den stabilen Releases gibt es Vorabversionen (Kennung `b1`, `b2` … – zum Beispiel
`0.60.0b1`). Sie enthalten neue Funktionen früher, sind aber weniger geprüft.

1. **Marketplace** → **Raumklima** → ⋮ → **Neu herunterladen**
2. **Beta-Versionen anzeigen** („Show beta versions") einschalten, dann die gewünschte Vorabversion wählen
3. Home Assistant neu starten

Vorabversionen sind auf GitHub als „Pre-release" markiert. Deshalb bleiben sie aus, solange der Haken
nicht gesetzt ist, und `releases/latest` (Handbuch-Link in der Karte) zeigt weiter auf die letzte stabile
Version. Zurück geht es jederzeit über **Neu herunterladen** ohne den Haken – dann wird wieder die letzte
stabile Version installiert.

Der Marketplace zeigt neue Versionen an. Nach dem Herunterladen Home Assistant neu starten. Reine Karten-Änderungen sind nach einem Neuladen der Seite sichtbar.

## Umstieg von 0.2.x

Beim ersten Start von 0.3 wird **Allgemein** automatisch angelegt und die Empfänger, Ruhezeiten und die Wetterquelle aus deinen Räumen übernommen. Danach nur noch **Bewohner und Zone** auswählen (Einstellungsseite → Personen & Anwesenheit), damit die Abwesenheit aktiv wird.
