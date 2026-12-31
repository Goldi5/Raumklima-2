# Raumklima – Dokumentation

🇬🇧 [English documentation](../en/README.md) · 🇫🇷 [Documentation en français](../fr/README.md)

**Aktuelle Version: 2.0.6b18** – Änderungen siehe [CHANGELOG](../../CHANGELOG.md) · Geplant: [ROADMAP](../../ROADMAP.md)

**Raumklima** macht aus jedem Heizkörperthermostat (TRV) ein intelligentes Raumthermostat: geregelt wird nach einem echten Raumfühler, bei offenem Fenster pausiert, beim Lüften beraten, bei Abwesenheit abgesenkt – und im Sommer gar nicht erst geheizt.

![Räume](../images/raeume.png)

## Inhalt

> 📘 Neu hier? Das **[Handbuch als PDF](https://github.com/Goldi5/Raumklima-2/releases/latest/download/Raumklima-Handbuch.pdf)** erklärt Einrichtung und Alltag Schritt für Schritt.

| Seite | Worum es geht |
|---|---|
| [Installation & Einrichtung](installation.md) | Marketplace, erster Raum, Allgemein |
| [Bedienung](bedienung.md) | Dashboard, Karten, Einstellungsseite |
| [So funktioniert's](funktionsweise.md) | Regelung, Offset, Fenster, Absicherung, Lüften, Abwesenheit, Schimmelschutz, Heizsaison |
| [Benachrichtigungen](benachrichtigungen.md) | Wer bekommt was, Ruhezeit, Aktionen, Sprachansagen |
| [Sprachsteuerung](sprachsteuerung.md) | Fragen an Assist, KI-Agent anbinden, Grenzen von Alexa & Co. |
| [Referenz](referenz.md) | Alle Einstellungen, Entitäten, Ereignisse für eigene Automationen |
| [Geräte & Thermostate](geraete.md) | Was welches Gerät kann, Eigenheiten und Grenzen |
| [Häufige Fragen](faq.md) | FAQ für Einsteiger |
| [Fehlerbehebung](fehlerbehebung.md) | Probleme und Lösungen |
| [Entwickeln](entwickeln.md) | Tests, Karte bauen, Aufbau des Codes |

## Auf einen Blick

- **Regeln nach dem Raumfühler** statt nach dem Sensor direkt am Heizkörper – automatischer Offset oder Sollwert-Ausgleich. Seit 2.0.4b33 als **Beta**: mehrere Temperaturfühler in einem Raum, jeder mit eigener Korrektur und einem Thermostat zuordenbar (Raum → Geräte & Sensoren).
- **Fensterlogik:** nach 10 s offen Pause, nach 10 s zu weiter – die Einstellung bleibt erhalten.
- **Absicherung gegen Funk- und VPN-Aussetzer:** jeder Befehl wird geprüft und wiederholt.
- **Feinstaub (PM2,5):** optionaler Fühler je Raum – ab 35 µg/m³ schlägt Raumklima Lüften vor, unter 15 µg/m³ gilt die Luft als ausgetauscht.
- **Überwachungsraum:** Raum ohne Thermostat – messen, anmahnen, berichten, mit eigener großer Karte; Sollwerte werden nie angefasst.
- **Lernen & Warum:** gelernte Aufheizrate mit Zuverlässigkeit, Schlafzeiten, Anwesenheitsprofil und ein Reiter Entscheidungen mit Begründung; Prüfseite „Warum heizt der Raum (nicht)?“.
- **Lüftungsassistent:** Feuchtegrenze je Raum, optional CO₂-Sensor, Lüftdauer nach Außentemperatur, Prüfung ob Lüften überhaupt trocknet, Warnung beim Auskühlen.
- **Abwesenheit:** Bewohner + Wohnung, Absenkung „kurz weg“ / „länger weg“, Schimmelschutz nach DIN 4108-2, Vorheizen bei Annäherung, Kalendertermine („Urlaub“, „Homeoffice“), in Frostnächten weniger absenken.
- **Heizsaison:** Heizgrenze nach Tagesmittel und Wettervorhersage, Kälteeinbruch-Regel, „Heute heizen“, Sommerpflege der Ventile; Sonnenseite-Räume heizen bei Sonne 1 °C weniger.
- **Benachrichtigungen:** pro Empfänger wählbar, welche Nachrichten er bekommt; Push mit Knöpfen, optional Sprachansagen; **Lüft-Countdown auf dem Sperrbildschirm** (iPhone-Live-Aktivität, Android-Live-Update).
- **Präsenzmelder:** mmWave und PIR (PIR vorsichtiger gewichtet) – niemand wird fälschlich „weg“, solange jemand da ist; leere Räume auf Wunsch etwas kühler; Anwesenheits-Temperatur je Raum, Lampen als Anwesenheit, Vorwärmen nach gelernten Belegungszeiten.
- **Lichtsignal:** Lampen im Raum blinken blau bei „Bitte lüften“ und orange bei „Bitte schließen“ – danach wie vorher.
- **Dashboard 2.0** mit „Heute“ (Übersicht, Energie und Lernen), Raumkarten, Verlauf, Zeitleiste, Heizbericht (auch als CSV und als **PDF** für Woche, Monat und Heizsaison – per Push, E-Mail oder Download) und einer komplett bearbeitbaren Einstellungsseite – auf Deutsch, Englisch oder Französisch, je nach Sprache in Home Assistant. Die Energiekarte zeigt Zähler, Tarif, PV-Eigenverbrauch und Kosten für 7/30/90 Tage; die Lernkarte Aufheizrate, Nutzung, Lüftmuster, Präsenzprofil und Schlafzeiten. Die Verschattung fährt ausgewählte Rollläden bei Sonne und nachts – automatisch, nur als Empfehlung oder aus. Die Fußbodenheizung bekommt eine eigene, träge Regelcharakteristik mit Vorlauf/Rücklauf und Durchfluss-Warnung. Die Klimaanlage kann günstiger heizen, wenn COP und Gaspreis passen. Der PDF-Bericht kann über Home Assistants SMTP-Integration mit Anhang versendet werden. Das Lernmodell 2.0 lernt Aufheizrate, Wärmeverlust und Sonneneinfluss und stoppt früher vor dem Ziel. Die stufenlose Ventilsteuerung fährt ein `number`-Stellglied direkt. Klimaanlagen kühlen mit getrenntem Ziel und Takt-Schutz. Die Wärmeanforderung summiert alle Räume und schlägt einen Vorlauf vor. Dynamische Tarife und PV-Überschuss fließen in die Anzeige ein. Der Verlauf vergleicht Ist und Vorhersage. Der Demo-Modus zeigt simulierte Räume ohne Hardware. Der Einrichtungsassistent führt Schritt für Schritt durch alle Facetten. Die neue Einstellungsseite (**Beta**, ab 2.0.4b32) schaltest du oben in den Einstellungen mit „Neue Ansicht (Beta)“ ein.
- **Eigene Automationen:** Geräte-Auslöser wie „Bitte lüften“, „Fenster geöffnet“ oder „Heizung pausiert“.
- **Gastzugang (Beta):** ein Link für Besuch, ohne Konto in Home Assistant. Der Gast sieht die freigegebenen Räume, heizt auf Zeit und hilft bei Störungen; Rechte, Dauer und Meldungen legst du fest.
- **Batterien (Beta):** auffällige Geräte aus allen Wohnungen mit Einkaufsliste.

Getestet mit Tuya **TRV602Z** (Zigbee2MQTT) und IKEA-Fühlern, funktioniert mit jedem `climate`-Thermostat in Home Assistant – Hinweise je Gerätetyp (Shelly, Matter/Thread, Cloud …) unter [Welche Thermostate funktionieren?](installation.md#welche-thermostate-funktionieren).
