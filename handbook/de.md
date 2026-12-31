---
title: Raumklima
subtitle: Handbuch – Heizung, die mitdenkt
lang: de
toc: Inhalt
cover_image: ../docs/images/raeume.png
footer: Raumklima für Home Assistant · github.com/Goldi5/Raumklima-2
---

# Willkommen

**Raumklima** macht aus jedem Heizkörperthermostat ein Raumthermostat, das mitdenkt. Es regelt nach einem echten Fühler im Raum, macht beim Lüften Pause, senkt ab, wenn niemand zu Hause ist, und heizt im Sommer gar nicht erst.

Dieses Handbuch erklärt Schritt für Schritt, wie du Raumklima einrichtest und im Alltag nutzt. Technisches Vorwissen brauchst du nicht – nur ein laufendes Home Assistant.

:::tip
**Kurz gesagt:** Einmal einrichten, dann läuft alles von selbst. Du musst nur noch eingreifen, wenn du etwas anders haben möchtest.
:::

## Was Raumklima für dich tut

| | |
|---|---|
| 🌡️ **Richtig messen** | Regelt nach einem Fühler mitten im Raum statt nach dem Thermostat direkt am heißen Heizkörper. |
| 🪟 **Fenster auf = Pause** | Ist ein Fenster offen, hört die Heizung auf. Danach geht es mit der alten Einstellung weiter. |
| 💨 **Lüften mit Plan** | Sagt Bescheid, wenn die Luft feucht oder verbraucht ist, wie lange gelüftet werden soll und wann es reicht. |
| 🏠 **Niemand da = sparen** | Senkt ab, wenn alle weg sind, und heizt vor, bevor jemand nach Hause kommt. |
| 🧱 **Schimmelschutz** | Senkt nie so weit ab, dass die Wände feucht werden. |
| 🍂 **Nur heizen, wenn es kalt ist** | Erkennt anhand der Wettervorhersage, ob überhaupt geheizt werden muss. |
| 📱 **Gute Nachrichten** | Schickt Hinweise aufs Handy – nachts leise. Auf Wunsch mit Lüft-Countdown auf dem Sperrbildschirm. |
| 💡 **Lichtsignal** | Lampen im Raum blinken blau, wenn gelüftet werden soll, und orange, wenn das Fenster zu soll. |
| 📈 **Bericht** | Zeigt, wie viel geheizt und gespart wurde. |

## Was du brauchst

- **Home Assistant** (Version 2025.10 oder neuer) mit dem **Marketplace** (früher HACS)
- pro Raum ein (oder mehrere) **Heizkörperthermostat**, das in Home Assistant erscheint – egal ob Zigbee, Shelly, Matter oder Cloud
- pro Raum einen **Temperaturfühler** (am besten mit Luftfeuchte)
- optional: **Fensterkontakte**, ein **CO₂-Sensor**, ein **Feinstaubfühler** (PM2,5)
- für die Anwesenheit: die **Home-Assistant-App** auf euren Handys

# Einrichten

## Schritt 1: Installieren

1. Öffne in Home Assistant den **Marketplace**.
2. Tippe oben rechts auf **⋮ → Benutzerdefinierte Repositories**.
3. Trage `https://github.com/Goldi5/Raumklima-2` ein, Kategorie **Integration**, und bestätige.
4. Suche im Marketplace nach **Raumklima** und tippe auf **Herunterladen**.
5. **Starte Home Assistant neu** (*Einstellungen → System → Neu starten*).

:::tip
Schalte vorher die eingebaute Fenstererkennung deines Thermostats aus (falls es eine hat) und deaktiviere alte Automationen für dieselben Thermostate. Sonst arbeiten beide gegeneinander.
:::

## Schritt 2: Den ersten Raum anlegen

Gehe zu **Einstellungen → Geräte & Dienste → Integration hinzufügen** und wähle **Raumklima**.

Du siehst drei Wege: **Raum ergänzen**, **Überwachung** (Raum ohne Thermostat – nur messen, anmahnen,
berichten) und **Neue Wohnung**. Für den Anfang: *Raum ergänzen*.

1. **Thermostat wählen** – das Thermostat am Heizkörper.
2. **Fühler & Fenster** – Raumklima schlägt Fühler und Fensterkontakte aus demselben Raum vor. Kurz prüfen, weiter. Hat der Raum **mehrere Heizkörper**, die übrigen Thermostate bei **Weitere Thermostate im Raum** auswählen. Fensterkontakte gehen beliebig viele.
3. **Der Raum** – wähle den **Raumtyp** (Wohnzimmer, Schlafzimmer, Bad …). Damit sind alle Werte schon sinnvoll eingestellt. Die Technik unter *Erweitert* kannst du in Ruhe lassen.
4. **Für die ganze Wohnung** (nur beim ersten Raum) – wer wohnt hier, welche Zone ist die Wohnung, wer bekommt Nachrichten, woher kommt das Wetter.

Für jeden weiteren Raum wiederholst du das – nur Schritt 4 entfällt.

## Schritt 3: Das Dashboard

Raumklima bringt ein fertiges Dashboard mit. So holst du es dir:

1. Öffne **Einstellungen → Dashboards**.
2. Tippe unten rechts auf **+ Dashboard hinzufügen**.
3. Wähle in der Liste **Raumklima** und tippe auf **Weiter**.
4. Gib ihm einen Namen (z. B. „Heizung“) und ein Symbol, dann **Erstellen**.

Das neue Dashboard erscheint links in der **Seitenleiste**. Es baut sich von selbst auf, mit den Reitern *Räume*, *Verlauf*, *Bericht*, *Protokoll* und *Einstellungen* – und wächst mit, wenn du Räume hinzufügst.

:::tip
**Raumklima steht nicht in der Liste?** Lade die Seite neu (am Computer **Strg + F5**, in der App: *Einstellungen → Companion App → Frontend-Cache zurücksetzen*). Die Karten werden beim Start von Home Assistant geladen.
:::

### Karten im eigenen Dashboard

Du möchtest die Raumklima-Karten lieber in dein bestehendes Dashboard einbauen? Das geht so:

1. Öffne dein Dashboard und tippe oben rechts auf den **Stift** (Bearbeiten).
2. Tippe auf **+ Karte hinzufügen**.
3. Gib im Suchfeld **Raumklima** ein.
4. Wähle eine Karte aus und tippe auf **Speichern**.

| Karte | Zeigt |
|---|---|
| **Raumklima – Übersicht** | alle Räume, Außentemperatur, wer zu Hause ist |
| **Raumklima – Raum** | einen Raum mit Temperatur, Bedienung und Lüften (Raum im Editor auswählen) |
| **Raumklima – Verlauf** | Temperatur, Luftfeuchte oder Zeitleiste aller Räume |
| **Raumklima – Heizbericht** | Woche und Monat, Ersparnis, Gesundheit |
| **Raumklima – Protokoll** | was wann warum passiert ist |
| **Raumklima – Einstellungen** | alle Einstellungen – am besten als eigene Seite in voller Breite |

## Die ersten 10 Minuten

Nimm dir nach der Einrichtung kurz Zeit für diese Punkte. Alles findest du im Dashboard im Reiter **Einstellungen** unter *Für die ganze Wohnung*.

:::check
- **Bewohner antippen** – wer wohnt hier?
- **Zone wählen** – welche Zone ist eure Wohnung?
- **Empfänger hinzufügen** – wer bekommt Nachrichten? Mit **Test** prüfen.
- **Wetterquelle wählen** – z. B. `weather.forecast_home`.
- **Wunschtemperaturen prüfen** – pro Raum im jeweiligen Reiter.
:::

# Im Alltag

## Die Raumkarte lesen

![Raumkarten](../docs/images/raeume.png)

- Der **Bogen** zeigt, wie warm es gerade ist, der **Punkt** das Ziel.
- Mit **− / +** stellst du die Wunschtemperatur in halben Grad ein, mit **⏻** schaltest du den Raum aus und an.
- Ist ein Fenster offen, steht unter dem Namen **„Fenster offen seit 14:32 · 12 min“**. In der Übersicht oben siehst du die Dauer neben dem Fenster-Symbol jedes Raums.
- Oben rechts steht, was der Raum gerade macht:

| Anzeige | Bedeutung |
|---|---|
| **Heizt** | Der Raum ist kälter als gewünscht und wird geheizt. |
| **Temperatur erreicht** | Alles gut, es ist warm genug. |
| **Pausiert – Fenster offen** | Ein Fenster ist offen, die Heizung wartet. |
| **Nachtlüften – Fenster offen** | Jemand schläft bei offenem Fenster. |
| **Abgesenkt – niemand da** | Alle sind weg, es wird gespart. |
| **Heizpause** | Draußen ist es mild genug. |
| **Aus** | Du hast den Raum ausgeschaltet. |
| **Fühler ausgefallen** | Der Fühler meldet sich nicht – das Thermostat regelt allein weiter. |
| **Thermostat nicht erreichbar** | Funk- oder Batterieproblem. |
| **Überwachung** | Raum ohne Thermostat – es wird nur gemessen und erinnert. |
| **Thermostat 16,5° (Abgleich −1,3°)** | Das Gerät bekommt einen um den Fühler-Versatz tieferen Sollwert; im Raum gilt weiter dein Ziel. |

## Lüften

Wird die Luft zu feucht (oder mit CO₂-Sensor: verbraucht), bekommst du **„Bitte lüften“**. Öffnest du das Fenster, läuft in der Karte ein **Countdown** mit der empfohlenen Lüftdauer – im Winter nur wenige Minuten.

- **„Luft ausgetauscht“** – du kannst schließen.
- **„Lüftzeit erreicht“** – bitte schließen.
- **„Raum kühlt aus“** – jetzt aber wirklich schließen.

Die Nachrichten haben Knöpfe: **Erledigt**, **In 15 min erinnern** und **Heute nicht mehr**.

:::tip
Lüften lohnt sich nur, wenn die Luft draußen trockener ist. Raumklima rechnet das aus und bittet dich bei feuchtem Wetter gar nicht erst ums Lüften.
:::

### Entfeuchter

Ein Entfeuchter lässt sich direkt schalten – als Steckdose/Schalter, Ventilator oder natives Entfeuchter-Gerät. Raumklima schaltet ihn ab der eigenen Einschaltschwelle ein und unter der Ausschaltschwelle wieder aus. Eine optionale **Einschaltverzögerung** (0 = sofort bis 120 min) verhindert, dass kurze Duschspitzen das Gerät starten. Hängt der Entfeuchter an einer messenden Steckdose, lassen sich Leistungs- und kWh-Sensor zuordnen; die Raumeinstellungen zeigen dann Verbrauch, Starts, Laufzeit und mit Strompreis auch die Kosten. Beide Schwellen stehen unter **Raum → Lüften & Feuchte** und sind unabhängig vom Lüfthinweis; ohne eigene Wahl gilt die Feuchtegrenze und 5 % darunter. Bei offenem Fenster bleibt er aus. Läuft er, verzichtet der Schimmelschutz auf den Heizboost; nach drei Stunden ohne Besserung schützt die Heizung wieder.

### Feinstaub (PM2,5)

Hat ein Raum einen Feinstaubfühler, kommt er als eigene Kachel dazu. Ab **35 µg/m³** bittet Raumklima
zu lüften, unter **15 µg/m³** gilt die Luft als ausgetauscht. Anders als bei der Feuchte gibt es keine
Wartezeit: Feinstaub steigt beim Kochen, bei Kerzen oder Rauch sofort.

### Raum ohne Heizung (Überwachung)

Manche Räume haben kein Thermostat – Flur, Abstellraum, Werkstatt. Für sie legst du beim Anlegen
**„Überwachung“** statt „Raum“ an: Raumklima misst dort Temperatur, Feuchte, CO₂ und Feinstaub, mahnt
Lüften an und berichtet – fasst aber **keinen Sollwert** an. Im Dashboard bekommen diese Räume eine
eigene große Karte mit denselben Messwerten, aber ohne Plus/Minus, ohne Boost und ohne Sollwert.

## Lüft-Countdown auf dem Sperrbildschirm

Mit der Home-Assistant-App siehst du den Countdown auch auf dem **Sperrbildschirm** – auf dem iPhone als Live-Aktivität (auch in der Dynamic Island), auf Android in der Benachrichtigungsleiste. Du musst das Handy nicht entsperren.

So schaltest du ihn ein:

1. Dashboard → **Einstellungen → Benachrichtigungen → Wer bekommt was**.
2. Bei deinem Handy **📱 Lüft-Countdown auf dem Sperrbildschirm** antippen.
3. Beim nächsten Lüften auf dem iPhone den Hinweis zum Sperrbildschirm bestätigen.

| Farbe | Bedeutung |
|---|---|
| 🔵 Blau, Uhr läuft | Fenster offen, so lange noch lüften |
| 🟢 Grün | Luft ausgetauscht – du kannst schließen |
| 🟠 Orange | Lüftzeit erreicht – bitte schließen |
| 🔴 Rot | Raum kühlt aus – jetzt schließen |

Ist das Fenster zu, verschwindet die Anzeige von selbst.

:::tip
**Voraussetzung:** iPhone ab iOS 17.2 und Home Assistant ab Version 2026.7. Das Handy muss Home Assistant auch unterwegs erreichen. Bleibt die Anzeige hängen: in den iPhone-Einstellungen unter *Home Assistant → Live-Aktivitäten* aus- und wieder einschalten.
:::

## Lichtsignal: Lampen zeigen es an

Nicht jeder hat das Handy in der Hand. Darum können Lampen im Raum Bescheid geben: Sie **blinken dreimal** in einer Farbe und gehen danach wieder so, wie sie vorher waren.

So richtest du es ein:

1. Dashboard → **Einstellungen** → den Raum antippen (z. B. *Bad*).
2. Bereich **Lichtsignal** → Lampe im Auswahlfeld wählen → **Lampe hinzufügen**. Das geht auch mit mehreren Lampen.
3. Bei **Blinken bei** antippen, wann es blinken soll.
4. Mit **Test** ausprobieren – die Lampen blinken blau.

| Farbe | Wann | von Anfang an |
|---|---|---|
| 🔵 Blau | Bitte lüften | an |
| 🟠 Orange | Bitte schließen / Raum kühlt aus | an |
| 🟢 Grün | Luft ausgetauscht | aus |
| 🔴 Rot | Problem mit der Heizung | aus |

:::tip
Nachts in der Ruhezeit, beim Schlafen mit offenem Fenster und wenn niemand zu Hause ist, blinkt nichts. Lampen ohne Farbe blinken einfach hell.
:::

## Präsenzmelder: Wer ist im Raum?

Mit Präsenzmeldern weiß Raumklima nicht nur, ob jemand zu Hause ist, sondern auch, **in welchem Raum**. Es gibt zwei Arten:

| Was | **mmWave** (Radar) | **PIR** (Bewegungsmelder) |
|---|---|---|
| sieht | auch Stillsitzende und Schlafende | nur Bewegung |
| Raum gilt als leer | nach 3 Minuten | erst nach 20 Minuten |
| zählt für „jemand zu Hause“ | ja | nein (Haustiere!) – einstellbar |

**mmWave ist deutlich zuverlässiger.** PIR geht auch, Raumklima ist damit aber vorsichtiger.

So richtest du es ein:

1. Dashboard → **Einstellungen** → den Raum antippen.
2. Bereich **Präsenzmelder** → Melder im Auswahlfeld wählen (dahinter steht mmWave oder PIR) → **Melder hinzufügen**.
3. **Leeren Raum absenken:** *Automatisch* lässt Wohnraum, Küche und selten genutzte Räume nach 30 Minuten ohne jemanden 1,5 °C kühler werden – nur mit mmWave. Mit **Ja** gilt es auch für andere Räume oder für PIR.

Die Raumkarte zeigt dann **„Jemand im Raum“** oder **„Raum leer seit 25 min“**. Kommt jemand herein, wird sofort wieder auf die Wunschtemperatur geheizt.

### Wärmer, solange jemand im Raum ist

Beispiel Arbeitszimmer: Niemand drin → 18,5 °C, jemand am Schreibtisch → 21 °C.

1. **Wunschtemperatur** (Raum → Temperatur) auf den Wert für den **leeren** Raum stellen, z. B. 18,5 °C.
2. Raum → **Anwesenheit → Präsenzmelder:** Melder hinzufügen, dann bei **Bei Anwesenheit** auf **Einschalten** tippen und die Temperatur wählen, z. B. 21 °C.
3. **… wenn belegt seit:** so lange muss jemand im Raum sein (Standard 5 min, 0–30). Kurz Durchgehen zählt nicht.
4. **… zurück nach:** so lange ohne Belegung, dann gilt wieder die Temperatur von vorher (Standard 5 min). Wer kürzer rausgeht, kommt in den warmen Raum zurück.

Es zählen nur **mmWave-Melder** – ein Bewegungsmelder sieht auch die Katze. Unter *Weitere Einstellungen* lässt sich „… auch Bewegungsmelder“ einschalten; dann „zurück nach“ eher auf 20 min stellen. Mit der Anwesenheits-Temperatur senkt *Leeren Raum absenken → Automatisch* nicht zusätzlich ab – der Wunsch ist ja schon der Wert für den leeren Raum. Oben in der Gruppe steht, was gerade gilt: „jemand da seit 3 min – ab 5 min 21 °C“ oder „heizt auf 21 °C“.

:::tip
Ein Melder im Wohnzimmer verhindert auch, dass Raumklima fälschlich „alle weg“ denkt – etwa wenn ein Handy aus ist oder Besuch allein da ist. Im Urlaub zählen die Melder nicht, die Katze beendet also nicht den Urlaub.
:::

**Vorwärmen nach gelernten Zeiten:** Raumklima merkt sich, wann der Raum belegt ist. War er an 3 der letzten 4 gleichen Wochentage zur selben Zeit belegt (z. B. Mo–Fr ab 08:00), wird vorher auf die Anwesenheits-Temperatur gewärmt – so früh, wie der Raum laut gelernter Aufheizzeit braucht. Kommt 30 Minuten nach dem üblichen Beginn niemand, gilt wieder der Wert von vorher. Was gelernt ist, steht unter dem Schalter („meist belegt: Mo–Fr 08:00–12:30“). Alte Gewohnheiten vergisst Raumklima nach vier Wochen.

**Lampen als Anwesenheit:** Unter *Weitere Einstellungen* lassen sich Lampen eintragen – eine eingeschaltete Schreibtischlampe heißt dann „jemand ist im Raum“. Das hilft in Räumen ohne mmWave-Melder. Lampen zählen nur für den Raum, nie für „jemand zu Hause“.

## Warum das Thermostat eine andere Zahl zeigt

Am Gerät steht manchmal ein anderer Sollwert als in der Karte – zum Beispiel **Ziel 18,0 °C**, am
Thermostat aber **16,5 °C**. Das ist gewollt: Das Thermostat misst direkt am Heizkörper, der Fühler im
Raum misst woanders. Liegt das Gerät 1,3 K zu kalt, regelt es ohne Korrektur so lange weiter, bis der
Raum 19,3 °C hat.

Raumklima **lernt diesen Versatz** („Abgleich“) und zieht ihn vom Sollwert ab. In der Karte steht dann
**„Thermostat 16,5° (Abgleich −1,3°)“** – dein Ziel bleibt 18,0 °C. Der Wert wird dauerhaft gespeichert
und alle 10 Minuten nachgeführt, damit er auch bei Geräten ankommt, die selten melden (Livisi, Homematic IP).

## Welcher Stand läuft?

Unter der Räume-Zeile in der Übersicht steht klein die Version, z. B. **„Raumklima 0.45.2“**. Das hilft,
wenn eine Änderung nicht anzukommen scheint: Erst prüfen, ob die Karte den neuen Stand geladen hat.

## Zeitplan: wann welche Temperatur

So wie bei anderen Heizungs-Integrationen: Wohnzimmer 8–20 Uhr auf 20 °C, Bad 6–16 Uhr auf 22 °C, dazwischen kühler.

1. *Raum → Zeitplan → „Zeitfenster hinzufügen“*: Wochentage antippen, von–bis wählen, mit −/+ die Temperatur dieses Fensters stellen.
2. Direkt darunter **„Außerhalb der Zeitfenster“**: **Kurz weg** oder **Länger weg** senkt zwischen den Fenstern ab, **Sicherung** hält nur den Frostschutz. Mit **Wunschtemperatur** heizt der Raum zwischen den Fenstern einfach normal weiter – dann merkt man vom Zeitplan kaum etwas. Beim ersten Zeitfenster eines Raums stellt Raumklima deshalb von selbst auf „Kurz weg“.
3. Die Raumkarte zeigt unter den Knöpfen, was gilt: „Zeitplan: 20 °C bis 20:00 · danach 17 °C“ oder „ab 06:00 22 °C · bis dahin 17 °C“.

Bist du als abwesend gemeldet, gilt die Abwesenheits-Absenkung vor dem Zeitplan. Überschneiden sich zwei Fenster, gewinnt das untere. Statt eigener Fenster gehen auch ein Zeitplan-Helfer aus Home Assistant und ein Plan-Umschalter (siehe oben).

## Wenn alle weg sind

Raumklima merkt über eure Handys, wenn niemand mehr zu Hause ist:

| Situation | Was passiert |
|---|---|
| Alle seit 30 Minuten weg | Absenken auf etwa 18 °C |
| Länger als 24 Stunden weg | Absenken auf etwa 16 °C |
| Jemand ist auf dem Heimweg | Rechtzeitig vorheizen (ab 10 km Entfernung) |
| Jemand kommt nach Hause | Wieder Wunschtemperatur |

Die Absenkung liegt nie über dem gerade gültigen Zeitplan. Fährt eine dem Raum zugeordnete Person heran, wird auch dieser Raum vorgeheizt. Ein Zeitfenster `00:00–00:00` gilt als ganzer Tag. Statt eigener Zeitfenster kann ein Raum auch einem **Zeitplan-Helfer** aus Home Assistant folgen (*Raum → Zeitplan → Weitere Einstellungen*): „an“ heißt Zeitfenster aktiv, `temperature: 21` im Datenfeld eines Blocks legt die Temperatur fest. Unter *Gilt für Personen* lassen sich neben Personen auch Schalter wie ein Gast-Schalter wählen. Neue Einträge kommen über ein Dropdown dazu; nur die gewählten Einträge erscheinen als entfernbare Chips. Wer zwischen Plänen wechselt (Arbeitszeit, frei, krank), wählt unter *Personen & Anwesenheit* einen **Plan-Umschalter** und legt je Raum fest, was in welchem Plan gilt. Wer weniger Ventilbewegungen möchte, stellt unter *Thermostat & Fühler → Kalibrierung* auf **Hysterese (auf/zu)**: Das Ventil geht dann ganz auf oder ganz zu.

Kommst du früher heim und es ist dir zu kühl: einfach hochdrehen – die Absenkung pausiert dann für 3 Stunden.

## Urlaub und Besuch

- **Urlaub:** Schalter *Urlaub* in den Einstellungen – oder ein Kalendertermin mit „Urlaub“ im Titel. Urlaub zählt nur aus dem eingestellten Kalender, das Wort muss als eigenes Wort oder Wortende stehen („Dienstreise“ ja, „Preise“ nein). Homeoffice-Termine dürfen auch in anderen Kalendern liegen. Endet automatisch, wenn ihr zurückkommt.
- **Schulferien:** Eigener Kalender mit ganztägigen Ferienterminen und „Morgens später“. Läuft heute ein Ferientermin, starten Zeitfenster, die vor 12:00 beginnen, um die eingestellte Zeit später (Standard 60 min). Die gespeicherten Zeiten bleiben unverändert.
- **Besuch:** Schalter *Gäste da* – dann wird nicht abgesenkt, auch wenn alle Bewohner unterwegs sind.

## Gastzugang: ein Link für Besuch

Für Nachbarn, Familie oder Feriengäste, die kein Konto in Home Assistant bekommen sollen. Unter
*Einstellungen → Personen & Anwesenheit → Gastzugang* trägst du einen Namen und ein Ende ein und tippst auf
**Link erzeugen**. Raumklima zeigt dir zuerst, worauf du Zugriff gibst. Nach der Bestätigung gibst du den Link oder den
QR-Code weiter.

Tippst du auf einen Gast, siehst du drei Reiter: **Zugang** mit Rechten und Gültigkeit, **Meldungen** mit dem, was aufs Handy kommt, und **Verlauf** mit Nachrichten, Geräten und Aufrufen.

### Was der Gast sieht und darf

- Unter **Räume** wählst du, welche der Gast sieht und stellt. Sind alle gewählt, gehören auch später angelegte dazu. Die Auswahl kannst du jederzeit ändern, der Link bleibt gleich.
- Wie viel der Gast sieht, legst du fest. **Wenig** zeigt Temperatur und offene Fenster, **mittel** dazu Feuchte, Entfeuchter, Außentemperatur und ob geheizt wird, **alles** dazu den Sollwert, Absenkung und die nächste Heizzeit. Ein grüner Haken zeigt, dass die Temperatur passt. An *alles* erkennt man leicht, ob die Wohnung leer steht.
- Mit **nur ansehen** kann der Gast nichts verstellen. Den Modus kannst du jederzeit ändern, der verschickte Link bleibt gleich.
- Die Überschrift der Gastseite legst du je Link selbst fest. Ohne Eingabe steht dort der Name der Wohnung.
- Unter **Hinweis auf der Gastseite** schreibst du dem Gast etwas auf, zum Beispiel wo die Batterien liegen. **Gültig ab** und **Gültig bis** kannst du später ändern, der Link bleibt gleich.

### Heizen, vorheizen, entfeuchten

- Geheizt wird nur, wenn er es möchte. Wer kurz nach dem Rechten sieht, muss nichts antippen.
- Zum Heizen wählt er **2 Stunden**, **bis heute Abend** oder **bis morgen**. So lange gilt die Wunschtemperatur, auch wenn Urlaub eingeschaltet ist. In dieser Zeit kann er jeden Raum zwischen 16 und 23 °C stellen.
- Für einen einzelnen Raum tippt er dort auf **+** oder **−**. Das gilt 2 Stunden ab dem letzten Tippen, die anderen Räume bleiben, wie sie sind.
- **Vorheizen:** Kommt der Gast heute oder morgen, meldet er Ankunft und Dauer an. Raumklima heizt rechtzeitig vorher. Kennt es die Aufheizzeit noch nicht, beginnt es 90 Minuten früher.
- Heizt ein Raum, liest der Gast, wann er ungefähr **warm** ist, sobald Raumklima die Aufheizzeit gelernt hat. In der letzten halben Stunde kann er um **2 Stunden** verlängern. Rät Raumklima zum **Lüften**, steht es auch auf seiner Seite.
- Steht im Raum ein Entfeuchter, schaltet der Gast ihn dort ein und aus. Das gilt 2 Stunden, danach regelt wieder die Feuchte.
- Mit **Heizen beenden** oder zum gewählten Ende gilt wieder deine normale Regelung. Deine eigenen Werte bleiben unverändert.
- Stellst du währenddessen selbst einen Raum, gilt dein Wert.
- **Ich bin da, ohne Heizen** ist für kurze Besuche: Die Heizung bleibt, wie sie ist, und du bekommst eine Nachricht, dass der Gast in der Wohnung ist. Raumklima weiß das nur, weil er darauf tippt. Die Seite zu öffnen löst sie nicht aus. Sie kommt höchstens alle zwölf Stunden und hängt nicht von *Meldet* ab.

### Wenn etwas ausfällt

- Mit **Störungen zeigen** bittest du den Gast um Hilfe, zum Beispiel wenn ein Fühler sich nicht meldet oder eine Batterie leer ist. Tippt er auf **Erledigt**, bekommst du eine Nachricht. In den Einstellungen siehst du, ob es geholfen hat. Liegt nichts an, steht auf der Gastseite, dass die Technik läuft. Meldet sich ein Gerät nicht, steht es sofort im Raum, nach fünf Minuten bittet die Seite ihn nachzusehen.
- Kann der Gast eine Störung nicht beheben, tippt er auf **Geht gerade nicht** und schreibt dazu, was fehlt. Du bekommst es aufs Handy. Geht ein Gerät nach **Erledigt** wieder, liest er das auf seiner Seite.
- Unter **Wo liegen die Geräte?** beschreibst du je Raum, wo Fühler und Kontakte liegen und welche Batterie hineingehört. Der Gast liest es, sobald dort etwas ausfällt.
- Zu **Wo liegen die Geräte?** kannst du je Raum ein **Foto** hinterlegen. Der Gast sieht es nur, wenn dort etwas ausfällt. Aufnahmeort und Kameradaten entfernt Raumklima.

### Meldungen und Nachrichten

- **Meldet** legt fest, wann du eine Nachricht bekommst: Heizen an, Heizen aus, Entfeuchter oder Seite geöffnet. Unter **An** wählst du, wer sie bekommt, sonst alle mit Gesundheits-Meldungen. Was innerhalb von anderthalb Minuten passiert, kommt als eine Nachricht.
- **Zusammenfassung** unter *Meldet* schickt nach dem Heizen eine Nachricht mit Dauer, offenen Fenstern und dem, was der Gast erledigt hat. Sie ersetzt „Heizen aus“.
- **Fenster nach Besuch offen** unter *Meldet* schickt eine Nachricht, wenn eine Stunde nach dem Besuch oder dem Heizen noch ein Fenster offen steht.
- Mit **Nachricht schreiben** erreicht er dich auf dem Handy, höchstens fünfmal pro Stunde. Die letzten Nachrichten stehen auch beim Gast in den Einstellungen.
- Auf Nachrichten **antwortest** du direkt beim Gast. Er bekommt keine Meldung aufs Handy, sondern liest es, wenn er seine Seite öffnet.

### Abreise und Verlängerung

- **Ich gehe jetzt** beendet das Heizen und zeigt offene Fenster. Räume ohne Fensterkontakt nennt die Seite, dort sieht der Gast selbst nach.
- Die **Abreise-Checkliste** schreibst du einmal für die Wohnung und schaltest sie je Gast ein. Er hakt die Punkte unter *Ich gehe jetzt* ab, nach 24 Stunden ist die Liste wieder leer.
- Läuft der Link in den nächsten sieben Tagen ab, kann der Gast mit **Länger bitte** um Verlängerung bitten. Du bekommst eine Nachricht und eine Mitteilung in Home Assistant und antwortest mit *+ 7 Tage*, *+ 30 Tage* oder *Nein*, gleich in der Handy-Meldung oder beim Gast.

### Seite, Verlauf und Geräte

- Beim ersten Öffnen startet eine kurze Führung. Über das Fragezeichen gibt es sie noch einmal, dazu alles zum Nachlesen.
- Der Gast kann die Seite auf den **Startbildschirm** legen, eine Anleitung steht hinter dem Fragezeichen. Auf dem iPhone zählt sie in der Geräteliste als eigenes Gerät („iPhone, Startbildschirm“).
- In der Stufe *alles* gibt es eine Kurve der letzten 24 Stunden je Raum.
- **Geräte festhalten** zeigt beim Gast, auf welchen Geräten der Link geöffnet wurde, zum Beispiel „iPhone, Safari“, wie oft und wann zuletzt. Mit **Neues Gerät** unter *Meldet* bekommst du eine Nachricht, sobald ein weiteres dazukommt. So merkst du, ob der Link weitergegeben wurde. Ein anderer Browser auf demselben Handy zählt als neues Gerät. Zusammen mit **Zugriffe festhalten** steht das Gerät auch bei jedem Eintrag im Verlauf. Gezählt wird ab dem Einschalten.
- **Als Gast ansehen** zeigt dir die Seite genau wie beim Gast. Es zählt nicht als Besuch und löst nichts aus.

:::tip
Unter **Link zeigen** siehst du Link und QR-Code jederzeit wieder. **Neuer Link** ersetzt ihn, der alte gilt dann nicht mehr. Der Link liegt dafür in Home Assistant und damit auch in deinen Backups. **Sperren** schließt
den Zugang sofort, mit **Freigeben** gilt derselbe Link wieder. **Löschen** entfernt den Gast endgültig. Tippe dafür zuerst auf seinen Namen. Damit der Link unterwegs geht, braucht Home Assistant eine sichere Adresse von außen. Nabu Casa erkennt Raumklima selbst. Nutzt du etwas anderes, trage deine https-Adresse unter *Adresse für die Links* ein.
Soll im Link nicht deine Nabu-Casa-Adresse stehen, trage dort eine eigene Domain ein, die auf dein Home Assistant zeigt.
:::

Wer den Link hat, kann ihn benutzen. An andere Geräte in Home Assistant kommt man darüber nicht. Ein Zugang gilt höchstens
92 Tage und wird danach samt Namen gelöscht. Wann jemand die Seite öffnet, wird nur gespeichert, wenn du
beim Gast **Zugriffe festhalten** einschaltest. Dann siehst du die letzten 30 Tage, und der Gast liest auf seiner Seite einen Hinweis darauf. Bei Vermietung informiere
deine Gäste darüber und sperre den Link nach der Abreise. Für dauerhafte Mieter ist der Zugang nicht gedacht.

### Batterien einkaufen

*Einstellungen → System & Diagnose → Batterien* zeigt aus allen Wohnungen, welche Geräte schwach sind, bald leer werden, sich nicht melden
oder immer wieder ausfallen. Trage einmal je Gerät den Typ ein, zum Beispiel „2× AAA“. Unter **Einkaufen** steht dann, was du brauchst.

## Heizpause im Frühling und Herbst

Ist es draußen im Tagesmittel mild (Standard: über 15 °C), macht die Heizung Pause. Ist dir trotzdem kalt: **Heute heizen** – das gilt für 24 Stunden.

## Bericht und Protokoll

![Heizbericht](../docs/images/bericht.png)

Im Reiter **Bericht** siehst du für diese Woche oder diesen Monat: wie lange geheizt wurde, wie viel die Absenkung gespart hat und ob es gemütlich war. Sonntags kommt eine kurze Zusammenfassung aufs Handy.

### Der Bericht als PDF

Jede Woche, jeden Monat und am Ende der Heizsaison entsteht ein **PDF-Bericht** (mehrseitig). Seite 1 ist die Kurzfassung **„Auf einen Blick“**: was los war, in ganzen Sätzen, dazu die drei wichtigsten Tipps. Danach folgt alles im Detail:

- eine **Note von A bis F** für dein Raumklima – mit Verlauf,
- der Vergleich zum Vorzeitraum und zum **Vorjahr**,
- jeder Raum mit kleiner **Verlaufskurve**, eine **Rangliste** und **Werktag gegen Wochenende**,
- **Feuchte-Ampel**, CO₂ und eine **Lüft-Bilanz**,
- ein **Wärmebild**, wann geheizt wird,
- **Batteriestände**, Ausfälle und **Spartipps** mit Zahlen,
- **Energie und Kosten:** Kosten mit Hochrechnung, Verbrauch für Heizung und Warmwasser, Tagesbalken mit Außentemperatur, **Kosten je Raum**, Arbeitszahl der Wärmepumpe, bezahlter Strompreis, Anteil aus PV und Batterie – bei Öl Tank, Reichweite und Marktpreis.

Per E-Mail steht die Kurzfassung direkt im Mailtext, der ausführliche Bericht hängt als PDF an.

Trägst du unter *Einstellungen → Heizung & Energie → Berichte → Weitere Einstellungen* deine **Heizkosten pro Jahr** ein, rechnet der Bericht die Ersparnis grob in **Euro** um.

- **Herunterladen:** ganz unten im Reiter **Bericht** unter *PDF-Berichte* – auf **Herunterladen** tippen. Mit den Knöpfen *Woche*, *Monat* und *Heizsaison* bekommst du sofort einen Bericht bis heute.
- **Aufs Handy:** Die Push-Nachricht hat einen Knopf **PDF öffnen**.
- **Per E-Mail:** *Einstellungen → Heizung & Energie → Berichte → PDF per E-Mail* → darunter auf **E-Mail einrichten** tippen, deinen Anbieter wählen (z. B. GMX oder Gmail), Benutzer, Passwort und Empfänger eintragen, mit **Zugang prüfen** testen und dann **Speichern & Test-Mail senden** tippen. Bei Gmail, iCloud und Outlook brauchst du ein App-Passwort.

### Energie & Tarife

Unter *Einstellungen → Heizung & Energie → Energie & Tarife* führen vier Schritte durch die Einrichtung – jeder mit einer aufklappbaren **Anleitung**, jede Zeile mit einem **?**. Raumklima rechnet dabei nur aus: es steuert weder Wärmepumpe noch Kessel.

1. **Wie heizt ihr?** Wärmepumpe, Gas, Heizöl, Fernwärme oder Strom direkt (Infrarot, Nachtspeicher). Die Wahl blendet nur die passenden Felder ein.
2. **Was wird gemessen?** Immer Gesamtzähler, die nur steigen. Bei einer Wärmepumpe Strom *und* – wenn vorhanden – erzeugte Wärme: dann ist die **Arbeitszahl gemessen**. **Warmwasser** kann einen eigenen Zähler bekommen und zählt zu den Kosten, erscheint aber als eigener Balken. Mit **Hausverbrauch** und **Netzbezug** rechnet Raumklima jede Stunde, wie viel Strom aus PV und Batterie kam – dieser Anteil kostet nichts. Misst dein Zähler Heizung *und* Warmwasser zusammen (z. B. ein Energiemanager wie Heartbeat, der die Wärmepumpe stündlich misst), stelle **„Zähler misst: Heizung + Warmwasser“** ein – dann teilt der Warmwasser-Zähler nur auf. Für Kosten bei dynamischem Strompreis immer den Zähler nehmen, der am feinsten misst. Gerechnet wird erst ab dem ersten Messwert des Zählers – ein neuer Zähler zählt also keine Grundgebühr für Monate ohne Daten.
3. **Was kostet die kWh?** Eine **Preisquelle** (am besten der Sensor deines Anbieters, z. B. 1KOMMA5°, Tibber) und beliebig viele **Reserven** (z. B. EPEX Spot), die einspringen, wenn die Hauptquelle nichts liefert. Bei dynamischem Tarif zählt jede Stunde mit ihrem eigenen Preis. Liefert der Sensor nur den Börsenpreis: unter *Preis ohne Steuern und Netzentgelt?* auf netto stellen und Netzentgelt & Abgaben eintragen – Netzentgelte ändern sich jedes Jahr zum 1. Januar.
4. **Vergleich mit Klimagerät:** nur die Leistungszahl (COP); der Strompreis kommt aus Schritt 3.

Der Reiter *Energie* zeigt oben die Kennzahlen – Kosten (mit Jahreszahl aus Gradtagen oder den letzten 12 Monaten des Zählers), Verbrauch, erzeugte Wärme, Arbeitszahl (gemessen und laut Wärmepumpe), bezahlter Ø-Preis und Strom aus PV & Akku. Darunter:

- **Wohin geht das Geld?** – Heizung, Warmwasser, Grundgebühr und was PV/Akku erspart haben.
- **Verbrauch pro Tag** (ab 60 Tagen pro Monat) mit kWh- und °C-Achse; ein Balken antippen zeigt den Tag.
- **Strompreis heute & morgen** mit „jetzt“-Strich und den günstigsten drei Stunden.
- **Wann läuft die Wärmepumpe?** – Wochentag × Stunde, darunter der Ø-Preis je Stunde.
- **Heizkennlinie deines Hauses** – Verbrauch gegen Außentemperatur: was jedes Grad Kälte kostet und ab wann das Haus nicht mehr heizen müsste.
- **Was kostet 1 kWh Wärme?** – deine Heizung im Vergleich mit Gas, Öl oder Wärmepumpe (Vergleichspreise einstellbar), dazu was der dynamische Tarif gespart hat.
- **PV & Akku** – wohin der Solarstrom ging. Mit den Akku-Sensoren „geladen“ und „entladen“ erkennt Raumklima, wenn der Akku nachts aus dem Netz lädt; dieser Strom zählt dann zum Ladepreis und nicht als kostenlos.
- **Strom im ganzen Haus** – Netzbezug × Stundenpreis plus Grundgebühr, also die Rechnung des Versorgers, aufgeteilt in Heizung und übriges Haus; mit eingetragener **Einspeisevergütung** auch „unterm Strich“.
- **Wer verbraucht die Wärme?** mit Ventilstunden und Hinweis bei auffälligen Räumen, **Preisquellen**.

Schon im **Energie-Dashboard von Home Assistant** eingerichtet? Dann zeigen die Energie-Einstellungen, was dort gefunden wurde, und **Übernehmen** füllt die leeren Felder. Ohne eigenen Hauszähler rechnet Raumklima den Hausverbrauch aus Netzbezug, PV, Einspeisung und Akku selbst.

Jedes **?** öffnet eine kurze Erklärung. Blöcke erscheinen nur, wenn die Daten da sind – ohne PV kein PV-Block, bei Öl Tank und Liter statt Strompreis. Die Lernkarte liegt jetzt im Reiter *Verlauf & Lernen*.

### Heizöl und Tank

Unter *Einstellungen → Heizung & Energie* lässt sich als Quelle **Heizöl** wählen. Ein Ölzähler in Litern wird über den Energieinhalt (Standard 10 kWh/L) umgerechnet, der Preis wird je Liter eingetragen. Optional zeigt ein **Tankfüllstandsfühler** die Restmenge; Raumklima schätzt aus dem sinkenden Füllstand Verbrauch und Resttage, ignoriert Nachfüllungen und mahnt zum Bestellen, wenn die eingestellte Restmenge oder eine Restlaufzeit von 14 Tagen erreicht ist. Kurzes Prellen des Füllstands zählt nicht als Verbrauch: gerechnet wird die Netto-Differenz zwischen zwei Tankfüllungen. Unter „Letzter Winter“ lassen sich Liter und Tage nachtragen; der Ölpreis wird beim Ändern mit Datum im Preisverlauf notiert. Optional lässt sich eine Marktpreis-Entität in €/L wählen; die Karte zeigt den aktuellen Marktpreis, den 30-Tage-Vergleich und die Differenz zu deinem Preis.

:::tip
Der Bericht kommt in der Sprache von Home Assistant: auf Deutsch, Französisch oder – bei jeder anderen Sprache – auf Englisch. Push-Nachrichten, Protokoll und Hinweise ebenso.
:::

Im Reiter **Protokoll** steht jede Entscheidung mit Begründung – praktisch, wenn du dich fragst: „Warum ist es jetzt so kalt?“

# Einstellungen

Alle Einstellungen findest du im Dashboard im Reiter **Einstellungen**. Lange Auswahllisten haben ein Suchfeld direkt über der Auswahl. Änderungen werden nach einer kurzen Pause gespeichert und gelten sofort. Unsicher, was eine Einstellung bewirkt? Tippe auf das **„?“** dahinter – dann klappt eine Erklärung auf.

:::tip
Unsicher? Lass die Standardwerte stehen. Sie folgen den Empfehlungen von Verbraucherzentrale und Umweltbundesamt.
:::

![Einstellungen](../docs/images/einstellungen.png)


## Aufbau der Einstellungen

Links stehen deine Räume, darunter die Themen **Für die ganze Wohnung**. Am Handy siehst du zuerst diese
Liste; ein Tipp öffnet den Raum oder das Thema, der Pfeil oben links führt zurück. Das Suchfeld findet jede
Einstellung nach einem Stichwort.

| Für die ganze Wohnung | Inhalt |
|---|---|
| **Wohnung** | Name, Bauart, Wetterquelle, Lernen |
| **Personen & Anwesenheit** | Bewohner, Zone, Urlaub, Gäste, Gastzugang, Homeoffice, Nacht und Ruhezeit |
| **Heizung & Energie** | Heizsaison, Heizgrenze, Zähler, Tarife, Berichte |
| **Benachrichtigungen** | Empfänger, Lüfthinweise, Sturmwarnung |
| **Darstellung** | Kacheln, Reihenfolge, Größe, Farben, Kurznamen |
| **System & Diagnose** | Gesundheit der Heizung, Werkzeuge |

| Im Raum | Inhalt |
|---|---|
| **Temperatur** | Wunsch, kurz weg, länger weg und Frostschutz auf einer Skala |
| **Zeitplan** | die Woche als Balken: antippen und rechts daneben ändern |
| **Fenster & Lüften**, **Präsenz** | Kontakte, Pausen, Feuchte, Melder |
| **Heizquellen**, **Geräte & Sensoren** | Kamin oder Klimaanlage, Thermostate, Raumfühler und Korrekturen |
| **Meldungen**, **Schimmel**, **Lernen & Verlauf** | Hinweise, Schutzstufe, gelernte Werte |

Im Menü **⋮** oben rechts liegt, was man seltener braucht: Raum kopieren, für alle Räume übernehmen, auf
Standard zurücksetzen, Selbsttest, Diagnose, Sichern und Wiederherstellen.

:::tip
Bis Version 2.0.3 sah die Seite anders aus. Wer die alte lieber mag: Menü **⋮ → Bisherige Ansicht**. Zurück geht
es dort über **⋮ → Neue Ansicht**. Umschalten können Administratoren, die Wahl gilt für die Wohnung auf allen Geräten.
:::

## Reihenfolge, Größe und Farbe

Unter *Darstellung* legst du fest, wie die Räume auf der Übersicht erscheinen:

- **Kacheln nebeneinander**: automatisch oder 1 bis 6; reicht der Platz nicht, sind es weniger
- **Kurzname**: für die Kacheln der Übersicht, etwa „Arbeitsz.“; *Kurznamen zeigen* legt fest, ob er nur bei Platzmangel, immer oder nie erscheint
- **Reihenfolge** mit ▲▼ – die erste Karte steht oben
- **Größe**: große Karte, Kachel oder ausgeblendet
- **Farbe**: acht Töne, sichtbar als Kante am Kartenkopf
- **Batterie in den Karten**: nur wenn schwach oder immer, gezeigt wird die schwächste Batterie im Raum

Änderungen wirken sofort auf allen Karten derselben Wohnung.

## Lernen und Warum

Raumklima schreibt nicht nur vor, es merkt sich auch, was in deiner Wohnung tatsächlich passiert.
Du findest das unter *Einstellungen → Raum → Lernen* und für die Wohnung unter *Wohnung → Lernen*.

| Wert | Bedeutung |
|---|---|
| **Aufheizrate** | wie schnell ein Raum wärmer wird (°C pro Stunde), gemessen aus echten Aufheizvorgängen |
| **Vorheizen für 2 K** | wie viele Minuten vor einem Zeitfenster gestartet werden muss, damit es pünktlich warm ist |
| **Zuverlässigkeit** | *noch unsicher* (unter 3 Messungen), *brauchbar* (3–5), *belastbar* (ab 6) |
| **Gerade gilt** | welche Entscheidung im Moment wirkt – und darunter **die letzten Entscheidungen mit Begründung** |

Die Begründungen kommen aus dem Entscheidungsprotokoll, das auch der Reiter *Protokoll* zeigt.
Beispiel: „Abgesenkt, weil seit 40 Minuten niemand zu Hause ist.“

### Anwesenheitsprofil

Alle 15 Minuten notiert die Zentrale, ob **jemand** zu Hause ist – nicht wer. Über vier Wochen
entsteht daraus ein Balkenbild für werktags und Wochenende, dazu ein Satz wie „meist 17:15–08:00
jemand zu Hause“. Das ist die Grundlage für Vorschläge zu Absenkzeiten und Vorheizen.

### Schlafzeiten

Aus Nachtlüften und Lichtsignalen lernt Raumklima die typische Bettzeit und Aufstehzeit (werktags und
Wochenende getrennt, ab vier Nächten). Daraus entsteht die Ruhezeit: 30 Minuten vor dem Zubettgehen
bis 30 Minuten nach dem Aufstehen – nie kürzer als eingestellt.

### Die Unterreiter im Lernbereich

Der Lernbereich ist in Reiter geteilt – je nachdem, ob du in einem Raum oder in *Allgemein* bist:

| Reiter | Wo | Was drin steht |
|---|---|---|
| **Übersicht** | Raum | Aufheizrate, Vorheizen für 2 K, Zuverlässigkeit, aktuell gültige Entscheidung |
| **Schlafen & Anwesenheit** | Allgemein | gelernte Bett- und Aufstehzeiten, Anwesenheitsprofil, Vorschlag für Vorheiz- und Absenkzeiten |
| **Entscheidungen** | beide | Verlauf mit Zeit, Entscheidung und Begründung – filterbar nach Zeitraum und Bereich |
| **So rechnet es** | beide | woher die Werte kommen und wo ihre Grenzen liegen |

Im Reiter **Entscheidungen** kannst du den Zeitraum (heute, 7 oder 14 Tage) und den Bereich wählen
(Heizen, Lüften, Anwesenheit, Gesundheit). Oben stehen drei Kennzahlen, darunter der Verlauf.
Ein Tipp auf eine Zeile klappt die vollständige Begründung auf, samt der Messwerte, die dazu geführt haben.
In *Allgemein* kommt zusätzlich eine Raumauswahl dazu.

### Warum heizt der Raum (nicht)?

Erster Reiter unter *Raum → Lernen*. Oben steht das Ergebnis („Heizt auf 21,0 °C“, „Heizt nicht – Fenster offen“), darunter
- die **Voraussetzungen** mit ✓/!: Heizsaison, Thermostat eingeschaltet, Fenster, Thermostat erreichbar, Befehle bestätigt, Raumfühler, Ventil,
- **jede Regel** in ihrer Rangfolge: welche *das Ziel bestimmt*, welche *greifen würde, aber nachrangig* ist (z. B. Zeitplan unter Boost) und welche gerade *nicht greift*.

Die Seite fragt nur ab und verändert nichts. *Neu prüfen* holt den aktuellen Stand.

### Batterie und Funk

Unter *Raum → Heizung → Geräte* steht je Batterie, wie lange sie voraussichtlich noch hält – geschätzt aus dem Verlauf der letzten Wochen (ab 7 Tagen Daten), dazu die Funkbefehle am Tag. Unter 30 Tagen meldet der Gesundheitscheck „Batterie bald leer“. Funkt ein Thermostat auffällig viel (über 150 Befehle am Tag), steht das dabei – meist steckt eine andere Automation, ein Zeitplan am Gerät oder ein zu feiner Abgleich dahinter.

## Alle Räume auf einen Blick

Die Übersicht zeigt jede Wohnung als Kacheln: Raumname, Raumtyp, die Wunschtemperatur groß, darunter
Absenkung und die Temperatur, ab der gelüftet werden soll. Kleine Symbole zeigen, ob die Fensterlogik
aktiv ist, ob Hinweise geschickt werden und ob eine Feuchtegrenze gesetzt ist. Ein Tipp öffnet den Raum.

## Zeit und Datum eintragen

Uhrzeiten öffnen einen Wähler mit zwei Rädern – Stunden und Viertelstunden – zum Durchscrollen; die
Minuten rasten in 15-Minuten-Schritten ein. Im Feld darunter kannst du die Zeit auch direkt eintippen.

Datumsfelder (etwa die Heizsaison) öffnen einen Kalender. Gespeichert werden nur Tag und Monat – das
Jahr ist egal.

# Sprachsteuerung

<!-- include: ../docs/de/sprachsteuerung.md -->

## Neu in 1.1

- **Dashboard:** „Räume“ ist die erste Ansicht; Energie hat einen eigenen Reiter, „Lernen“ liegt unter „Verlauf & Lernen“.
- **Verschattung:** Rollläden und Jalousien fahren bei Sonne und nachts – automatisch, nur als Empfehlung oder aus. Ist ein Fenster oder eine Tür des Raums offen, fährt nichts zu (Aussperren). Wegen Sonne geschlossen öffnet erst 1 K (draußen 2 K) unter den Grenzen wieder.
- **Fußbodenheizung:** eigene, träge Regelcharakteristik mit Vor-/Rücklauf und Durchfluss-Warnung.
- **Lernmodell 2.0:** lernt Aufheizrate, Wärmeverlust und Sonneneinfluss; stoppt früher vor dem Ziel.
- **Direkte Ventilsteuerung:** für Thermostate mit `number`-Stellglied, z. B. SONOFF TRVZB.
- **Klimaanlagen:** eintragen unter *Raum → Heizquellen → Quelle hinzufügen* (Typ „Klimaanlage“); dann kühlen und heizen mit getrennten Zielen und Takt-Schutz; günstigere Quelle nach COP/Gaspreis. Misst der Zähler Gas oder Fernwärme, unter *Energie & Tarife* den Strompreis eintragen – sonst wird nicht verglichen.
- **Wärmeanforderung:** Sensor `sensor.raumklima_allgemein_warmeanforderung` bündelt alle Räume.
- **Dynamische Tarife/PV:** Preisquelle mit Reserven, Kosten Stunde für Stunde, PV und Batterie über Hausverbrauch und Netzbezug.
- **Handverstellung:** Knopf „Zeitplan fortsetzen“ bzw. „Wunschtemperatur fortsetzen“ auf der Raumkarte.

# Häufige Fragen

<!-- include: ../docs/de/faq.md -->

# Kleines Lexikon

| Begriff | Erklärung |
|---|---|
| **Thermostat (TRV)** | Der Regler direkt am Heizkörper. |
| **Fühler** | Ein kleines Gerät, das Temperatur (und oft Luftfeuchte) im Raum misst. |
| **Abgleich** | Korrekturwert zwischen Raumfühler und Thermostat. Raumklima lernt ihn und rechnet ihn auf den Sollwert, damit im Raum wirklich die Wunschtemperatur steht. |
| **Feinstaub (PM2,5)** | Kleine Schwebeteilchen in µg/m³. Ab 35 gilt Lüften als sinnvoll. |
| **Zone** | Ein Bereich auf der Karte in Home Assistant, z. B. eure Wohnung. |
| **Absenken** | Die Temperatur etwas herunterregeln, um Energie zu sparen. |
| **Heizgrenze** | Ab dieser Außentemperatur (Tagesmittel) braucht das Haus keine Heizung. |
| **Taupunkt** | Ab dieser Temperatur wird Luftfeuchte zu Wasser – z. B. an kalten Wänden. |
| **Heizgradtage** | Ein Maß dafür, wie kalt es draußen war. |
| **Ruhezeit** | Zeit, in der Nachrichten leise ankommen. |
| **Marketplace** (früher HACS) | Der „App-Store“ für Erweiterungen in Home Assistant. |

# Hilfe bekommen

- **Ausführliche Anleitung:** github.com/Goldi5/Raumklima-2 → Dokumentation
- **Fehler melden oder Wunsch äußern:** github.com/Goldi5/Raumklima-2/issues
- **Diagnose-Datei für einen Fehlerbericht:** Menü **⋮ → Diagnose** in den Einstellungen oder
  *Einstellungen → Geräte & Dienste → Raumklima → Raum → ⋮ → Diagnose herunterladen*

## Wenn etwas nicht stimmt: Diagnose

**Diagnose** im Menü **⋮** der Einstellungen lädt eine einzelne Datei herunter, in der
alles steht, was zur Fehlersuche nötig ist: die Versionen, deine Einstellungen, die Werte jedes Raums,
die Rohdaten der beteiligten Geräte samt Attributen, die letzten Entscheidungen mit Begründung und die
letzten Log-Zeilen der Integration. Derselbe Inhalt steckt hinter *Einstellungen → Geräte → Raumklima
→ Diagnose herunterladen*. Zugangsdaten, Passwörter und Koordinaten sind unkenntlich gemacht – die
Datei kann unverändert an ein Issue angehängt werden. Sie reicht 24 Stunden zurück (Anwesenheitswechsel 72 Stunden) und enthält einen Kurzverlauf von Personen – nur „zu Hause“ oder „unterwegs“, keine Orte – und Thermostaten. Am hilfreichsten ist sie, wenn sie bald nach dem Problem heruntergeladen wird; die Log-Zeilen überstehen auch einen Neustart.
