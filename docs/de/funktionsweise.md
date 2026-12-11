# So funktioniert's

## 1. Regeln nach dem Raumfühler

Ein Thermostat am Heizkörper misst direkt neben der warmen Rippe – es hält den Raum meist zu kalt. Raumklima nimmt einen **externen Fühler** im Raum als Maßstab:

- **Offset (empfohlen):** Das TRV bekommt laufend einen Korrekturwert (`local_temperature_calibration`), sodass seine eigene Messung der Raumtemperatur entspricht. Der Offset wird aus dem Rohwert zurückgerechnet, erst ab 0,3 °C Änderung und höchstens alle 5 Minuten gesendet; Ausreißer des Fühlers werden verworfen.
- **Sollwert-Ausgleich:** für TRVs ohne Offset – der Sollwert am TRV wird um die Differenz verschoben.
- **Notbetrieb:** Meldet der Fühler länger als 60 Minuten nichts, regelt das TRV mit eigenem Sensor weiter und der Status warnt.

## 2. Fensterlogik

- Fenster **≥ 10 s offen** → Heizung pausiert (TRV aus), Zieltemperatur bleibt gespeichert.
- Fenster **≥ 10 s zu** → alter Zustand kommt zurück.
- Verbindungsabbrüche (`unavailable`) zählen nicht als „offen“ oder „zu“.

**Fenster ohne Kontakt:** Hat ein Raum keinen Fensterkontakt (oder ist er nicht erreichbar), erkennt die Integration ein offenes Fenster am Temperatursturz: fällt es in 6 Minuten um 1 °C und ist es draußen mindestens 5 °C kälter, pausiert die Heizung. Sie läuft weiter, sobald es wieder 0,3 °C wärmer wird (frühestens nach 10, spätestens nach 30 Minuten). Hast du das Fenster schon zu, tippst du in der Übersicht auf das gestrichelte Fenster-Symbol der Kachel – dann heizt der Raum sofort weiter. Pro Raum einstellbar: Automatisch / Ja / Nein.

## 3. Absicherung bei Funk- und VPN-Aussetzern

Jeder Befehl ans TRV wird nach 20 s **geprüft**. Kam er nicht an, wird er wiederholt – mit wachsendem Abstand, danach in wachsenden Pausen von 5 bis 30 Minuten. Auch neue Befehle gehen dann nur einmal raus, solange das Gerät stumm ist. Meldet sich das TRV zurück, wird Ausstehendes sofort nachgeschickt. Zusätzlich gleicht Raumklima alle 10 Minuten Soll und Ist ab. Klappt es gar nicht, kommt eine Meldung.

**TRV602Z-Besonderheit:** Das Preset „on“ bedeutet dort *Ventil dauerhaft offen*. Raumklima nutzt automatisch „eco“ (regelt auf den gesendeten Sollwert) und fängt den gespeicherten Eco-Wert ab, den das TRV beim Preset-Wechsel lädt.

## 4. Lüftungsassistent

- **Bitte lüften:** Luftfeuchte 15 Minuten über der Grenze des Raums (Standard 70 %, Bad 75 %) – aber nur, wenn **Lüften auch trocknet** (absolute Feuchte draußen niedriger als drinnen).
- **Feinstaub (optional):** Mit PM2,5-Sensor kommt „Bitte lüften“ ab **35 µg/m³** – aber erst, wenn der Wert **15 Minuten** darüber bleibt. Eine Kerze, ein Toaster oder Staubsaugen löst damit keine Meldung aus.
- **CO₂ (optional):** Mit CO₂-Sensor kommt „Bitte lüften“ auch ab **1000 ppm** – dann unabhängig vom Wetter, denn verbrauchte Luft wird durch Lüften immer besser (Umweltbundesamt: unter 1000 ppm unbedenklich).
- **Lüftdauer** nach Außentemperatur (co2online/UBA): unter 0 °C 4 min, 0–5 °C 5 min, 5–10 °C 10 min, 10–15 °C 15 min, 15–20 °C 20 min, darüber 30 min.
- **Fenster schließen**, wenn die Zeit um ist; **Luft ausgetauscht**, wenn die Feuchte wieder unter der Grenze ist (und CO₂ unter 800 ppm) – aber frühestens nach 60 % der Lüftdauer, mindestens 4 Minuten. Ein Fühler nahe am Fenster sieht frische Luft früher als der Raum; zwei Minuten kippen ein Fenster nur. Die Mindestdauer lässt sich je Raum fest einstellen (*Einstellungen → Raum → Lüften → Mindestdauer*) – Standard ist die Automatik.
- **Raum kühlt aus:** unter Mindesttemperatur (Wohnräume 18 °C, Schlafzimmer/selten genutzt 16 °C) oder mehr als 3 °C kälter als beim Öffnen.
- **Schimmelrisiko:** dauerhaft über 70 % oder kalt und feucht.

## 5. Abwesenheit

Für die ganze Wohnung legst du fest, **wer hier wohnt** (Personen) und **welche Zone die Wohnung ist**. Eine Person gilt als da, sobald **irgendeins ihrer Handys** in der Zone ist.

| Stufe | Wann | Ziel |
|---|---|---|
| Jemand da | mindestens eine Person in der Zone | Wunschtemperatur |
| Kurz weg | alle weg, nach 30 min Wartezeit | Absenkung „kurz“ (Wohnräume 18 °C, Schlafzimmer 16 °C) |
| Länger weg | ab 24 h oder Schalter **Urlaub** | Absenkung „länger“ (16 °C) |
| Vorheizen | jemand nähert sich, näher als 10 km | Wunschtemperatur |
| Gäste da | Schalter **Gäste** | Wunschtemperatur |

**Robuste Ortung:**
- **Unmögliche Sprünge** (mehr als 300 km/h, z. B. durch ein VPN, das den Standort nach Hause verlegt) werden ignoriert. Bleibt der neue Ort länger als 30 Minuten bestehen, wird er übernommen (echte Reise).
- **Ungenaue Ortungen** (über 200 m) zählen nicht.
- Router- oder Bluetooth-Tracker ohne Koordinaten werden übergangen.

**Weitere Regeln:**
- Wer am Regler oder in der App **hochdreht**, während abgesenkt ist, setzt die Absenkung in diesem Raum für **3 Stunden** aus.
- **Urlaub** endet automatisch, sobald jemand ankommt.
- Ist niemand da, gibt es **keine Lüft-Erinnerungen** – stattdessen die Meldung „Fenster offen, niemand da“.

**Kalender (optional):** Unter *Allgemein → Anwesenheit & Absenkung → Kalender* wählst du einen `calendar.*`. Läuft gerade ein Termin, dessen Titel eines der Wörter enthält, gilt:

| Termin enthält (Standard) | Wirkung |
|---|---|
| Urlaub, Reise, Dienstreise, verreist, vacation, trip | wie Schalter **Urlaub**: Absenkung „länger weg“, sobald niemand da ist |
| Homeoffice, Home-Office, zu Hause, home office, wfh | wie **Gäste da**: es wird nicht abgesenkt |

Die Wörter sind einstellbar (Komma-getrennt, Groß-/Kleinschreibung egal). Kommt während eines „Urlaub“-Termins doch jemand nach Hause, gilt die Ortung.

**Frostnacht:** Sagt die Vorhersage für die nächsten 12 Stunden −5 °C oder kälter voraus, wird bei Abwesenheit nur **halb so tief** abgesenkt (z. B. 19 statt 16 °C bei 22 °C Wunsch). Wände und Möbel kühlen sonst stark aus, und das Aufheizen dauert lange. Abschaltbar unter *Allgemein → Heizsaison → Frostnacht: weniger absenken*.

Die Werte stammen aus den Empfehlungen der Verbraucherzentrale bzw. des vzbv: bei kurzer Abwesenheit etwa 18 °C, bei längerer nicht unter 16 °C, die Heizung nie ganz ausschalten. Jedes Grad weniger spart rund 6 % Heizenergie.

**Aufheizzeit und Vorheizen nach Ankunftszeit:** Jeder Raum lernt, wie schnell er warm wird – in °C pro Stunde, abhängig von der Außentemperatur (aus den letzten 30 Aufheizvorgängen, ab 3 gilt es). Nähert sich jemand, schätzt die Integration die Ankunftszeit aus der Geschwindigkeit der letzten Minuten. Ist die Person früher da, als die Wohnung zum Aufheizen braucht (plus 10 Minuten), wird vorgeheizt – auch jenseits der km-Grenze, aber nur bis zur eigenen Grenze „Vorheizen nach Ankunftszeit bis“ (Standard 150 km). 0 schaltet diesen Weg ab; dann gilt nur die km-Grenze. Solange noch nichts gelernt ist, gilt nur die km-Grenze.

## 5b. Außerhalb der Zeitfenster

Wer nur Heizphasen einträgt („morgens 6–8, abends 17–22"), will dazwischen nicht auf der Wunschtemperatur heizen. Die Raum-Einstellung **Außerhalb der Zeitfenster** legt das fest: Wunschtemperatur (Standard), kurz weg, länger weg oder Frostschutz (die Sicherung der Wohnung, Standard 16 °C – nie unter dem Raum-Frostschutz). Das Vorheizen vor einem Fenster bleibt bestehen, und der Schimmelschutz bleibt als Boden darüber.

**Lückenloser Zeitplan:** Wer den ganzen Tag in Blöcke teilt (z. B. 00:00–05:30 17,5 °C, 05:30–07:45 22 °C), bekommt das Vorheizen trotzdem: Ist der nächste Block wärmer und die Aufheizzeit gelernt, wird er rechtzeitig vorgezogen. Blockwechsel greifen auf die Minute. Meldet das Thermostat bei deutlich zu kalter Luft noch „heizt nicht“, zeigt die Karte **Heizt noch nicht** (mit Grund, z. B. „Thermostat misst am Heizkörper schon 21 °C“) – häufigster Grund: Die Heizungsanlage selbst ist noch in ihrer eigenen Nachtabsenkung. Dann deren Heizzeit vorziehen, sonst kann kein Thermostat vorheizen.

## 6. Schimmelschutz

Bei **längerer Abwesenheit** rechnet Raumklima aus, wie weit die Temperatur sinken darf, ohne dass die kälteste Wandstelle (Außenecke) zu feucht wird – nach dem Kriterium der **DIN 4108-2**: höchstens 80 % relative Feuchte an der Oberfläche.

```
Wandtemperatur  θsi = θaußen + fRsi · (θinnen − θaußen)
Dampfdruck der Raumluft bleibt beim Absenken gleich
→ kleinste θinnen, bei der die Wand ≤ 80 % Feuchte hat
```

- **fRsi** (Temperaturfaktor) nach Bauart: Altbau unsaniert 0,60 · Altbau saniert 0,70 · Neubau 0,80.
- Ist die Luft **trocken**, darf deutlich abgesenkt werden. Beispiel: 18 °C / 45 % bei 0 °C draußen – unbedenklich bis etwa 13 °C.
- Ist die Luft **feucht** (z. B. Bad nach dem Duschen), bleibt der Raum wärmer, bis die Feuchte gesunken ist. Warme Luft nimmt mehr Wasser auf, dadurch sinkt die Feuchte an der Wand.
- **Drei Stufen** je Raum (*Einstellungen → Raum → Lüften → Schimmelschutz*):
  **Streng nach DIN** (Standard) hebt den Sollwert so weit an, dass die kälteste Wandstelle unter 80 % bleibt – auch über den Wunsch hinaus; **Nur bis Wunsch** hebt höchstens bis zur eingestellten Wunschtemperatur an; **Aus** schaltet den Boden ab, dann fährt der Raum genau den eingestellten Wert.
- Der Boden gilt **überall**, auch für Zeitplan und Ruhezeit: Läge ein Fenster oder die Nacht-Absenkung darunter, hebt Raumklima auf die Mindesttemperatur an – im Protokoll steht dann „Schimmelschutz“ als Grund. Ausgenommen sind nur bewusste Aktionen (Boost, Ventilpflege) und die Heizpause.
- Gerechnet wird mit dem **Mittel der letzten 24 Stunden** (Wasserdampf der Raumluft), nicht mit dem Augenblickswert: Kochen, Duschen oder eine Nacht im Schlafzimmer heben den Boden nicht sofort um mehrere Grad. Der Boden liegt in **0,5-°C-Schritten**, steigt sofort und sinkt erst, wenn die Rechnung deutlich (0,7 °C) darunter liegt – das Thermostat wird nicht alle paar Minuten umgestellt. Frisch eingerichtet (weniger als 1 h Daten) zählt der aktuelle Wert mit.
- Bei **kurzer Abwesenheit** greift der Schimmelschutz bewusst nicht: Einige Stunden niedrigerer Temperatur verursachen kein Feuchteproblem. Kritisch wird es erst, wenn die Wand über Tage feucht bleibt.

## 7. Heizsaison & Heizgrenze

Geheizt wird, wenn es draußen wirklich kalt ist – maßgeblich ist die **Heizgrenze**: das Tagesmittel der Außentemperatur, oberhalb dessen ein Gebäude keine Heizung braucht (co2online: Altbau unsaniert 15–17 °C, saniert 14–16 °C, Neubau 12–15 °C).

- **Tagesmittel** = Mittel aus den **letzten 24 h** (gemessen) und den **nächsten 24 h** (Vorhersage). So reagiert die Heizung, bevor es kalt wird.
- **Heizsaison** (Standard 1. Oktober – 30. April):
  - Aus erst nach **2 milden Tagen** über Heizgrenze + 1 °C.
  - An, sobald das Mittel unter die Heizgrenze fällt.
- **Außerhalb der Saison** bleibt die Heizung aus. Ausnahme **Kälteeinbruch**: Liegt das Tagesmittel 3 Tage unter 12 °C, wird trotzdem geheizt (wie im Mietrecht).
- **Frostschutz je Raum:** Fällt ein Raum unter den eingestellten Frostschutz (Standard 5 °C), heizt er mindestens darauf – unabhängig von Zeitplan oder Abwesenheit. Es ist eine Untergrenze: Ein höherer Wunsch, Boost oder Zeitplan gilt weiter. Wieder frei ab 0,5 K darüber.
- **Sicherung der Wohnung:** Fällt ein Raum während der Heizpause unter 16 °C, heizt er zusätzlich.
- **Betriebsarten:** Automatisch, Immer heizen, Heizpause. **Heute heizen** hebt eine Pause für 24 h auf.
- **Sommerpflege:** In der Heizpause öffnet Raumklima mittwochs um 11 Uhr die Ventile für 3 Minuten, damit sie nicht festsitzen.

**Sonnenseite:** Räume mit großen Süd- oder Westfenstern kannst du als *Sonnenseite* markieren (Einstellungen → Raum → Temperatur). Zeigt die stündliche Vorhersage für die nächsten 3 Stunden überwiegend Sonne (Zustand „sonnig“ oder höchstens 30 % Bewölkung) und ist der Raum schon fast warm, heizt er **1 °C weniger** – die Sonne erledigt den Rest. Das gilt, bis die Sonne laut Vorhersage weg ist (kein Hin und Her). Braucht eine Wetterquelle `weather.*` mit stündlicher Vorhersage.

## 8. Präsenzmelder

Pro Raum lassen sich ein oder mehrere Präsenz- oder Bewegungsmelder eintragen (*Einstellungen → Raum → Präsenzmelder*). Raumklima unterscheidet zwei Arten – und vertraut ihnen unterschiedlich stark:

| | mmWave (Radar) | PIR (Bewegungsmelder) |
|---|---|---|
| Beispiele | Aqara FP2/FP1E, Everything Presence, Tuya-Radar | Hue Motion, IKEA, Aqara P1 |
| sieht | auch Stillsitzende und Schlafende | nur Bewegung |
| Raum gilt als leer | 3 min nach der letzten Meldung | 20 min nach der letzten Bewegung |
| zählt für „jemand zu Hause“ | ja | nur wenn eingeschaltet (Haustiere!) |
| leeren Raum automatisch absenken | ja (Wohnraum, Küche, selten genutzt) | nur wenn eingeschaltet |

Die Art wird aus der Geräteklasse erkannt (`occupancy`/`presence` = mmWave, `motion` = PIR) und kann je Raum fest eingestellt werden. Ist ein Melder nicht erreichbar, wird er ignoriert; sind alle weg, wird nie abgesenkt.

**Jemand zu Hause:** Sieht ein Melder jemanden, gilt die Wohnung als bewohnt – auch wenn alle Handys weg sind (Besuch, Kinder ohne Handy, Handy aus). Unter *Allgemein → Anwesenheit → Präsenzmelder zählen*: **nur mmWave** (Standard), **mmWave + PIR** oder **keine**. Im **Urlaub** zählen Melder nie – die Katze vor dem Radar beendet den Urlaub nicht.

**Leeren Raum absenken:** Ist der Raum eine einstellbare Zeit leer (Standard 30 min), heizt er um einen einstellbaren Wert weniger (Standard 1,5 °C) – nie unter „kurz weg“ und den Schimmelschutz. Kommt jemand herein, geht es sofort zurück auf den Wunsch. *Automatisch* heißt: nur in Wohnraum, Küche und selten genutzten Räumen und nur mit mmWave-Melder. Schlaf-, Kinderzimmer und Bad bleiben warm, außer du schaltest es ausdrücklich ein. Heizkörper reagieren träge – bei kurzen Abwesenheiten spart das wenig, darum die Wartezeit.

**Bei Anwesenheit:** Mit einer Temperatur dort heizt der Raum, sobald ein mmWave-Melder ihn „… wenn belegt seit“ (Standard 5 min) belegt sieht, und kehrt nach „… zurück nach“ (Standard 5 min) ohne Belegung zum Wert von vorher zurück – Wunsch, Zeitplan oder Absenkung. Kurze Aussetzer unterbrechen nicht. PIR zählt nur auf Wunsch. „Leeren Raum absenken → Automatisch“ ist dann aus.

**Lichtsignal:** Ist ein Raum laut Melder leer, blinken seine Lampen nicht.

## Vorrang

1. Fenster offen → Pause
2. Heizpause → aus (außer Frostschutz bzw. Sicherung der Wohnung)
3. Alle weg → Absenkung, aber nie unter den Schimmelschutz (in Frostnächten nur halb so tief)
4. Raum laut Präsenzmelder leer → bis zu 1,5 °C weniger
5. Sonnenseite und Sonne erwartet → 1 °C unter Wunsch
6. Sonst → Wunschtemperatur

## Feuchtequelle, Bauart und Funkbefehle

**Bauart je Raum.** Wie kalt die kälteste Wandstelle wird, hängt am Raum, nicht nur am Gebäude:
eine Außenecke (fRsi 0,62) kühlt deutlich stärker aus als eine Innenwand (0,82). Unter
*Einstellungen → Temperatur → Bauart* lässt sich das je Raum einstellen; „wie die Wohnung" übernimmt
den Wert aus dem Gebäudetyp. Ein innenliegendes Bad braucht dadurch praktisch keinen Feuchte-Boden,
eine Außenecke im Schlafzimmer deutlich mehr.

**Tagesmittel statt Momentwert.** Der Feuchte-Boden wird aus dem Mittel des Wasserdampfs der letzten
24 Stunden gerechnet – Schimmel entsteht durch anhaltende Feuchte, nicht durch eine Duschspitze.

**Warum es wärmer ist als gewünscht.** Hebt der Schutz an, steht das direkt am Raum:
„Schimmelschutz **+2,0 °C** auf 22,5 °C · 63 % Feuchte im Tagesmittel".

**Feuchtequelle statt Heizung.** Steigt die Feuchte über Stunden, obwohl geheizt wird, meldet Raumklima
das – mit Unterscheidung: ist die Außenluft trockener, hilft Lüften („lüften statt heizen"); ist sie
feuchter (November), liegt die Ursache im Raum (Wäsche, Duschen, viele Personen).

**Funkbefehle im Bericht.** Jeder Sollwertbefehl an ein Thermostat wird gezählt, samt Wiederholungen.
Im Wochenbericht stehen auffällige Räume in der Zuverlässigkeitstabelle – ein Gerät mit vielen
Wiederholungen ist meist ein Batterie- oder Funkproblem.

**Wer hat gestellt.** Änderungen von Hand nennen im Protokoll den Home-Assistant-Benutzer.

### Schimmelschutz – drei Bremsen

Die Feuchte-Rechnung allein kann in kalten Nächten 24–25 °C verlangen. Das ist physikalisch
richtig (kalte Wände, hohe Feuchte), aber keine Lösung: **Heizen beseitigt keine Feuchtigkeit.**
Deshalb greifen drei Bremsen:

1. **Offenes Fenster hat Vorrang.** Solange ein Fenster offen ist, gilt kein Feuchte-Boden – und
   die Lüftzeit zählt nicht ins 24-Stunden-Mittel. Sonst würde nach dem Schließen gegen eine
   Feuchte geheizt, die längst draußen ist.
2. **Stundenbudget.** Angehoben wird erst, wenn die Wandfläche in den letzten 24 Stunden
   mindestens **2 Stunden** über 80 % lag. Eine Stunde nach dem Duschen ist kein Schimmelrisiko.
3. **Deckel.** Höchstens **Wunsch + 1,5 K**, nachts nur **+0,5 K** (dann kann niemand lüften).
   Greift der Deckel, steht am Raum: „Feuchte zu hoch für die Wand · 63 % im Tagesmittel,
   4,1 h kritisch – bitte lüften". Der Zuschlag ist je Raum einstellbar (0–6 K, 0 = aus).
4. **Lüften schlägt Heizen.** Ist die Außenluft deutlich trockener (mindestens 2 g/m³) und liegt
   die Feuchte unter 65 % ohne Schimmelwarnung, heizt der Schutz gar nicht – Lüften trocknet dann in
   Minuten, Heizen bräuchte Stunden. Ohne Außenwerte bleibt der Schutz wie gewohnt aktiv.

Zusätzlich wird beim Überschreiten des Deckels **kein** „Raum wird nicht warm" mehr gemeldet –
der Raum kann das Ziel nicht halten, weil es aus der Feuchte kommt, nicht aus einem defekten
Heizkörper.
