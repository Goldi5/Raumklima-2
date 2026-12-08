# Referenz

## Einstellungen Allgemein (gelten für alle Räume)

| Einstellung | Standard | Bedeutung |
|---|---|---|
| Bewohner | – | Personen; Abwesenheit ist erst mit Bewohnern **und** Zone aktiv |
| Zone der Wohnung | – | z. B. `zone.gunterstr_berlin` – nicht unbedingt „Home“ |
| Absenken nach | 30 min | Wartezeit, bevor „kurz weg“ gilt |
| „Länger weg“ ab | 24 h | danach Absenkung „länger“ |
| Vorheizen ab | 10 km | Annäherung näher als das → vorheizen (0 = aus) |
| Vorheizen nach Ankunftszeit bis | 150 km | zusätzliche harte Grenze für das Vorheizen nach geschätzter Ankunftszeit – 0 = aus, dann gilt nur „Vorheizen ab“ |
| Heizkosten pro Jahr | – | optional, € laut Abrechnung – nur für die Euro-Schätzung im PDF-Bericht (`annual_cost`) |
| PDF-Berichte | Woche, Monat, Heizsaison | automatisch erstellen (`report_pdf`) |
| PDF per E-Mail | aus | Schalter; `raumklima` = eingebauter Versand (Zugangsdaten `mail_server`, `mail_port`, `mail_security`, `mail_user`, `mail_password`, `mail_from`, `mail_to`) oder ein `notify`-Dienst (`report_email`) |
| Präsenzmelder zählen | nur mmWave | nur mmWave / mmWave + PIR / keine – sieht ein Melder jemanden, gilt die Wohnung als bewohnt (`home_sensors`) |
| Kalender | – | `calendar.*`; laufender Termin mit „Urlaub“ o. ä. wirkt wie Urlaub, mit „Homeoffice“ o. ä. wie Gäste |
| … wie Urlaub / … zu Hause | siehe [So funktioniert's](funktionsweise.md#5-abwesenheit) | Wörter, Komma-getrennt |
| Bauart | Altbau saniert | Temperaturfaktor für den Schimmelschutz (0,60 / 0,70 / 0,80) |
| Betriebsart | Automatisch | Automatisch / Immer heizen / Heizpause |
| Heizsaison | 10-01 bis 04-30 | Format MM-TT |
| Heizgrenze | 15 °C | Tagesmittel außen (24 h gemessen + 24 h Vorhersage) |
| Kälteeinbruch unter | 12 °C | 3 Tage darunter → heizen auch außerhalb der Saison |
| Frostschutz je Raum | 5 °C | absolute Untergrenze wie am Gerät – darunter heizt der Raum immer |
| Sicherung (Wohnung) | 16 °C | zusätzliche Sicherung in der Heizpause – darunter heizt ein Raum immer |
| Sommerpflege | an | mittwochs 11 Uhr Ventile 3 min öffnen |
| Frostnacht: weniger absenken | an | Vorhersage ≤ −5 °C in 12 h → Absenkung nur halb so tief |
| Empfänger | – | je `notify`-Dienst die Nachrichtenarten |
| Ruhezeit | 22:00–07:00 | nur Dringendes laut, keine Ansagen |
| Schichtdienst | aus | lernt Bett-/Aufstehzeiten je Wochentag und erkennt auch Tagschlaf (ins Bett bis 09:00, aufstehen bis 17:00) |
| Ruhezeit senkt ab | aus | Schlafzimmer und selten genutzte Räume werden während der Ruhezeit abgesenkt, auch wenn jemand da ist |
| Erinnern alle | 5 min | Wiederholung, solange das Problem besteht |
| Wetterquelle | – | `weather.*` (mit Vorhersage) oder Außentemperatur-Sensor |
| Standort der Wohnung | – (Zone der Wohnung, sonst Home Assistant) | Koordinaten für den Sonnenstand – nur nötig, wenn die Wohnung woanders liegt als ihre Zone (unter *Wohnung → Erweitert*) |
| Fehler in HA-Glocke | an | zusätzliche Meldung in Home Assistant |

## Einstellungen je Raum

| Einstellung | Standard | Bedeutung |
|---|---|---|
| Weitere Thermostate | – | weitere `climate`-Thermostate im selben Raum (`extra_trvs`); laufen mit dem Haupt-Thermostat mit, eigener Offset/Sollwert-Ausgleich |
| Fensterkontakte | – | beliebig viele; Pause, sobald einer offen ist |
| Raumtyp | Wohnraum | setzt Standards für Wunsch, Mindesttemperatur, Feuchte, Absenkung |
> **Raumtyp ändern:** Der Typ lässt sich jederzeit umstellen (Karte *Einstellungen → Raumtyp* oder Integration → Konfigurieren). Werte, die noch auf dem Standard des alten Typs standen, übernimmt der neue Typ automatisch; selbst eingetragene Werte bleiben. Der Raum wird danach neu geladen, weil sich auch Lüft-Grenzen und Nachtregeln mit dem Typ ändern.

**Raumtypen und ihre Standardwerte** (Quellen: Umweltbundesamt für Wunschtemperaturen und Absenkung, co2online/DIN 4108-2 für Lüftung und Feuchte; alle Werte je Raum überschreibbar):
| Raumtyp | Wunsch | Absenkung kurz/länger | Lüften bis | Feuchte-Grenze |
|---|---|---|---|---|
| Wohnraum | 20 °C | 18 / 16 °C | 18 °C | 70 % |
| Küche | 19 °C | 18 / 16 °C | 18 °C | 70 % |
| Schlafzimmer | 17 °C | 16 / 16 °C | 16 °C | 70 % |
| Kinderzimmer | 20 °C | 18 / 16 °C | 18 °C | 70 % |
| Bad | 22 °C | 18 / 16 °C | 18 °C | 75 % |
| Arbeitszimmer | 20 °C | 18 / 16 °C | 18 °C | 70 % |
| Gästezimmer | 18 °C | 17 / 16 °C | 16 °C | 70 % |
| Flur | 18 °C | 16 / 15 °C | 15 °C | 70 % |
| Sportzimmer | 19 °C | 17 / 15 °C | 16 °C | 70 % |
| Selten genutzt | 17 °C | 16 / 16 °C | 16 °C | 70 % |

| Wunschtemperatur | nach Raumtyp | Wohnraum/Kinderzimmer 20 · Küche 19 · Bad 22 · Schlafzimmer/selten genutzt 17 °C |
| Absenkung „kurz weg“ | 18 °C (Schlafzimmer, selten genutzt: 16) | |
| Absenkung „länger weg“ | 16 °C | |
| Sonnenseite | aus | bei erwarteter Sonne 1 °C weniger |
| Sonne kommt aus | – (nur Vorhersage) | Fensterausrichtung N/NO/O/SO/S/SW/W/NW unter *Raum → Erweitert*; mit Azimut zählt nur Sonne, die wirklich durchs Fenster kommt – freie Sicht vorausgesetzt |
| Präsenzmelder | – | `binary_sensor`-Entitäten (`presence_sensors`) |
| Art der Melder | Automatisch | Automatisch / mmWave / PIR (`presence_kind`) |
| Leeren Raum absenken | Automatisch | Automatisch (Wohnraum, Küche, selten genutzt – nur mit mmWave) / Ja / Nein (`room_eco`) |
| … wenn leer seit | 30 min | `room_eco_after` |
| … um | 1,5 °C | `room_eco_drop`; nie unter „kurz weg“ und Schimmelschutz |
| Lichtsignal: Lampen | – | `light`-Entitäten, die bei Hinweisen blinken (`signal_lights`) |
| Lichtsignal: Blinken bei | Bitte lüften, Bitte schließen | `light_signals`: `open`, `close`, `done`, `problem` |
| CO₂-Sensor | – | optional; ab 1000 ppm „Bitte lüften“ |
| Feuchtegrenze | 70 % (Bad 75 %) | ab hier „Bitte lüften“ |
| Mindesttemperatur beim Lüften | 18 °C (Schlafzimmer, selten genutzt: 16) | darunter „Raum kühlt aus“ |
| Max. Abkühlung beim Lüften | 3 °C | |
| Fensterlogik | an | Pause bei offenem Fenster |
| Verzögerung auf / zu | 10 s / 10 s | |
| Kalibrierart | Offset | Offset / Sollwert-Ausgleich / keine |
| Einschalten mit | Automatisch | Preset zum Heizen; meidet „on“ (TRV602Z: Ventil offen) |
| Ausschalten über | Automatisch | Preset „off“, HVAC „off“ oder Minimaltemperatur |
| Drehen am TRV übernehmen | an | aus = Änderungen am Gerät werden zurückgesetzt |
| Offset ab Änderung von | 0,3 °C | |
| Mindestabstand Kalibrierung | 5 min | |
| Fühler gilt als ausgefallen nach | 60 min | |
| Befehl prüfen nach | 20 s | |
| Wiederholungen bis Meldung | 5 | |

## Entitäten je Raum

| Entität | Inhalt |
|---|---|
| `climate.<raum>` | Thermostat; `temperature` ist das **angewendete** Ziel (Zeitplan, Boost, Absenkung), `wish` der eingestellte Wunsch. Weitere Attribute: `effective_target`, `plan_reason`, `presence`, `heating_mode`, `status`, `off_source`, `offset`, `valve_position`, Lüftungswerte |
| `sensor.<raum>_status` | heizt · erreicht · Fenster offen · aus · aus (am Thermostat abgeschaltet) · Fühler/TRV fehlt · Heizpause · abgesenkt |
| `sensor.<raum>_synchronisierung` | ok · ausstehend · fehlgeschlagen |
| `sensor.<raum>_kalibrier_offset` | aktueller Offset |
| `sensor.<raum>_luftung` | ok · bitte lüften · lüftet · ausgetauscht · bitte schließen · kühlt aus |
| `sensor.<raum>_taupunkt`, `…_absolute_feuchte`, `…_empfohlene_luftdauer` | Werte |
| `binary_sensor.<raum>_fenster`, `…_problem`, `…_schimmelrisiko` | |
| `switch.<raum>_fensterlogik`, `…_luftungs_benachrichtigungen` | |
| `number.<raum>_feuchtegrenze…`, `…_mindesttemperatur…`, `…_max_abkuhlung…` | |
| `button.<raum>_wärmer_boost` | startet den Boost („Wärmer für kurze Zeit“), erneut drücken beendet ihn |
| `button.<raum>_jetzt_kalibrieren` | |

> **Warum ist ein Raum aus?** Das Attribut `off_source` an `climate.<raum>` sagt es: `user` = in Home Assistant
> abgeschaltet, `trv` = am Thermostat (eigener Zeitplan, Boost, Drehrad – bei *Erweitert → Drehen am
> Thermostat übernehmen*). Abgesenkt wird nur, was eingeschaltet ist; ausgeschaltete Räume bleiben aus.

> **Feste Heizzeiten:** Die Option `schedules` eines Raums ist eine Liste aus
> `{days, start, end, temperature}` (Tage: 0 = Montag … 6 = Sonntag, leer = jeden Tag; Zeiten „HH:MM“,
> auch über Mitternacht). `boost_temperature` (Zusatz in K) und `boost_minutes` legen den Boost fest.
> Der Zeitplan setzt nur den Sollwert – Fenster, Frost, Schimmel, Heizpause und Abwesenheit bleiben vorrangig.
> Ausnahme (Beta): Ein Fenster mit `always: true` („Auch wenn niemand da ist“) wird bei Abwesenheit nicht abgesenkt – nur Urlaub senkt dann ab.
> Bei gelerntem Raum wird rechtzeitig vorgeheizt, damit es zum Fensterbeginn warm ist.
> `schedule_fallback` legt fest, was **außerhalb** der Fenster gilt: `wish` (Standard, Wunschtemperatur), `short` (Absenkung „kurz weg“), `long` (Absenkung „länger weg“) oder `frost` (Frostschutz-Wert). Vorheizen bleibt davon unberührt.

## Entitäten der Zentrale „Allgemein“

| Entität | Inhalt |
|---|---|
| `sensor.raumklima_allgemein_anwesenheit` | home · guests · preheat · away_short · away_long; Attribute `persons` (da?, Entfernung, nähert sich) |
| `sensor.raumklima_allgemein_heizbetrieb` | heating · pause · cold_snap · heat_today · always · manual_pause; Attribute mit Tagesmitteln |
| `sensor.raumklima_allgemein_aussen_tagesmittel` | Mittel aus 24 h Messung und 24 h Vorhersage |
| `switch.raumklima_allgemein_urlaub`, `switch.raumklima_allgemein_gaste_da` | |
| `select.raumklima_allgemein_betriebsart_heizsaison` | auto · always · pause |
| `button.raumklima_allgemein_heute_heizen` | 24 h heizen |

(Die genauen Entitäts-IDs hängen von der Sprache bei der Einrichtung ab.)

## Geräte-Auslöser

Im Automationseditor: **Auslöser hinzufügen → Gerät → (Raum)**. Zur Auswahl stehen:

| Auslöser | Wann |
|---|---|
| Lüftungsassistent bittet ums Lüften | Feuchte oder CO₂ zu hoch |
| Lüftzeit erreicht – bitte schließen | empfohlene Lüftdauer vorbei |
| Raum kühlt beim Lüften aus | unter Mindesttemperatur oder zu stark abgekühlt |
| Luft ausgetauscht | Feuchte/CO₂ wieder gut |
| Fenster geöffnet / geschlossen | sofort (ohne Verzögerung), auch geschätzte Fenster ohne Kontakt |
| Heizung pausiert (Fenster) / läuft wieder | nach der Verzögerung, nur mit Fensterlogik |
| Gesundheitscheck meldet ein Problem | neues Problem im Raum |

## Ereignis für eigene Automationen

`raumklima_event` mit `type`, `state`, `room`, `entry_id` und weiteren Daten:

| `type` | `state` | weitere Daten |
|---|---|---|
| `ventilation` | `ok`, `please_open`, `airing`, `done`, `please_close`, `too_cold` | `reason` (`humidity`/`co2` bei `please_open`) |
| `window` | `open`, `closed` | `virtual` (geschätzt), `night` (Nachtlüften) |
| `heating` | `paused`, `resumed` | |
| `health` | `problem` | `code`, `title`, `severity` |

```yaml
triggers:
  - trigger: event
    event_type: raumklima_event
    event_data:
      type: ventilation
      state: please_close
actions:
  - action: light.turn_on
    target: { entity_id: light.flur }
    data: { color_name: blue, flash: short }
```

Beispiel – im Urlaub zusätzlich etwas schalten:

```yaml
triggers:
  - trigger: state
    entity_id: sensor.raumklima_allgemein_anwesenheit
    to: away_long
```
| `mold_min` / `mold_rh` | Feuchte-Boden (0,5er-Stufe) und die mittlere Feuchte der letzten 24 h, auf der er beruht |
| `rf_sent` / `rf_retries` | Funkbefehle an das Thermostat heute – gesamt und davon Wiederholungen |
