## 2.0.6b19 – 2027-01-01

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Behoben
- **Fehlalarm „Offset wirkt nicht“ (#140):** Die Meldung kam, obwohl das Thermostat den Offset übernahm, und der Abgleich blieb danach stehen. Ging der Offset beim Aufheizen erst hoch und dann wieder runter, hoben sich die Schritte in der Rechnung auf. Jetzt zählt jeder Schritt für sich. Schritte, vor denen das Gerät einen anderen Offset gemeldet hat als zuletzt gesendet, werden nicht gewertet.

### Geändert
- **Angehaltener Abgleich prüft sich selbst:** Nach einer Stunde macht Raumklima einen Probeschritt. Kommt er in der gemeldeten Temperatur an, läuft der Abgleich weiter. Sonst nimmt Raumklima ihn zurück und wartet jedes Mal doppelt so lange, höchstens 24 Stunden.

## 2.0.6b18 – 2026-12-31

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Der Gastzugang auf einen Blick
Neu seit 2.0.5, verteilt auf die Betas der 2.0.6:
- Ein Link für Besuch, ohne Konto in Home Assistant und ohne App. Du wählst Räume, Rechte und Dauer.
- Der Gast heizt auf Zeit, meldet eine Ankunft zum Vorheizen an oder gibt nur Bescheid, dass er da ist.
- Fällt ein Gerät aus, liest er, wo es liegt und was zu tun ist, auf Wunsch mit Foto.
- Du bekommst Meldungen aufs Handy und siehst im Verlauf, wann und mit welchem Gerät die Seite geöffnet wurde.
- Dazu kommt eine Batterieliste mit Einkaufszettel für alle Wohnungen.

Alles Weitere steht im Handbuch unter „Gastzugang“.

### Geändert
- **Gerät im Verlauf:** Sind „Zugriffe festhalten“ und „Geräte festhalten“ an, steht bei jedem Eintrag, mit welchem Gerät es war, zum Beispiel „geöffnet · iPhone, Safari“. Öffnen zwei Geräte die Seite kurz nacheinander, bekommt jedes eine eigene Zeile.

### Behoben
- Bei „Geräte“ stand „noch nicht geöffnet“, obwohl der Gast die Seite schon offen hatte. Jetzt steht dort, dass die Geräteliste erst ab dem Einschalten zählt.

## 2.0.6b17 – 2026-12-31

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- **Empfänger je Gast:** Unter „An“ wählst du, wer die Meldungen zu diesem Gast bekommt. Ohne Auswahl gehen sie wie bisher an alle, die Gesundheits-Meldungen bekommen.
- **Direkt antworten:** Bittet ein Gast um Verlängerung, stehen „+ 7 Tage“, „+ 30 Tage“ und „Nein“ schon in der Handy-Meldung.

### Geändert
- **Drei Reiter beim Gast:** „Zugang“, „Meldungen“ und „Verlauf“ statt einer langen Liste. Ein Punkt am Verlauf zeigt, wenn der Gast geschrieben hat oder etwas nicht erledigen konnte.
- **Eine Nachricht statt drei:** Was innerhalb von anderthalb Minuten passiert, kommt zusammen an, zum Beispiel Seite geöffnet, neues Gerät und Heizen an. Nachrichten des Gastes kommen weiter sofort.

## 2.0.6b16 – 2026-12-31

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- **Als Gast ansehen:** Zeigt dir die Seite genau wie beim Gast. Das zählt nicht als Besuch, löst keine Nachricht aus, und die Knöpfe sind ohne Wirkung.
- **Fenster nach Besuch offen:** Unter „Meldet“ wählbar. Steht eine Stunde, nachdem der Gast gegangen ist oder das Heizen endete, noch ein Fenster offen, bekommst du eine Nachricht.
- **Fotos zu den Geräten:** Hinterlege je Raum ein Foto, zum Beispiel vom Fühler auf dem Kühlschrank. Der Gast sieht es nur, wenn dort etwas ausfällt. Raumklima verkleinert das Bild und entfernt Aufnahmeort und Kameradaten.
- **Abreise-Checkliste:** Eigene Punkte, die der Gast unter „Ich gehe jetzt“ abhakt. Du siehst beim Gast, was offen blieb.
- **Länger bitte:** In der letzten Woche kann der Gast um Verlängerung bitten. Die Anfrage kommt aufs Handy und in die Mitteilungen von Home Assistant, du antwortest mit einem Tipp.
- **Funkqualität:** Bei Geräten, die sich nicht melden oder immer wieder ausfallen, steht in der Batterieliste der Empfang, sofern das Gerät ihn meldet.

Alles ist zunächst aus oder leer, bis du es einrichtest. „Länger bitte“ sieht der Gast von selbst.

## 2.0.6b15 – 2026-12-31

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu für den Gast
- **Eigene Ansicht für Handy und PC:** Am PC stehen links die Bedienung und rechts die Räume. Auf dem Handy sind die Räume knapper, und unten gibt es eine Schnellwahl für Heizen, Räume und Nachricht.
- **Version:** Unten auf der Seite steht die installierte Version, nur für Gäste mit gültigem Link.
- **Auf den Startbildschirm:** Die Gastseite hat ein eigenes Symbol. Wie man sie aufs Handy legt, steht hinter dem Fragezeichen.
- **Warm gegen …:** Heizt ein Raum, steht dort die geschätzte Uhrzeit. Dafür muss Raumklima die Aufheizzeit des Raums schon gelernt haben.
- **2 Stunden länger:** Der Knopf erscheint in der letzten halben Stunde.
- **Bitte lüften:** Rät Raumklima in einem Raum zum Lüften, liest es auch der Gast, mit Dauer.

### Geändert
- **Ich bin da, ohne Heizen:** So heißt der Knopf „Ohne Heizen“ jetzt. Auch die Nachricht dazu sagt klarer, dass der Gast in der Wohnung ist und das selbst gemeldet hat.

### Behoben
- Die Übersicht „Wartung: Thermostate“ war in der neuen Einstellungsseite unsichtbar. Sie steht jetzt unter System & Diagnose.

### Neu in den Einstellungen
- **Antworten:** Schreibt der Gast dir, antwortest du direkt darunter. Er liest es beim nächsten Öffnen seiner Seite, und du siehst, ob er auf „Gelesen“ getippt hat.
- **Zusammenfassung:** Unter „Meldet“ wählbar. Nach dem Heizen kommt eine Nachricht mit Dauer, offenen Fenstern und dem, was der Gast erledigt hat. Sie ersetzt die Meldung „Heizen aus“.
- **Batterien:** Unter System & Diagnose stehen alle schwachen und auffälligen Geräte aus allen Wohnungen. Trägst du den Batterietyp ein, wird daraus eine Einkaufsliste.

## 2.0.6b14 – 2026-12-31

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- **Geräte, die immer wieder ausfallen:** Ist ein Raumfühler oder Fensterkontakt innerhalb von 24 Stunden dreimal weg, bekommst du eine Meldung. Bisher kam sie erst, wenn er eine Stunde am Stück fehlte. Ausfälle durch einen Neustart oder von mehreren Geräten im selben Moment zählen nicht.
- **Geht gerade nicht:** Kann ein Gast eine Störung nicht beheben, gibt er das mit einem kurzen Text weiter.
- **Wo liegen die Geräte?** Beschreibe je Raum, wo Fühler und Kontakte liegen und welche Batterie hineingehört. Der Gast liest es, wenn dort etwas ausfällt.
- **Geht wieder:** Nach „Erledigt“ zeigt die Gastseite, wenn das Gerät wieder Werte liefert.
- Eine offene Gastseite lädt sich nach einem Update selbst neu.

### Geändert
- **Stumme Geräte auf der Gastseite:** Fällt ein Fühler, Thermostat oder Fensterkontakt aus, erscheint sofort der rote Kasten mit der Bitte, nach dem Gerät zu sehen und die Batterie zu wechseln. Vorher stand dort zuerst nur ein grauer Hinweis.
- Zum Abhaken mit „Erledigt“ steht die Störung jetzt nach fünf statt nach fünfzehn Minuten da.

## 2.0.6b13 – 2026-12-31

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- **Ohne Heizen:** Auf der Gastseite kann der Gast jetzt Bescheid geben, dass er da ist, ohne zu heizen. Die Heizung bleibt, wie sie ist, und du bekommst eine Nachricht.
- **Störungen fallen auf:** Auf der Gastseite ist der Kasten mit der Bitte um Hilfe leicht rot hinterlegt, und die Kachel des betroffenen Raums ist rot umrandet.
- **Geräteliste je Gast:** Mit „Geräte festhalten“ siehst du, auf welchen Geräten ein Gast-Link geöffnet wurde, wie oft und wann zuletzt, zum Beispiel „iPhone, Safari“.
- **Nachricht bei neuem Gerät:** Unter „Meldet“ einschalten. Sie kommt, sobald ein weiteres Gerät den Link öffnet, nicht schon beim ersten.

Geräteliste und Meldung sind zunächst aus. Der Gast liest auf seiner Seite einen Hinweis, sobald die Liste eingeschaltet ist. Internet-Adresse und Ort speichert Raumklima nicht. Ein anderer Browser oder gelöschte Browserdaten zählen als neues Gerät.

## 2.0.6b12 – 2026-12-31

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu für den Gast
- **Führung:** Beim ersten Öffnen zeigt die Gastseite Schritt für Schritt, was man wo macht. Über das Fragezeichen lässt sie sich wiederholen, dort steht auch alles zum Nachlesen.
- **Vorheizen:** Wer heute oder morgen kommt, meldet Uhrzeit und Dauer an. Raumklima beginnt nach der gelernten Aufheizzeit rechtzeitig vorher.
- **Ich gehe jetzt:** Beendet das Heizen und zeigt, ob noch ein Fenster offen ist. Räume ohne Fensterkontakt nennt die Seite, damit der Gast dort selbst nachsieht.
- **Nachricht schreiben:** Ein kurzer Text an die Bewohner, höchstens fünf pro Stunde.
- **Verlauf:** Eine Kurve der letzten 24 Stunden je Raum, nur in der Stufe „alles“.

### Neu in den Einstellungen
- **Nachricht aufs Handy:** Je Gast wählbar für Heizen an, Heizen aus, Entfeuchter und Seite geöffnet. Bei bestehenden Gästen ist alles aus.
- **Hinweis für den Gast:** Ein Text, der oben auf seiner Seite steht.
- **Gültig ab und Ende verschieben:** Beides lässt sich auch später ändern, der Link bleibt gleich.
- **Führung** durch den Gastzugang, dazu eine Übersicht unter „So geht es“.

Name und Texte des Gastes stehen nicht im Protokoll und nicht in der Diagnose-Datei.

## 2.0.6b11 – 2026-12-31

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- **Räume für den Gast auswählen:** Beim Anlegen und auch später legst du fest, welche Räume der Gast sieht und stellt. Der Link bleibt dabei gleich.

### Behoben
- **Gastseite meldete „Die Technik läuft“, obwohl ein Fühler fehlte:** Ein stummer Fühler galt erst nach einer Stunde als Störung, und jeder Neustart begann die Stunde von vorn. Jetzt steht sofort im Raum, dass er sich nicht meldet, und nach 15 Minuten bittet die Seite den Gast nachzusehen. Dasselbe gilt für Thermostate und Fensterkontakte.

## 2.0.6b10 – 2026-12-31

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- **Soll auf der Gastseite:** Unter der Temperatur steht jetzt der Sollwert, mit grünem Haken, wenn sie passt (höchstens 0,5 °C darunter). Bei „mittel“ steht dort nur „Temperatur passt“, weil der Sollwert verraten würde, dass die Wohnung abgesenkt ist.

## 2.0.6b9 – 2026-12-31

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- **Entfeuchter auf der Gastseite schalten:** Wer heizen darf, schaltet auch den Entfeuchter ein und aus. Das gilt 2 Stunden, danach regelt wieder die Feuchte. Bei offenem Fenster und in den ersten 10 Minuten nach dem Ausschalten geht das Einschalten nicht.
- **Entfeuchter auf der Raumkarte:** Er steht jetzt auch dort, wenn er aus ist. Antippen schaltet ihn.

### Behoben
- **„Arbeitet gerade nicht“ stimmte nicht immer:** Ist beim Entfeuchter ein unpassender Leistungssensor gewählt, galt er als untätig. Der Sensor zählt jetzt erst, wenn er bei laufendem Gerät schon einmal Leistung gezeigt hat.
- **Laufzeit auf den Karten:** Nach einem Neustart von Home Assistant begann die Zeit beim Entfeuchter wieder bei null.

## 2.0.6b8 – 2026-12-31

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- **Gastseite:** Wer heizen darf, sieht + und − jetzt sofort in jedem Raum. Ein Tipper stellt nur diesen Raum für 2 Stunden, die anderen bleiben abgesenkt. Für die ganze Wohnung wählt der Gast wie bisher eine Dauer.
- **Menü in den Einstellungen:** Am PC und Tablet bleibt die Liste links beim Scrollen stehen.

### Behoben
- **„geändert“ neben einer Einstellung** brach um und ragte aus dem Feld heraus.
- **Arbeitsplätze:** Bei vielen Orten stand die Beschreibung Wort für Wort untereinander.

## 2.0.6b7 – 2026-12-31

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Behoben
- **Entfeuchter auf der Gastseite:** Nach einem Neustart meldet sich die Steckdose oft vor dem Leistungssensor. Das zählte als kurzer Lauf, obwohl das Gerät gar nicht arbeitete.
- Zum Entfeuchter steht jetzt nur noch eine Zeile je Raum.

## 2.0.6b6 – 2026-12-31

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- **Gast-Link noch einmal ansehen:** Beim Gast gibt es den Knopf „Link zeigen“ mit Link, QR-Code und Verschicken. Der Link liegt dafür in Home Assistant und damit auch in den Backups. Für Links aus älteren Versionen einmal „Neuer Link“ antippen.
- **Entfeuchter auf der Gastseite:** Bei „mittel“ und „alles“ steht dort, seit wann er läuft oder wann und wie lange er zuletzt lief. Mit Leistungssensor erkennt Raumklima auch, wenn er eingeschaltet ist, aber nicht arbeitet.

### Behoben
- **Raumnamen auf der Gastseite:** Lag noch ein gelöschter oder verschobener Raum im Speicher, stand der Name der Wohnung weiter vor jedem Raum. Dasselbe betraf den Bericht.

## 2.0.6b5 – 2026-12-31

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Behoben
- **Gast-Link verschicken:** Der Knopf „Teilen“ hat ohne sichere Verbindung (http) nur kopiert. Jetzt gibt es feste Knöpfe für WhatsApp, E-Mail, SMS und Kopieren, am PC und am Handy gleich. Die Nachricht ist schon fertig geschrieben.
- **Störungen zeigen:** Lag nichts an, stand auf der Gastseite gar nichts dazu. Jetzt steht dort, dass die Technik läuft.
- **Einstellungen:** Die Knöpfe waren auf allen Seiten höher als vorgesehen.

### Geändert am Gastzugang
- **Gastseite:** Jeder Raum hat eine eigene Kachel, farbig je nachdem, ob geheizt wird oder ein Fenster offen ist. Der Name der Wohnung steht nicht mehr vor jedem Raum.
- **Liste der Gäste:** Pro Gast eine Zeile, die Schalter erscheinen beim Antippen.
- **Sperren und Löschen sind getrennt:** Ein gesperrter Link lässt sich wieder freigeben und bleibt gleich. Löschen ist endgültig und braucht zwei Tipper.

## 2.0.6b4 – 2026-12-31

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu am Gastzugang
- **Anzeige in drei Stufen:** „Wenig“ zeigt Temperatur und offene Fenster, „mittel“ dazu Feuchte, Außentemperatur und ob geheizt wird, „alles“ dazu Ziel, Absenkung und die nächste Heizzeit. Voreingestellt ist „mittel“.
- **Rechte nachträglich ändern:** Modus und Anzeige lassen sich umstellen, der verschickte Link bleibt gleich.
- **Zugriffe festhalten:** Je Gast einschaltbar. Dann steht in den Einstellungen, wann er die Seite geöffnet und geheizt hat, höchstens 30 Tage zurück. Der Gast sieht einen Hinweis darauf.
- **Störungen zeigen:** Auf Wunsch sieht der Gast, wo er helfen kann, zum Beispiel bei einem stummen Fühler oder einer leeren Batterie. Tippt er auf „Erledigt“, kommt eine Nachricht. In den Einstellungen steht, ob es geholfen hat.

### Behoben
- Der Hinweis unten auf der Gastseite sprach auch dann vom Heizen, wenn der Link nur zum Ansehen war.

## 2.0.6b3 – 2026-12-31

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- **Gastzugang:** Unter Personen & Anwesenheit lässt sich ein Link für Nachbarn, Familie oder Feriengäste erzeugen, auch als QR-Code. Wer ihn öffnet, sieht nur die Räume dieser Wohnung und kann sie auf Wunsch für 2 Stunden, bis zum Abend oder bis zum nächsten Tag warm stellen. Danach gilt wieder die normale Regelung, die eigenen Wunschtemperaturen bleiben unverändert. Ein Konto oder die App braucht der Gast nicht.
- Die Überschrift der Gastseite ist je Link frei wählbar.
- Jeder Link hat ein Ende (höchstens 92 Tage), lässt sich jederzeit einzeln oder zusammen mit allen anderen sperren und auf „nur ansehen“ stellen. Vor dem Anlegen zeigt eine Warnung, worauf man Zugriff gibt. Abgelaufene Zugänge werden samt Namen gelöscht. Für unterwegs braucht Home Assistant eine sichere Adresse von außen: Nabu Casa wird erkannt, eine eigene https-Adresse lässt sich eintragen.

## 2.0.6b2 – 2026-12-31

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben. Der Anstoß kam wieder von Andreas.

### Neu
- **Darstellung** ist in den Einstellungen jetzt ein eigener Hauptpunkt. Bisher lag sie unter System & Diagnose.
- **Kacheln nebeneinander:** Für die Übersicht lassen sich 1 bis 6 Kacheln pro Reihe wählen. „Auto“ ist voreingestellt und verteilt sie wie bisher. Reicht der Platz nicht, sind es weniger. Mit `columns: 4` gilt die Zahl nur für eine einzelne Karte, zum Beispiel in einem Pop-up.
- **Kurznamen:** Für lange Raumnamen lässt sich eine Abkürzung eintragen. Sie erscheint auf den Kacheln der Übersicht nur, wenn der volle Name nicht passt. Umstellen lässt sich das auf „immer“ oder „aus“.

### Behoben
- Zeitplan und Wunsch stehen in den Kacheln genau untereinander. Bisher schob ein Trennpunkt die obere Zahl nach links.
- In selbst gebauten Dashboards kamen Änderungen an der Darstellung erst nach dem Neuladen der Seite an.

## 2.0.6b1 – 2026-12-29

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben. Die Ideen kommen von Andreas.

### Neu
- **Batterie in den Karten:** Kacheln und Raumkarten zeigen auf Wunsch immer Symbol und Prozent der schwächsten Batterie im Raum. Einschalten unter System & Diagnose → Darstellung → „Batterie in den Karten“. Ohne Umstellung erscheint sie nur, wenn sie schwach ist. Bei einer einzelnen mittleren Karte geht es auch mit `show: [battery]`.
- **Luftfeuchte** hat in den kleinen Kacheln jetzt ein Symbol.
- **Neuer Raum als Kopie:** Unter ⋮ → Raum kopieren gibt es „Neuer Raum mit diesen Einstellungen“. Der Assistent fragt nur Name, Art der Heizung, Raumtyp und Geräte ab. Alles andere übernimmt er, auch den Zeitplan.

### Behoben
- „Dunkler Look“ und „Anwesenheit aus“ ließen sich in den Einstellungen nicht speichern.

## 2.0.5 – 2026-12-29

**Stabile Version** mit drei Korrekturen. Danke an Andreas für die ausführliche Rückmeldung.

### Behoben
- **Zeitplan eines anderen Raums übernehmen:** Die Auswahl „Zeitplan von“ wurde nie gespeichert. Jetzt gilt sie, und die Zeitfenster des anderen Raums sind gleich zu sehen.
- **Hinweis in den Einstellungen:** Nach „Verstanden“ kam er wieder, wenn der Browser oder die App nichts speichern konnte. Jetzt bleibt er weg, bis die Seite neu geladen wird.
- **Batteriewechsel:** Die Prognose „Batterie bald leer“ beginnt nach einem Wechsel sofort neu. Bisher rechnete sie teils mit den Werten der alten Batterie weiter.

### Neu
- „Als eigenen Zeitplan kopieren“ übernimmt die Zeitfenster des anderen Raums einmalig. Danach lassen sie sich im Raum einzeln ändern.

## 2.0.4 – 2026-12-28

**Stabile Version.** Sie enthält alles aus den 37 Betas seit 2.0.3. Danke an alle, die getestet, Fehler gemeldet und Diagnosen geschickt haben.

### Neue Einstellungsseite
- Räume und Themen stehen jetzt in einer Liste, am PC und Tablet bleibt sie links sichtbar. Die Temperaturen eines Raums liegen auf einer gemeinsamen Skala, der Zeitplan ist eine Woche zum Antippen. Seltenere Funktionen wie Diagnose, Selbsttest und Sichern liegen im Menü ⋮ oben rechts.
- Nach dem Update gilt die neue Seite für alle. Deine Werte ändern sich dabei nicht.
- Die alte Seite bleibt erhalten: Menü ⋮ → „Bisherige Ansicht“. Umschalten können Administratoren, die Wahl gilt für die Wohnung auf allen Geräten. Wer die neue Ansicht in der Beta ausgeschaltet hatte, muss das einmal wiederholen.
- Auch auf der alten Seite stecken die vielen Knöpfe jetzt in einem Menü.
- Die Suche versteht ganze Sätze wie „Büro Temperatur ändern“ (#116). Am Handy überdecken die Knöpfe den Text nicht mehr (#115).

### Neu
- **Mehrere Temperaturfühler je Raum (#137):** Jeder Fühler lässt sich einem Thermostat zuordnen und einzeln korrigieren.
- **Zeitplan an der Raumkarte (#138):** Ein Uhr-Symbol öffnet den Zeitplan zum Ansehen und Ändern. Einschalten unter Raum → Zeitplan. Auf Wunsch dürfen das auch Benutzer ohne Administratorrechte.
- **Zeitfenster „Auch wenn niemand da ist“**, damit es beim Heimkommen warm ist.
- **Fenster-Knopf in den Karten (#133):** Fenster von Hand als offen oder zu melden, auch bei defektem Kontakt. Nach einer Stunde kommt eine Erinnerung. Fenster ohne Kontakt lassen sich per Tipp schließen (#124, #136).
- **Party-Modus (#118)** für einzelne Räume oder die ganze Wohnung.
- **Lüft-Ergebnis (#131):** Die Raumkarte zeigt, wie viel Wasser das Lüften aus der Luft geholt hat, dazu den Schnitt der letzten 30 Tage.
- **Thermostat-Übersicht** unter System & Diagnose mit Zustand und Batterie, dazu eine Meldung, wenn ein Thermostat länger als 2 Stunden offline ist.
- **Eigener Außenfeuchte-Fühler (#122)** und Korrektur auch für den Fühler im Thermostat (#135). Die Thermostat-Temperatur lässt sich in den Karten ausblenden.
- **Mittlere Raumkarte:** zusätzliche Werte wählbar (#118), Handverstellung per Tipp zurücknehmen (#119).
- „Nur geänderte“ zeigt alle Einstellungen, die vom Standard abweichen, und setzt sie einzeln zurück.

### Behoben
- **Heizkörper blieb kalt, obwohl der Raum weit unter dem Ziel lag (#139).** Eine Schutzprüfung hielt nötige Sollwerte zurück, das Thermostat blieb dann zum Beispiel auf 8 °C stehen. Der Fehler steckt auch in 2.0.3.
- **Ventilsteuerung mit zwei Thermostaten (#132):** Jetzt fahren alle Ventile des Raums, vorher nur das Haupt-Thermostat.
- **Thermostate:** Räume mit mehreren tado-Geräten stellen sich nicht mehr gegenseitig um, kurze Aussetzer werden überbrückt, IKEA-Geräte bekommen weniger Funkbefehle. Wirkt ein Offset am Gerät nicht, erkennt Raumklima das und stellt nicht weiter nach.
- **Drehen am Thermostat (#122)** hält jetzt so lange wie eine Verstellung in der Karte.
- **Anwesenheit:** Ein Homeoffice-Termin im Kalender blockiert den Urlaub nicht mehr und verfällt, wenn alle nachweislich weg sind. Nach einem Neustart wird nicht mehr kurz abgesenkt. Der Homeoffice-Schalter zeigt auch Kalendertermine (#130).
- **Boost und Anwesenheit zugleich (#134):** Es gilt die höhere der beiden Temperaturen.
- **Weniger Fehlalarme** bei „übernimmt den Sollwert nicht“ (#128), „Offset wirkt nicht“ und schwachen Batterien (#122).
- **Karten:** Sie laden schneller und bauen sich bei neuen Messwerten nicht mehr komplett neu auf. Raumfarben gelten überall (#125), Präsenzmelder werden zuverlässig gespeichert (#114).

### Geändert
- Raumklima fordert bei milder, feuchter Luft seltener zum Lüften auf. Solange der Raum noch feucht ist, darf das Fenster bis zu 30 Minuten offen bleiben.

Alle Einzelheiten stehen in den Beta-Abschnitten 2.0.4b1 bis 2.0.4b37 im CHANGELOG.

## 2.0.4b37 – 2026-12-28

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Geändert
- Die Einstellungsseite ist oben aufgeräumt. Handbuch, Einrichtungsassistent, Fehler melden, Selbsttest, Diagnose, Sichern und Wiederherstellen stehen jetzt im Menü ⋮ oben rechts. Daneben bleibt nur der Profi-Schalter. Ein Hinweis zeigt beim ersten Mal, wo die Knöpfe geblieben sind.
- Im Raum liegen Kopieren, Übernehmen, Zurücksetzen und Löschen hinter dem Knopf „Raum ⋮“. Kopieren und Löschen gehen jetzt auch, wenn im Raum alles auf Standard steht.
- Der Knopf „Neue Ansicht“ / „Klassische Ansicht“ heißt jetzt „Nach Bereichen sortieren“ / „Nach Räumen sortieren“. So verwechselt ihn niemand mehr mit „Neue Ansicht (Beta)“.

## 2.0.4b36 – 2026-12-28

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Behoben
- **Heizkörper blieb kalt, obwohl der Raum weit unter dem Ziel lag (#139).** Eine Schutzprüfung hielt Sollwerte zurück, die mehr als 2 K über dem Ziel lagen. Der Abgleich zwischen Raum- und Thermostatfühler braucht aber bis zu 4 K, und die Hysterese öffnet mit dem höchsten Sollwert des Geräts. Stand das Thermostat einmal auf 8 °C, blieb es dort. Raumklima sendet den Sollwert jetzt immer und begrenzt ihn beim Abgleich auf höchstens 4 K über dem Ziel.
- Steht das Thermostat noch auf einem viel zu niedrigen Sollwert, zeigt die Raumkarte „Thermostat steht noch auf 8 °C“. Bisher stand dort „Thermostat misst am Heizkörper schon 16,5 °C“.

## 2.0.4b35 – 2026-12-28

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- Zeitpläne direkt an der Raumkarte (#138). Ein Tipp auf das Uhr-Symbol öffnet den Zeitplan des Raums als Woche. Dort lassen sich Zeitfenster ändern, hinzufügen und löschen. Gespeichert wird erst mit „Speichern“.
- Das Symbol schaltest du je Raum ein und aus, unter Raum → Zeitplan → „Uhr-Symbol in den Karten“. Ab Werk ist es aus. Bei einer selbst angelegten kompakten Raumkarte geht es auch im Karten-Editor über „Zusätzlich anzeigen“.
- Auf Wunsch dürfen auch Benutzer ohne Administratorrechte Zeitfenster ändern: Schalter „Zeitpläne dürfen alle Benutzer ändern“ unter Wohnung, ebenfalls ab Werk aus. Alle anderen Einstellungen bleiben Administratoren vorbehalten.
- Übernimmt ein Raum den Zeitplan eines anderen Raums oder eines Zeitplan-Helfers, zeigt das Fenster, woher er kommt.

### Behoben
- In der neuen Einstellungsansicht stand beim Zeitplan „Noch kein Zeitfenster“, bis man einen Balken angetippt hatte.

## 2.0.4b34 – 2026-12-25

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- Jeder weitere Raumfühler hat jetzt eine eigene Korrektur (#137). Bisher ließ sich nur der Hauptfühler korrigieren. Der korrigierte Wert zählt beim Regeln, im Mittelwert und auf der Raumkarte.
- Unter Raum → Geräte & Sensoren stehen alle Korrekturen zusammen: einmal der Hinweis, darunter eine Zeile je Fühler, der Hauptfühler zuerst.
- Neue Zuordnungen und Korrekturen gelten sofort. Der Raum lädt dafür nicht mehr neu.

### Behoben
- „Auf Standard zurücksetzen“ hat in b33 auch die weiteren Raumfühler entfernt. Jetzt bleiben sie eingetragen.

## 2.0.4b33 – 2026-12-25

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- Ein Raum kann jetzt mehrere Temperaturfühler haben (#137). Das hilft in großen oder offen verbundenen Räumen, in denen ein Teil überhitzt, während ein anderer noch aufheizt. Einstellen lässt es sich unter Raum → Geräte & Sensoren → „Weitere Raumfühler (Beta)“.
- Ordnest du einen Fühler einem Thermostat zu, regelt es nach ihm. Die anderen Fühler zählen zu 20 % mit und verschieben den Wert um höchstens 0,5 K. Fühler ohne Zuordnung zählen nur schwach und im Mittelwert mit.
- Die Raumkarte zeigt den Mittelwert und darunter jeden Fühler einzeln.
- Fällt ein Fühler aus oder hängt er, richtet sich sein Thermostat wieder nach dem Hauptfühler. Nach 30 Minuten kommt ein Hinweis.
- Fenster-Erkennung, Aufheiz-Lernen und Schimmelschutz werten weiter nur den Hauptfühler aus. Der Frostschutz richtet sich nach der kältesten Stelle.
- Ohne weitere Fühler regelt Raumklima wie bisher.

### Behoben
- In der neuen Einstellungsseite waren lange Bereiche am PC in zwei enge Spalten gequetscht.

## 2.0.4b32 – 2026-12-22

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- Neue Einstellungsseite zum Ausprobieren. Räume und Themen stehen in einer Liste, am PC bleibt sie links stehen. Die Temperaturen eines Raums liegen auf einer gemeinsamen Skala, der Zeitplan ist eine Woche zum Antippen, und seltene Funktionen stecken im Menü oben rechts.
- Die bisherige Ansicht bleibt der Standard. Admins schalten oben in den Einstellungen mit „Neue Ansicht (Beta)“ um, oder unter Wohnungen → Wohnung → „Neue Einstellungsseite (Beta)“. Zurück geht es über das Menü oben rechts → „Bisherige Ansicht“. Der Schalter gilt für die gewählte Wohnung auf allen Geräten, deine Werte ändern sich dabei nicht.

### Behoben
- Bei mehreren Wohnungen hat die Einstellungsseite nach dem Umschalten der Wohnung die Darstellung der vorherigen behalten. Wer dann Reihenfolge, Größe oder Farbe gespeichert hat, überschrieb damit die Darstellung der anderen Wohnung.
- Drei Symbole fehlten, zum Beispiel bei „Wiederherstellen“.

## 2.0.4b31 – 2026-12-22

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Behoben
- Auch beim Umstellen baut sich die Oberfläche nicht mehr neu auf. Ein Schalter ändert nur noch diesen Schalter, „Gespeichert“ blendet sich nur ein und aus, Verlauf, Bericht und Energie tauschen nur Kurven und Zahlen. Aufgeklappte Abschnitte, Scrollstand und halb ausgefüllte Felder bleiben dabei stehen. Größere Teile wechseln nur noch, wenn du einen anderen Bereich oder Raum öffnest.
- Beim Wechsel zwischen 6 h, 24 h und 7 Tagen bleibt die alte Kurve stehen, bis die neuen Daten da sind.
- Im Einrichtungsassistenten ging eine Auswahl verloren, wenn das Suchfeld darüber keinen Treffer hatte.

## 2.0.4b30 – 2026-12-22

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Behoben
- Die Oberfläche baut sich bei neuen Messwerten nicht mehr komplett neu auf. Raumkarten, Übersicht, Verlauf, Lernen, Protokoll und Einstellungen tauschen nur noch die geänderten Werte aus. Vorher wurde bei jedem Messwert die ganze Karte ersetzt, die Einstellungsseite zusätzlich jede Minute.
- Ein vermutet offenes Fenster (Raum ohne Kontakt) lässt sich jetzt auch in der mittleren und großen Raumkarte per Tipp auf das Fenstersymbol schließen (#136). Der Fenster-Knopf muss dafür nicht eingeschaltet sein.
- Nach diesem Tipp heizt der Raum sofort weiter, und derselbe Temperatursturz meldet das Fenster nicht gleich wieder als offen (#136).

## 2.0.4b29 – 2026-12-21

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Behoben
- IKEA-Thermostate melden über Matter fast dauernd „heizt“, auch wenn der Raum längst warm ist. Der Überhitzungsschutz hat das geglaubt, den Sollwert unnötig um 1 K gesenkt und dafür Funkbefehle geschickt. Misst das Thermostat selbst mindestens 1 K mehr als seinen Sollwert, lässt Raumklima ihn jetzt stehen. Misst ein Gerät am Heizkörper zu kalt und heizt deshalb weiter (etwa tado), greift der Schutz wie bisher.

## 2.0.4b28 – 2026-12-20

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- Der Fenster-Knopf (#133) ist jetzt ein farbiger Knopf: blau getönt bei geschlossenem Fenster, voll blau bei „offen“. Man erkennt ihn in den Karten sofort als Knopf.
- Steht „Fenster offen“ von Hand seit einer Stunde, kommt eine Erinnerung an die Empfänger der Fenster-Meldungen. Nach spätestens zwei Stunden endet die Pause weiterhin von selbst.
- Neue Raumoption „Thermostat-Fühler ausblenden“ (#135, nur bei Räumen mit eigenem Raumfühler). Sie blendet die Kachel „Heizkörper“, den Abgleich und den Hinweis „Thermostat …°“ in den Karten aus. Es ändert nur die Anzeige, die Regelung bleibt wie sie war.

## 2.0.4b27 – 2026-12-20

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- **Korrektur auch für den Thermostat-Fühler (#135):** Hat ein Raum keinen eigenen Temperaturfühler, misst das
  Thermostat die Raumtemperatur. Zeigt es durch Wärmestau zu viel an, heizte der Raum zu früh nicht mehr
  oder die Anwesenheit brachte nichts. Die Einstellung „Korrektur Raumfühler“ gilt jetzt auch dann, zum
  Beispiel −2 K, und steht auch in Räumen ohne eigenen Fühler zur Verfügung. Wer den Thermostat-Fühler gar nicht
  nutzen will, trägt einen eigenen Raumfühler ein.

## 2.0.4b26 – 2026-12-20

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Behoben
- **Boost und Anwesenheit zugleich (#134):** Der Boost nahm seine Temperatur vom Start und ignorierte danach eine
  höhere Anwesenheits-Temperatur. Verlangt die Anwesenheit mehr, gilt jetzt der höhere Wert. Ein höherer Boost
  bleibt wie bisher maßgeblich.

## 2.0.4b25 – 2026-12-20

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Behoben
- **Fenster-Knopf bei offenem Kontakt (#133):** Meldete der Kontakt „offen“, passierte nach dem Tipp
  und der Rückfrage nichts, weil Raumklima das Fenster nur zusätzlich als offen meldete. Jetzt überbrückt
  der Tipp den Kontakt wirklich: Das Fenster zählt als geschlossen, die Heizung läuft weiter, bis der
  Kontakt das nächste Mal von selbst wechselt. Ein zuvor von Hand gemeldetes „offen“ endet dabei mit.

## 2.0.4b24 – 2026-12-19

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Behoben
- **Fenster-Knopf ohne Wartezeit (#133):** Ein Tipp auf den Knopf pausiert die Heizung oder setzt sie fort,
  ohne die Zeiten „Pause nach“ und „Weiter nach“ abzuwarten. Das gilt auch für „Kontakt defekt“.
- **Einstellungsseite zeichnet seltener neu:** Bisher löste jede Änderung eines Messwerts ein Neuzeichnen
  aus, und die Seite sprang beim Lesen. Temperaturen, Feuchte, Ventilstellung und ähnliche Zähler
  aktualisieren die Seite jetzt höchstens alle 5 Minuten. Änderungen an Einstellungen und Zuständen zeigt
  sie weiterhin sofort.

## 2.0.4b23 – 2026-12-19

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- **Thermostat in der großen Karte wählen:** In der ausgeklappten Liste „2 Thermostate“ lässt sich jedes
  Gerät antippen. Heizkörper-Temperatur, Soll, Ventil und Offset zeigen dann dieses Thermostat, oben
  steht „Zeigt Thermostat …“ mit einem Knopf zurück zum Raum. Regler und Raum-Sollwert bleiben für den
  ganzen Raum gleich, es ändert sich nur die Anzeige.
- **Fenster-Knopf in den Karten (#133):** Neue Raumeinstellung „Fenster-Knopf in den Karten“ unter
  *Fenster*, standardmäßig aus. Ist sie an, wird das Fenstersymbol in der kleinen, mittleren und großen
  Karte zum Knopf. Ein Tipp meldet das Fenster von Hand als offen, die Heizung pausiert. Ein zweiter Tipp
  meldet es wieder zu. Ein vergessenes „offen“ endet nach 2 Stunden von selbst.
- **Defekten Kontakt überbrücken:** Hängt ein Tür- oder Fensterkontakt auf „offen“ (Batterie leer, Sensor
  ausgefallen), meldet dieser Knopf „Kontakt defekt“. Der Raum gilt dann als geschlossen und heizt
  weiter, bis der Kontakt das nächste Mal von selbst seinen Zustand wechselt. Vorher kommt eine
  Rückfrage, damit man nicht aus Versehen darauf tippt. Im Protokoll steht, wann
  du ihn überbrückt hast und wann er wieder meldet.

### Behoben
- **Veralteter Erwartungswert nach dem Neustart (#128):** Raumklima lädt beim Start den zuletzt
  geschriebenen Sollwert. Stand das Gerät beim ersten Messwert schon auf dem Wert, den Raumklima jetzt
  selbst berechnet, blieb die Warnung „übernimmt den Sollwert nicht“ trotzdem bis zum nächsten Schreiben
  stehen. Jetzt verwirft Raumklima den alten Wert in diesem Fall sofort.

## 2.0.4b22 – 2026-12-17

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- **„Nur geänderte“ auch in den allgemeinen Einstellungen:** Oben auf der Seite zeigt der Knopf alle
  allgemeinen Einstellungen, die vom Standard abweichen, aus allen Bereichen auf einer Seite. Mit ↺
  daneben setzt du sie zurück. Der Schalter gilt für Räume und allgemeine Einstellungen zusammen.
- **Nachricht, wenn ein Thermostat länger offline ist:** Ist ein Thermostat im Raum, auch ein weiteres,
  länger als 2 Stunden nicht erreichbar, kommt eine Gesundheitsmeldung „Thermostat seit 3 h offline“ mit
  dem Gerätenamen und dem Tipp, Batterien und Funkverbindung zu prüfen. Kürzere Aussetzer bleiben still.
- **Wartung: alle Thermostate auf einen Blick:** Unter *System* listet eine neue Übersicht jedes
  Thermostat aller Räume mit Zustand (ok, wartet, reagiert nicht, offline seit …), der schwächsten
  Batterie des Raums und der geschätzten Restlaufzeit. Ein Tippen auf den Raumnamen öffnet seine
  Einstellungen.
- **Lüft-Statistik je Raum (#131):** Raumklima sammelt die Lüft-Ergebnisse. Ab drei Messungen zeigt die
  Raumkarte unter dem letzten Ergebnis den Schnitt der letzten 30 Tage, zum Beispiel „Hier im Schnitt
  1,2 g/m³ in 8 min · 5× in 30 Tagen“. Die Werte bleiben über Neustarts erhalten.

## 2.0.4b21 – 2026-12-17

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- **Lüft-Ergebnis auf der Raumkarte (#131):** Nach dem Schließen zeigt die große Raumkarte, wann gemessen
  wird. 30 Minuten später steht dort, wie viel Wasser das Lüften aus der Luft geholt hat, in g/m³ und mit
  der relativen Feuchte vorher und nachher. Die Anzeige bleibt 6 Stunden stehen.

### Behoben
- **Rechtschreibung im Wetter-Bericht (#129):** „noch kein Vormonat“ statt „noch keine Vormonat“.

## 2.0.4b20 – 2026-12-17

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- **Hat das Lüften etwas gebracht? (#131):** 30 Minuten nach dem Schließen vergleicht Raumklima, wie viel
  Wasser in der Luft ist (g/m³), mit dem Wert beim Öffnen und schreibt das Ergebnis ins Protokoll. Steigt
  die relative Feuchte trotzdem, steht dabei, warum: Der Raum ist kühler, die Luft enthält aber weniger
  Wasser. Kommt die Feuchte schnell zurück, etwa aus Wänden oder nach dem Duschen, rät der Eintrag zu
  mehrmals kurz lüften.
- **Nur geänderte Einstellungen:** Oben im Raum zeigt der Knopf „Nur geänderte“ alle Einstellungen, die vom
  Standard abweichen, auf einer Seite. Neben jeder davon steht ↺. Ein Tippen setzt den Wert auf den
  Standard zurück, der Tooltip nennt ihn.

### Geändert
- **Weniger Lüft-Aufforderungen bei milder, feuchter Luft (#131):** Gegen Feuchte rät Raumklima erst zum
  Lüften, wenn draußen mindestens 1,5 g/m³ weniger Wasser in der Luft ist, bisher 1,0 g/m³. Bei kleinerem
  Unterschied brachte das Lüften kaum etwas.
- **Karte lädt schneller:** Die Kartendatei ist kleiner und wird gepackt ausgeliefert, etwa 0,3 MB statt
  1,1 MB je Laden. Das merkt man vor allem auf dem Handy und auf Wand-Displays.

### Behoben
- **Ventilsteuerung bei zwei Thermostaten im Raum (#132):** Mit „Ventilsteuerung: Immer“ fuhr nur das
  Haupt-Thermostat seine Ventilöffnung direkt. Weitere Thermostate bekamen nur den Sollwert. Jetzt bekommt
  jedes Thermostat mit eigenem Stellglied (z. B. SONOFF TRVZB) dieselbe Öffnung. Soll der Raum nicht
  heizen, schließen alle Ventile.

## 2.0.4b19 – 2026-12-15

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Behoben
- **„Wärmepumpe lädt Warmwasser“ in der falschen Wohnung:** Die Erkennung lief über alle Sensoren der
  Home-Assistant-Instanz. Wer zwei Wohnungen in einer Instanz hat, bekam die Meldung deshalb auch dort, wo
  gar keine Wärmepumpe steht. Bei mehreren Wohnungen zählt der Wärmepumpen-Status jetzt nur noch für eine
  Wohnung, die als Energiequelle „Wärmepumpe“ eingestellt hat oder Wärmepumpen-Zähler für Heizen bzw.
  Warmwasser eingetragen hat. Bei Gas, Öl und Fernwärme kommt die Meldung nie. Mit nur einer Wohnung
  bleibt alles wie bisher.

## 2.0.4b18 – 2026-12-15

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- **Eigener Außenfeuchte-Fühler (#122):** Unter *Allgemein → Heizung* kannst du neben der Außentemperatur
  jetzt auch einen eigenen Feuchtefühler wählen, etwa eine Ecowitt-Station. Raumklima nutzt ihn für die
  Frage, ob Lüften den Raum trocknet. Fällt er aus, gilt wieder der Wetterdienst. Die eigene
  Außentemperatur gilt jetzt auch fürs Lüften, nicht nur für die Heizsaison.

### Behoben
- **Homeoffice-Schalter zeigt den Kalender (#130):** Der Schalter war nur an, wenn jemand Homeoffice von
  Hand eingeschaltet hatte. Jetzt ist er auch an, wenn ein Kalendertermin Homeoffice meldet. Schaltest du
  ihn während eines Termins aus, gilt das bis zum Ende dieses Termins.
- **„Offset wirkt nicht“ als Fehlalarm (#122):** Die Prüfung verglich den Abstand zwischen Thermostat und
  Raum über Stunden. Dabei verschiebt das Aufheizen des Heizkörpers den Abstand stärker als der Offset.
  Jetzt wird jeder Schritt einzeln gemessen, direkt vor dem Senden und beim nächsten Messwert.
- **Klarere Feuchte-Meldung:** „Draußen ist die Luft trockener“ wirkte bei 80 % Außenfeuchte falsch. Der
  Text erklärt jetzt, dass kalte Außenluft weniger Wasser enthält, auch wenn ihre relative Feuchte höher ist.

## 2.0.4b17 – 2026-12-13

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Geändert
- **Länger lüften, solange es noch feucht ist:** Bisher kam „bitte Fenster schließen“ nach der Lüftzeit für
  die Außentemperatur, bei Kälte also nach 5 bis 15 Minuten, auch wenn die Luft noch feucht war. Jetzt darf
  das Fenster bis zu 30 Minuten offen bleiben, solange der Raum feucht ist und draußen trockenere Luft wartet.
  Im Bad gilt die Luft erst unter 60 % als ausgetauscht (vorher 70 %). Der Countdown auf der Karte rechnet
  mit. Auskühlen meldet Raumklima weiter sofort.

## 2.0.4b16 – 2026-12-13

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Geändert
- **Mehrere Thermostate in der Raumkarte:** Statt aller Gerätenamen hintereinander steht dort nur noch
  „4 Thermostate“. Ein Tipp darauf klappt die Liste auf: je Thermostat eine Zeile mit Name, Sollwert,
  Ventil und ob es erreichbar ist.

## 2.0.4b15 – 2026-12-13

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Behoben
- **Kurze Aussetzer werden überbrückt:** Lokal angebundene tado-Thermostate (HomeKit) und andere Geräte
  melden sich oft für Sekunden bis wenige Minuten als „nicht verfügbar“. Bis 3 Minuten zeigen Karte,
  Status und Planung jetzt den letzten gültigen Stand, statt „Thermostat nicht erreichbar“ und leere Werte.
  Das gilt auch für Zusatz-Thermostate. Befehle gehen erst raus, wenn das Gerät wirklich wieder da ist.
- **„Übernimmt den Sollwert nicht“ mit genau 1 K Abstand (#128):** Nimmt ein Thermostat die Zurücknahme bei
  warmem Raum nicht an (Homematic mit Wandthermostat in der Gruppe, eigenes CCU-Programm), stellt Raumklima
  sie für diesen Raum 24 Stunden lang ab. Die Fehlermeldung verschwindet, im Protokoll steht der Grund.

## 2.0.4b14 – 2026-12-12

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- **Party-Modus (#118):** Im Raum unter *Zeitplan* gibt es „Bei Party mitmachen“, eine Party-Temperatur
  (wärmer oder kühler als sonst) und eine Dauer. Der neue Schalter „Party“ der Wohnung setzt alle Räume mit
  Haken für 4 Stunden auf ihre Party-Temperatur, die übrigen laufen normal weiter. Der Party-Knopf an der
  Raumkarte startet die Party nur in diesem Raum. Urlaub, offene Fenster und Frostschutz gehen vor.
- **Mittlere Karte mit `show:` (#118):** Im Karteneditor wählst du, was zusätzlich angezeigt wird:
  Luftfeuchte, Taupunkt, Ventil, Außentemperatur, Außenfeuchte und der Party-Knopf. Fehlt ein Sensor,
  bleibt die Zeile weg. Ohne Auswahl bleibt alles wie bisher.

### Behoben
- **Ein Name für „Personen & Anwesenheit“ (#127):** Optionsmenü und Dialog hießen noch „Anwesenheit &
  Absenkung“ bzw. „Anwesenheit“. Jetzt heißt der Bereich überall „Personen & Anwesenheit“
  (EN „People & presence“, FR „Personnes et présence“).
- **Fehlerbericht nennt die echten Thermostate (#126):** Statt „Raumklima Virtuelles Thermostat“ stehen
  dort Hersteller und Modell der Haupt- und Zusatz-Thermostate.

## 2.0.4b13 – 2026-12-11

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Behoben
- **Raumfarben aus „Darstellung“ wurden ignoriert (#125):** Die gewählte Farbe galt nur im Dashboard und im
  Bericht. Einstellungen, Protokoll, Verlauf und Lernen färbten die Räume weiter nach einer festen Reihenfolge.
  Jetzt gilt die gewählte Farbe überall. Räume ohne eigene Farbe haben überall dieselbe Standardfarbe wie
  im Dashboard (bisher waren dort zwei Farben vertauscht).

## 2.0.4b12 – 2026-12-11

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- **Fenster ohne Kontakt per Tipp schließen (#124):** Wurde ein Fenster nur am Temperatursturz erkannt,
  ist das Fenster-Symbol in der Übersichts-Kachel gestrichelt umrandet. Ein Tipp darauf meldet „Fenster zu“,
  die Heizung läuft sofort weiter, statt bis zu 30 min zu warten. Bei echten Fensterkontakten passiert nichts.

### Behoben
- **Am Thermostat gedreht – Zeitplan stellt sofort zurück (#122):** Der gedrehte Wert wurde zwar übernommen,
  aber die Zeitplan-Pause startete nicht. Jetzt gilt er wie eine Verstellung in der Karte für
  „Zeitplan überschreiben“ (Standard 120 min).
- **Handverstellung bei „Bei Anwesenheit“ (#122):** Ist jemand im Raum und die Anwesenheits-Temperatur aktiv,
  hat eine Handverstellung jetzt ebenfalls für diese Dauer Vorrang.
- **Batterie-Warnung mehrmals am Tag (#122):** Pendelt der Stand um 20 % oder ist der Sensor kurz weg, kam die
  Meldung immer wieder neu. Eine gemeldete Batterie gilt jetzt erst ab 25 % wieder als gut, und kurze
  Aussetzer behalten den letzten Stand.
- **Belegt-Symbol trotz Absenkung (#123):** Steuern Raum-Schalter („Gilt für Personen“) die Absenkung, folgt das
  Symbol in Kachel und Raumkarte jetzt dem Schalter – auch wenn ein Melder oder PC gerade „belegt“ meldet.

## 2.0.4b11 – 2026-12-09

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Behoben
- **Kalender-Homeoffice verfällt bei nachweislicher Abwesenheit:**
  Sind alle Bewohner nachweislich weiter weg, gilt der Kalender-Termin nach der eingestellten
  Zeit („weit weg“ und Dauer) als überholt – und die Wohnung wird dann abgesenkt. Die Prüfzeit
  wird jetzt *angehalten*, wenn eine Ortung kurz aussetzt oder jemand nur kurz „kommt näher“
  (GPS-Wackler): sie wird nicht bei jedem Takt zurückgesetzt. Zusätzlich wird die Prüfzeit
  gespeichert, sodass ein Neustart (z. B. mehrfach an einem Tag) sie nicht wieder auf null setzt.
- **Startauswertung wartet auf den ersten Kalenderabruf:** Beim Start wird die Anwesenheit
  nicht mehr für eine Sekunde mit noch fehlendem Kalendermodus berechnet.

## 2.0.4b10 – 2026-12-09

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Behoben
- **Fremdes Ventil nach dem Neustart (#121):** Meldet in der ganzen Anlage nur ein Raum seine
  Ventilstellung, bekamen bisher *alle* Räume ohne eigenen Sensor diesen Wert – nach einem
  Neustart stand dann überall das Ventil dieses einen Raums. Der letzte Suchschritt („der einzige
  passende Sensor“) überspringt jetzt Sensoren und Stellglieder, die am Thermostat eines anderen
  Raums hängen. Der eigene Raum findet seinen Sensor unverändert.

## 2.0.4b9 – 2026-12-09

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- **Medium-Karte nimmt eine Handverstellung zurück (#119):** Verstellt jemand die Temperatur von Hand
  oder läuft noch ein Zeitfenster, erscheint jetzt auch in der kompakten Raumkarte der Knopf
  „Handverstellt · zurück auf … °C“ bzw. „Zeitplan fortsetzen“. Bisher gab es den nur in der großen
  Karte – auf einem Shelly-Display war die Rückkehr zur Automatik damit nicht möglich.

### Verbessert
- **Hinweis auf der Raum-Übersicht (#120):** Ist „Bei Anwesenheit“ eingestellt, aber kein Melder
  zählt dafür (z. B. nur ein Schalter/Helfer, der standardmäßig wie ein Bewegungsmelder behandelt
  wird), steht der Grund jetzt direkt in der Übersicht – mit dem Weg zum Umstellen. Vorher war die
  Warnung nur im Präsenz-Tab zu sehen.

## 2.0.4b8 – 2026-12-09

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- **Homeoffice im Kalender, aber alle sind weg:** Steht „jemand ist zu Hause“ nur im Kalender und
  sind alle Bewohner nachweislich weiter weg, gilt der Termin nach einer einstellbaren Zeit als
  überholt – die Wohnung wird dann normal abgesenkt. Zwei neue Regler: Entfernung (Standard 1 km)
  und Dauer (Standard 90 min). Die Meldung kommt genau einmal, nicht bei jedem Takt. Wer zu Hause
  ist, dessen Handy liegt in der Regel in der Wohnung; ein unbekannter Standort lässt den Kalender
  als Rückfall stehen. Der Schalter „Gäste da“ und ein von Hand eingeschaltetes Homeoffice bleiben
  unberührt.

### Behoben
- **Homeoffice-Termin blockierte den Urlaub:** Ein Kalender-Termin „zu Hause“ verhinderte bisher
  auch bei eingeschaltetem Urlaub das Absenken. Urlaub hat jetzt Vorrang – der Schalter „Gäste da“
  weiterhin auch davor.

## 2.0.4b7 – 2026-12-09

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Behoben
- **Neustart senkte die Wohnung kurz ab, obwohl „Homeoffice“ im Kalender stand:** Nach einem Neustart
  wurde die Anwesenheit ausgewertet, bevor der Kalender gelesen war. Für rund eine Sekunde galt
  „niemand da“, alle Räume bekamen Absenk-Sollwerte, und der gleich folgende Kalenderabruf hob sie
  wieder auf. Die erste Auswertung wartet jetzt auf den Kalender; der erste Abruf wertet danach auf
  jeden Fall neu aus.
- **Falscher Grund im Protokoll:** Bei einem Homeoffice-Termin stand „Schalter ‚Gäste da‘ ist an“,
  obwohl der Schalter aus war. Der Text nennt den Schalter jetzt nur, wenn er wirklich an ist.

## 2.0.4b6 – 2026-12-08

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Neu
- **Zeitfenster „Auch wenn niemand da ist“:** Jedes Zeitfenster hat einen eigenen Schalter. Ist er an,
  gilt das Fenster auch bei Abwesenheit – „kurz weg“, „länger weg“ und Raum-Personen senken dann nicht
  ab (z. B. 19–23 Uhr 21 °C, damit es beim Heimkommen warm ist). Offenes Fenster, Frost- und
  Schimmelschutz bleiben vorrangig, und im Urlaub wird weiter abgesenkt. Standard: aus.

## 2.0.4b5 – 2026-12-08

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Verbessert
- **Suche versteht ganze Sätze (#116):** „Büro EG Temperatur ändern“ findet jetzt die passende Stelle.
  Die Suche erkennt einen Raumnamen in der Eingabe, lässt Füllwörter wie „ändern“, „wo“ oder
  „einstellen“ weg und verlangt, dass alle übrigen Wörter vorkommen. Ein paar Alltagswörter werden
  übersetzt (Nachtabsenkung → Absenkung, Heizplan → Zeitplan, Offset → Kalibrierung, Push → Meldung).
  Ist der genannte Raum nicht der geöffnete, erscheinen seine Fundstellen als Sprungknöpfe.

### Behoben
- **Handy: −/+‑Knöpfe überdeckten die Beschriftung (#115):** Auf schmalen Bildschirmen (unter etwa
  440 px) stehen die Knöpfe jetzt unter dem Text, damit Beschriftung und „Raum“/„Standard“-Hinweis
  lesbar bleiben.

## 2.0.4b4 – 2026-12-07

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben.

### Behoben
- **Absenkung griff nicht, wenn der Wunsch schon niedrig stand:** Mit eigenen Personen im Raum
  verglich die Absenkung ihren Wert mit der Wunschtemperatur statt mit dem gerade gültigen Zeitplan.
  Stand der Wunsch auf 16 °C und „kurz weg“ auf 16,5 °C, gab sie auf – und das Zeitfenster heizte
  mit 21 °C, obwohl niemand da war. Jetzt zählt im Zeitfenster der Zeitplan.
- **Offset, der am Gerät nicht ankommt (z. B. IKEA über Matter):** Manche Thermostate melden ihre
  Temperatur ohne den eingestellten Offset; der Abgleich sah nie eine Wirkung und lief bis −10 K.
  Raumklima erkennt das jetzt (Offset ≥ 3 K verstellt, gemeldete Temperatur bleibt stehen), stellt
  nicht weiter nach und zeigt die Warnung **„Offset wirkt nicht“** mit dem Tipp, auf
  „Sollwert-Ausgleich“ umzustellen. „Jetzt kalibrieren“ hebt die Sperre auf.
- **tado-Thermostate in einem Raum stellten sich gegenseitig um:** tado gleicht die Sollwerte der
  Geräte eines tado-Raums selbst an. Nahm der Überhitzungsschutz nur das Hauptgerät 1 K zurück,
  zogen die anderen nach und umgekehrt – bis Raumklima den Wert für einen Handgriff hielt und als
  neue Wunschtemperatur übernahm (Folge: am nächsten Morgen Homeoffice mit 16,5 °C).
  - Der Überhitzungsschutz gilt jetzt für alle Thermostate des Raums gleich.
  - Ein Wert, den Raumklima in den letzten 15 Minuten einem anderen Thermostat des Raums
    geschickt hat, gilt am Hauptgerät nicht mehr als „am Thermostat gedreht“.
- **Zusatz-Thermostate funken weniger:** Beim Sollwert-Ausgleich kippte nahe am Ziel schon 0,1 K
  die Rundung auf die nächste 0,5-K-Stufe – ein IKEA-Thermostat bekam so 37–44 Befehle am Tag.
  Bei gleichem Ziel bleibt eine Abweichung um eine Stufe jetzt 30 Minuten stehen; ein neues Ziel
  oder ein größerer Sprung geht sofort raus.

## 2.0.4b3 – 2026-12-06

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben. Bitte in #114 rückmelden, ob die Auswahl jetzt sichtbar bleibt.

### Behoben
- **Ausgewählter Melder war nach dem Auswählen nicht mehr sichtbar (#114):** Der FP400 wurde zwar korrekt gespeichert, im „Melder/Gerät hinzufügen“-Feld sprang die Anzeige aber beim Neuzeichnen der Karte auf die erste Option zurück.
  - Die gemerkte Auswahl wird jetzt nach jedem Neuzeichnen wieder im Feld angezeigt.

## 2.0.4b2 – 2026-12-06

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben. Bitte in #97 rückmelden, ob die Raumauswahl im Protokoll jetzt wie im Verlauf funktioniert.

### Behoben
- **Raumauswahl im Protokoll arbeitet jetzt wie im Verlauf (#97):** Bisher schaltete ein Tipp auf einen Raum-Knopf nur einen Raum dazu/weg.
  - **Tipp auf einen Raum** zeigt nur noch diesen; ein zweiter Tipp auf denselben Raum zeigt wieder alle.
  - **Lang drücken** (am PC Strg- oder Umschalt-Klick) nimmt einen Raum dazu oder weg.
  - „Alle Räume“ hebt die Auswahl wieder auf.

## 2.0.4b1 – 2026-12-06

**Beta.** Nur für alle, die in HACS „Beta-Versionen anzeigen“ aktiviert haben. Bitte in #114 rückmelden, ob der FP400 jetzt zuverlässig gespeichert wird.

### Behoben
- **Raumbezogener Präsenzmelder (FP400) wurde nicht gespeichert (#114):** In der Einstellungs-Karte sprang die „Melder/Gerät hinzufügen“-Auswahl beim Neuzeichnen auf die erste Option zurück – statt des FP400 wurde dann z. B. ein Internet-Schalter eingetragen.
  - Die Auswahl wird jetzt beim Ändern gemerkt und beim Hinzufügen verbraucht; ein Neuzeichnen (60-s-Poll, Speichern, Feld verlassen) verwirft sie nicht mehr.
  - Echte Melder (`binary_sensor`) stehen in der Liste zuerst, Schalter/Helfer zuletzt und sind klar als „Schalter als Präsenz (PIR)“ benannt.
  - Wird ein Schalter/Helfer als Präsenz gespeichert, meldet die Karte eine Warnung statt still zu speichern.

## 2.0.3 – 2026-12-03

### Behoben
- **Offset lief bis an den Anschlag, wenn das Thermostat keine Temperatur mehr meldet:**
  Der Abgleich rechnet „Rohwert = gemeldeter Wert − aktueller Offset“. Meldet das Thermostat nichts
  Neues (Funkloch, Zigbee-Router ohne Strom), enthält der gemeldete Wert den gerade gesendeten Offset
  noch nicht – jede Runde schob den Offset um denselben Fehler weiter, bis −10 / +10 K. Folge:
  Ventile zu, obwohl der Raum zu kalt war, und Hunderte Funkbefehle am Tag.
  - Nach einem Offset rechnet Raumklima erst wieder nach, wenn das Thermostat einen neuen Wert meldet.
  - Neue Gesundheitswarnung **„Thermostat meldet keine neue Temperatur“**, wenn das Gerät über
    6 Stunden denselben Wert meldet, während der Raumfühler sich um mindestens 1 K bewegt.
  - „Jetzt kalibrieren“ rechnet weiterhin sofort.

### Hinweis
- Steht ein Offset nach so einer Störung noch weit daneben (z. B. ±8 K oder mehr), einmal auf 0 setzen
  oder „Jetzt kalibrieren“ drücken, sobald das Thermostat wieder meldet.

## 2.0.2 – 2026-12-03

### Behoben
- **Fremder Ventilsensor als Ventilstellung übernommen (#28):** Meldet ein Thermostat selbst keine
  Ventilöffnung, nahm Raumklima als letzten Ausweg den einzigen passenden %-Sensor im System – auch
  eine eigene Vorlage wie „Summe Ventilöffnung“ über mehrere Heizkörper. Der Vergleich
  „gerechnet / Gerät“ und die Ventil-Spalten im Export bezogen sich dann auf die falsche Quelle.
  - Summen, Mittelwerte sowie Höchst- und Tiefstwerte (Name enthält z. B. „Summe“, „total“,
    „gesamt“, „Mittel“, „Durchschnitt“, „avg“, „max“, „min“) gelten nie als Ventilsensor.
  - Der Suchschritt „einziger Kandidat“ nimmt nur noch Sensoren, die zu einem Gerät gehören.
  - Ein Ventilsensor am Thermostat selbst, mit gleichem Namen oder im selben Bereich wird wie bisher
    gefunden.

## 2.0.1 – 2026-12-03

**Stabile Version:** bündelt die 48 Betas seit 2.0.0 – vor allem Fehlerbehebungen aus euren Issues, weniger Fehlalarme, eine Karte, die auf dem Handy funktioniert, und einige neue Einstellungen. Danke an alle, die getestet, Diagnosen geschickt und Messreihen ausgewertet haben!

### Neu
- **Mehrere Thermostate pro Raum** mit eigenem Offset je Heizkörper; Räume gelten als „heizt“, sobald einer heizt.
- **Anwesenheit:** Quelle wählbar (GPS, WLAN/Router oder beides), Lampen, Steckdosen, Helfer und Schalter als Präsenz, Homeoffice pro Raum, nicht relevante Personen ausblendbar, Anwesenheit ohne Handy-App.
- **Fremdwärme und Wärmequellen:** Kamin/Holzofen, Klimaanlage als Heizquelle, mehrere Wärmequellen mit Erfassung und Preis.
- **Lüften gewollt, solange ein Gerät läuft** (Sport, Dunstabzug): keine „Bitte schließen“-Meldungen, solange es aktiv ist.
- **Rückmeldung „Fenster wieder zu“** für alle, die unterwegs „Fenster offen, niemand da“ bekommen haben.
- **Raumfühler-Korrektur** mit Anzeige des Messwerts, „Ausschalten über festen Sollwert“ und „Betriebsart nie umschalten“ für schwierige Thermostate.
- **Übersicht nach Stockwerken**, neue mittlere Raumkarte, Verlauf eines Raums mit einem Tipp, Status „Heizt noch nicht“ mit Grund und „Gerät heizt – Raum schon warm“.
- **Diagnose und Export:** Sollwert-Verlauf, berechnete Ventilzeit aufgeteilt in Grundlast und Bedarf, Einstellungs-Check im Selbsttest, Debug-Protokoll abschaltbar.

### Zum Ausprobieren (Beta-Schalter)
- **Offset ruhig nachführen** (je Raum): weniger Offset-Schreibvorgänge bei schwankendem Fühler – im Test von 38 auf etwa 4 pro Tag.
- **Grobe Fühler berücksichtigen** (je Raum): keine Fenster-Fehlalarme bei Fühlern mit 0,5/1-K-Stufen.
- **Volle Breite** (Darstellung): Einstellungen, Bericht, Protokoll und Energie als Panel-Ansicht.

### Behoben
- **Weniger Fehlalarme:** „Thermostat übernimmt den Sollwert nicht“ (Gerätestufe, Zusatz-Thermostat, Fußbodenheizung), „Fensterkontakt meldet sehr oft“, „Fühler ausgefallen“ ohne externen Fühler, Fenster-Fehlalarme beim Anheizen.
- **Hängende Zustände:** „Fenster offen“ blieb nach Neustart hängen, Boost ließ sich nicht ausschalten, hängender Raumfühler regelte weiter, „Leer seit“ ging beim Neustart verloren.
- **Regelung:** Schimmelschutz heizt nicht mehr gegen trockene Winterluft an, Sollwert-Ausgleich schließt am Ziel, Vorheizen nach Ankunftszeit begrenzt, Viessmann/ViCare-Warmwasser bleibt an, IKEA-Matter-Status korrekt.
- **Funk:** Wachsende Pausen bei dauerhaft unerreichbarem Thermostat (z. B. Zigbee `NWK_NO_ROUTE`) statt Wiederholungen alle paar Minuten.
- **Handy und Karte:** Einstellungen, Raum-Unterseiten und Schnellzugriff auf schmalen Bildschirmen, Schnellzugriff in der klassischen Ansicht, sortierte und durchsuchbare Auswahllisten.
- **Attribut `min_temp`** kommt wieder vom Thermostat; die Lüften-Grenze heißt jetzt `airing_min_temp`.

### Hinweis
- Wer die Lüften-Grenze in eigenen Automationen über `min_temp` ausgelesen hat, muss auf **`airing_min_temp`** umstellen.
- Alle Einzelheiten stehen in den Beta-Abschnitten 2.0.1b1 bis 2.0.1b48 unten.

## 2.0.1b48 – 2026-12-03

### Behoben
- **IKEA-Matter-Thermostate melden Dauerheizen:** Neue IKEA-Thermostate per Matter melden `hvac_action=heating`, auch wenn sie im Leerlauf sind. Raumklima wertet sie jetzt als idle, sobald der Raumfühler den Sollwert erreicht hat – als Haupt- wie als Zusatzthermostat. Sonst blieb die Heizung im Status „heizt“ und löste Fehlalarme aus.
- **Vorheizen im Außendienst (#Außendienst):** Das Vorheizen nach geschätzter Ankunftszeit
  nutzte fest 150 km und ließ sich mit „Vorheizen ab“ nicht abschalten. Wer beruflich in der
  Nähe von Zuhause unterwegs war, bekam dadurch schon weit vor der Haustür „kommt nach Hause“
  und Vorheizen. Dafür gibt es jetzt die eigene, harte Grenze „Vorheizen nach Ankunftszeit bis“.

### Neu
- **Vorheizen nach Ankunftszeit bis:** Einstellbar von 0 bis 200 km (Standard 150 km).
  `0` schaltet diesen Weg komplett ab; dann zählt nur „Vorheizen ab“. Kleinere Werte begrenzen
  das frühe Vorheizen, ohne den normalen Näherungsradius zu verändern.

### Tests
- 60 km vor Zuhause: außerhalb der ETA-Grenze kein Vorheizen, innerhalb schon; `0` schaltet ab.
- IKEA-Matter: Haupt- und Zusatzthermostat werden bei Raum über Sollwert als idle gewertet.

## 2.0.1b47 – 2026-11-30

### Behoben
- **Sollwert-Fehlalarm bei springendem Zusatz-TRV (#104):** Die Mismatch-Uhr wurde nur
  zurückgesetzt, wenn Ist und Erwartet übereinstimmten. Änderte sich der geschriebene Sollwert
  pro Takt um mindestens eine Gerätestufe, lief die Uhr über mehrere Takte weiter und meldete
  nach 20 Minuten einen Fehler, obwohl das Gerät jeden Wert bestätigt hatte. Jetzt beginnt die
  Wartezeit bei jeder Sollwertänderung um mindestens eine Gerätestufe neu.

### Tests
- Regressionstest: springender Sollwert setzt die Mismatch-Uhr zurück; ein unveränderter
  Sollwert zählt weiter.

## 2.0.1b46 – 2026-11-30

### Behoben
- **Geräteauswahl im Änderungsdialog wirkte gelöscht (#109):** Nach „Weiter“ zeigte der nächste
  Schritt die eben gewählten Fühler, Fensterkontakte und Feuchtesensoren nicht mehr an. Die
  Auswahl wird jetzt über alle Schritte gehalten und in Schritt 2 als read-only Zusammenfassung
  angezeigt; die Options-Flows nennen außerdem „Schritt N von M“ und ihren Bereich.

### Neu
- **Mehrere Wärmequellen (#113):** Neben der Hauptquelle lassen sich weitere Wärmequellen
  eintragen – z. B. Holzofen, PV-Heizstäbe oder Fernwärme. Jede Quelle hat eigenen Zähler,
  Faktor, Wirkungsgrad/COP und Preis; Karte und Bericht zeigen Einsatz, Wärme, Kosten und Anteil
  getrennt. Ein Pufferspeicher kann optional als reine Anzeige hinterlegt werden; er zählt nicht
  als Quelle und wird nicht doppelt in die Wärmesumme gerechnet.

### Tests
- Options-Flow: Auswahl aus Schritt 1 bleibt nach „Weiter“ erhalten und wird zusammengefasst.
- Wärmequellen: Normalisierung, Gas/Holz/Direktwärme, Kosten und Puffer-Anzeige.

## 2.0.1b45 – 2026-11-30
## 2.0.1b45 – 2026-11-30

### Behoben
- **Zielerhöhung wurde nicht gesendet (#110, #111):** Die Sollwert-Gegenprobe verglich den neuen
  Sollwert mit dem zuletzt geschriebenen Gerätewert. Lag das neue Ziel mehr als 2 K darüber
  (z. B. 15,5 → 20,0 °C oder 19,0 → 22,0 °C), blockierte sie den Schreibbefehl und der Raum
  blieb kalt. Der Guard erlaubt jetzt das aktuelle Ziel als Referenz; Ausreißer über dem Ziel
  werden weiterhin abgefangen.
- **Einstellungen-Tab brach bei `window_closed` ab (#112):** Die neue Nachrichtenart aus b44
  fehlte in den Frontend-Labels. Dadurch scheiterte der Aufbau des Tabs mit einem
  `TypeError`; Label und Standard-Push sind ergänzt.
- **Link in „Erste Schritte“ führte zu falsch benanntem Bereich (#108):** Der Link heißt jetzt
  „Einstellungen → Personen & Anwesenheit“, passend zur Navigationsgruppe und Überschrift.

### Tests
- Regressionstest für Zielerhöhungen über dem zuletzt geschriebenen Sollwert.
- Repo-Test stellt sicher, dass jede backendseitige Meldungsart ein Frontend-Label hat.
- b44-Tests repariert, die noch den live berechneten statt des zuletzt geschriebenen
  Erwartungswerts prüften; außerdem Empfänger am Hub statt an der ConfigEntry.

## 2.0.1b44 – 2026-11-29

### Behoben
- **Fehlalarm „Thermostat übernimmt den Sollwert nicht“ blieb #104:** Die Prüfung verglich den
  Sollwert am Gerät mit dem **live neu berechneten** Erwartungswert. Der hängt an der
  Raumtemperatur und driftet mit jedem Messwert, während das Gerät nur alle 10–30 Minuten
  nachzieht. Nahe dem Ziel blendet `compensated_shift` den positiven Abgleich aus – dort verschob
  schon ein halbes Kelvin den Erwartungswert um bis zu zwei Kelvin. Die Meldung lief damit der
  eigenen Regelung hinterher: Das Gerät stand auf genau dem Wert, den Raumklima Minuten vorher
  geschrieben hatte. Maßgeblich ist jetzt der **zuletzt geschriebene** Sollwert; er übersteht
  einen Neustart. Betrifft nicht nur Zusatz-Thermostate, sondern jeden Raum, der um das Ziel
  pendelt.
- **Dauer-Fehlalarm bei Fußbodenheizung (#104):** Die Gegenprobe nahm bei `floor_mode` einen Wert
  aus `floor_setpoint(commit=False)` – also den **nächsten** Taktwert, während der Schreibpfad im
  Takt bleibt. Sobald Band oder Takt konfiguriert waren, meldete jeder Raum dauerhaft einen
  Sollwert-Fehler. Jetzt gilt der zuletzt geschriebene Wert, und die Prüfung zieht den Takt nicht
  mehr vor.

### Neu
- **Rückmeldung „Fenster wieder geschlossen“ (#107):** Wer nicht vor Ort ist, bekam bisher nur
  „Fenster offen, niemand da“ – und danach nichts mehr. Kommt das Fenster wieder zu, geht jetzt
  eine leise Push an die Empfänger der neuen Nachrichtenart **`window_closed`**. Sie ist bewusst
  nicht an „nur anwesende Empfänger“ gebunden und kommt auch bei Abwesenheit – genau dafür ist
  sie gedacht. Nachtlüften hat seine eigene Rückmeldung („Fenster zu – Nachtlüften beendet“).

### Hinweis
- Neue Nachrichtenart **`window_closed`** unter *Einstellungen → Allgemein → Wer bekommt was*.
  Standardmäßig an alle Push-Empfänger; TTS bleibt aus.

## 2.0.1b43 – 2026-11-28

### Behoben
- **Raum-Entität meldete die Lüften-Grenze als kleinste Temperatur (#28):** Die „Mindesttemperatur
  beim Lüften“ (Standard 16 °C) stand unter dem Attributnamen `min_temp` an der Raumklima-Entität und
  überschrieb damit das gleichnamige Standard-Attribut, das die kleinste einstellbare Temperatur des
  Thermostats angibt. Home Assistant zeigte dadurch 16 °C statt z. B. 4 °C als Untergrenze, und die
  Raumkarte ließ sich mit −/+ nicht darunter stellen. `min_temp` kommt jetzt wieder vom Thermostat.

### Hinweis
- Die Lüften-Grenze heißt als Attribut jetzt **`airing_min_temp`**. Wer sie in eigenen Automationen
  oder Vorlagen über `min_temp` ausgelesen hat, muss den Namen dort anpassen.

## 2.0.1b42 – 2026-11-28

### Behoben
- **Weniger Funkverkehr, wenn ein Thermostat dauerhaft nicht erreichbar ist:** Bei Zigbee meldet
  Zigbee2MQTT dann z. B. `NWK_NO_ROUTE` (kein Weg zum Gerät, etwa weil eine Router-Steckdose keinen
  Strom hat). Das Thermostat bleibt in Home Assistant „verfügbar“, Befehle kommen aber nie an. Bisher
  wiederholte Raumklima danach alle 5 Minuten, und jeder neue Sollwert oder Offset startete wieder
  die schnelle Kette mit Versuchen nach 20, 40, 60 … Sekunden.
  - Nach einem gescheiterten Befehl wachsen die Pausen jetzt: 5, 10, 20, dann alle 30 Minuten.
  - Neue Befehle gehen, solange das Gerät stumm ist, einmal sofort raus und dann im langsamen Takt –
    ohne zweite Fehlermeldung.
  - Meldet sich das Thermostat von selbst wieder (z. B. Router wieder eingesteckt), wird sofort
    nachgeschickt, höchstens einmal je 5 Minuten.
  - Sobald ein Befehl bestätigt ist, gilt wieder die normale Wiederholkette.

## 2.0.1b41 – 2026-11-28

### Behoben
- **Schnellzugriff in der klassischen Ansicht ohne Wirkung (#106):** Die Knöpfe unter *Raum →
  Übersicht → Schnellzugriff* wechselten nur die Raum-Unterseite, die es nur in der neuen Ansicht
  gibt. In der klassischen Ansicht springen sie jetzt zur Gruppe, in der die Einstellung liegt
  (z. B. „Zeitplan“ → *Heizung*), und scrollen dorthin.
- **Handy: Standort und Heizsaison (#101):** Zeilen mit mehreren Eingabefeldern (Standort der
  Wohnung, Heizsaison) quetschten die Beschriftung zu einer Ein-Wort-Spalte. Auf schmalen
  Bildschirmen stehen die Felder jetzt unter der Beschriftung.

## 2.0.1b40 – 2026-11-28

### Behoben
- **Fehlalarm „Thermostat übernimmt den Sollwert nicht“ (#104):** Die Warnschwelle lag bei genau einer
  Gerätestufe (0,5 K) – gleichzeitig der eigenen Schreib-Totzone. Eine Stufe Unterschied (Abgleich
  springt, Sollwert kommt erst im nächsten Regeltakt) löste so ein- bis zweimal am Tag eine Meldung
  samt Push aus, obwohl das Gerät den Wert übernommen hatte. Gewarnt wird jetzt erst bei mehr als
  einer Gerätestufe (`target_temp_step`); bei feinen Geräten (0,1 K) bleibt die Schwelle 0,5 K.
- **Fehlalarm „Fensterkontakt meldet sehr oft“ (#105):** Gezählt wurden alle rohen Zustandswechsel –
  auch kurzes Türöffnen unter der Öffnungs-Verzögerung, das die Heizung gar nicht pausiert. Jetzt
  zählen nur Wechsel, die die Verzögerung überdauert und die Heizung wirklich pausiert oder
  fortgesetzt haben. Der Text der Meldung sagt das jetzt auch so.

## 2.0.1b39 – 2026-11-28

### Neu
- **Lüften gewollt, solange ein Gerät läuft:** *Raum → Lüften ohne Erinnerung → „Lüften gewollt,
  solange aktiv“*. Hier lassen sich Schalter, Helfer oder Steckdosen mit Leistungsmessung eintragen
  (z. B. Crosstrainer, Ergometer, Dunstabzug). Läuft eines davon – Schalter an oder Leistung über der
  einstellbaren Grenze (Standard 5 W) –, gibt es bei offenem Fenster keine Hinweise zum Schließen, kein
  „zu kalt“ und kein „Fenster bleibt offen“; danach gilt noch ein Nachlauf (Standard 15 min). Die
  Heizung bleibt bei offenem Fenster trotzdem pausiert, und im Kälte-Notfall (unter der Grenze für
  Nachtlüften) wird weiterhin gewarnt. Die Karte zeigt „Lüften gewollt – Gerät läuft“, das Protokoll
  vermerkt, welches Gerät es war.

## 2.0.1b38 – 2026-11-28

### Neu (Beta, je Raum zum Einschalten)
- **Offset ruhig nachführen (#28):** *Raum → Regelung → „Offset ruhig nachführen (Beta)“* (nur bei
  Kalibrierart „Offset am Thermostat“). Der Fühler im Thermostat misst vor allem den Heizkörper und
  schwankt mit jedem Heizzyklus um gut 1 K. Bisher hat Raumklima den Offset jedem Ausschlag sofort
  angepasst – in einer Diagnose 38-mal am Tag, und meist genau in dem Moment, in dem das Thermostat
  zu heizen begann, sodass es nach wenigen Minuten wieder aufhörte. Mit der Option wird der Offset
  erst nachgeführt, wenn das Thermostat 30 min gleichmäßig heizt oder ruht, und zwar aus dem
  Mittelwert der letzten 45 min.
- **Grobe Fühler bei der Fenster-Erkennung (#102):** *Raum → Fenster & Lüften → „Grobe Fühler
  berücksichtigen (Beta)“*. Meldet der Fühler nur in 0,5- oder 1-K-Schritten (z. B. der im
  Thermostat), löst ein einzelner Rundungssprung kein „Fenster vermutlich offen“ mehr aus – der Abfall
  muss über mindestens zwei Messungen gehen und eine Stufe größer sein als sonst. Feine Raumfühler
  (0,1 K) sind nicht betroffen.

## 2.0.1b37 – 2026-11-28

### Neu
- **Export: berechnete Ventilzeit aufgeteilt (#28):** Neben `ventil_berechnet_h` stehen jetzt
  `ventil_grundlast_h` (was der Raum am Ziel zum Halten braucht) und `ventil_bedarf_h` (Öffnung
  darüber, also Aufheizen und Nachregeln). Hintergrund: Das Modell rechnet wie ein stufenlos
  öffnendes Ventil und bleibt am Ziel auf der Grundlast stehen; ein taktendes Thermostat meldet in
  dieser Zeit „Leerlauf“. `ventil_bedarf_h` ist daher der Wert, der sich mit `heizt_h` vergleichen
  lässt. Erfasst ab dieser Version – ältere Tage zählen komplett als Bedarf.

## 2.0.1b36 – 2026-11-28

### Verbessert
- **Heizquellen: Einschalter beschriftet (#67):** Das zweite Auswahlfeld bei jeder weiteren Heizquelle
  hatte keine Beschriftung und wirkte wie ein Fühler-Feld. Es heißt jetzt „läuft zusätzlich, wenn an:“
  (Standard „– kein Einschalter –“), und die Zeile erklärt, was Einschalter und „unangetastet“ bewirken.

## 2.0.1b35 – 2026-11-28

### Verbessert
- **Nicht relevante Benutzer ausblenden (#103):** Sind unter *Personen & Anwesenheit → „Wer wohnt
  hier?“* Bewohner gewählt, werden alle anderen Personen aus Home Assistant (z. B. „admin“ oder
  technische Benutzer für Integrationen) dort eingeklappt – „+ weitere Personen“ zeigt sie bei Bedarf
  wieder – und auch bei *„Gilt für Personen“* im Raum nicht mehr angeboten. Bereits gewählte Einträge
  bleiben sichtbar. Ist noch niemand gewählt, bleibt alles wie bisher.

## 2.0.1b34 – 2026-11-28

### Neu (Beta, zum Einschalten)
- **Volle Breite testen (#101):** Unter *Einstellungen → Darstellung → „Volle Breite testen (Beta)“*
  lassen sich Einstellungen, Bericht, Protokoll und Energie im generierten Dashboard als Panel-Ansicht
  anzeigen. Das hilft auf Klapp-Handys (z. B. Galaxy Z Fold aufgeklappt) und Tablets im Hochformat:
  Dort zeigt die Abschnitts-Ansicht von Home Assistant unter etwa 700 px Breite nur eine Spalte von
  höchstens rund 500 px. Standardmäßig aus – wer nichts einschaltet, sieht alles wie bisher. Wirkt
  nach dem Neuladen der Seite.

## 2.0.1b33 – 2026-11-28

### Behoben
- **„Fenster offen“ blieb dauerhaft hängen (#102):** In einem Raum ohne Fensterkontakt konnte ein
  geschätztes Fenster (Temperatursturz) nach einem Neuladen oder Neustart nicht mehr enden: Der
  gespeicherte Öffnungszeitpunkt wurde wie ein echtes offenes Fenster wiederhergestellt, die
  30-Minuten-Grenze war aber verloren. Jetzt wird ein geschätztes Fenster nie aus dem Speicher
  wiederhergestellt, und ein hängender Zustand ohne Kontakt löst sich beim nächsten Messwert von selbst.
- **„Raum zurücksetzen“ verstellte Raumtyp und Kalibrierung (#102):** Der Reset setzte den Raumtyp auf
  „Wohnraum“ und die Kalibrierart auf „Offset“. Beide bleiben jetzt stehen; Komfort- und
  Absenktemperaturen bekommen die Standardwerte des Raumtyps (ein Bad also wieder seine eigenen).

## 2.0.1b32 – 2026-11-27

### Verbessert
- **Einstellungen auf dem Handy (#101):** Breite Bedienelemente – Auswahlknöpfe wie bei „Kalibrierung“,
  Chips wie bei „Schnell-Override“ und „Weitere Thermostate“, der Schnellzugriff – stehen auf schmalen
  Bildschirmen jetzt unter der Beschriftung statt daneben. Vorher wurde der Erklärtext zu einer Spalte
  mit einem Wort pro Zeile. Zahlenfelder, Schalter und kurze Werte bleiben rechts daneben.
- **Raum-Unterseiten auf dem Handy (#101):** Die Reiter eines Raums (Übersicht, Regelung, Zeitplan …)
  brechen auf schmalen Bildschirmen in mehrere Zeilen um, statt seitlich zu scrollen.
- **Schnellzugriff (#101):** In der Raum-Übersicht führt der Schnellzugriff jetzt zu allen Unterseiten
  des Raums, nicht nur zu vier.

## 2.0.1b31 – 2026-11-27

### Verbessert
- **„Heizt noch nicht“ statt „Wartet auf Wärme“ (#100):** Ist der Raum mindestens 0,5 K zu kalt, das
  Thermostat heizt aber (noch) nicht, heißt der Status jetzt verständlicher „Heizt noch nicht“ – mit
  Grund dahinter, wenn Raumklima ihn kennt (z. B. „Thermostat misst am Heizkörper schon 21 °C“ oder
  „Wärmepumpe lädt Warmwasser“).

### Neu
- **Gerät heizt, obwohl der Raum schon warm ist:** tado und ähnliche Geräte regeln nach ihrem eigenen
  Fühler am Heizkörper. Misst der kälter als der Raumfühler, heizen sie weiter, obwohl der Raum schon
  über dem Ziel liegt. Liegt der Raum mindestens 0,5 K über dem Ziel und das Gerät heizt noch, nimmt
  Raumklima den Sollwert am Thermostat um 1 K zurück, bis der Raum wieder am Ziel ist (mit Hysterese,
  im Protokoll vermerkt). Die Karte zeigt dann „Gerät heizt – Raum schon warm“ in Warnfarbe statt des
  normalen „Heizt“.

## 2.0.1b30 – 2026-11-27

### Verbessert
- **Korrektur Raumfühler zeigt den Messwert (#98):** Unter der Einstellung steht jetzt, was der Fühler
  gerade misst und was Raumklima mit der Korrektur daraus macht, z. B. „misst gerade 21,5 °C → mit
  Korrektur 22,2 °C“. So lässt sich der Wert direkt mit einem Vergleichsthermometer abgleichen.

## 2.0.1b29 – 2026-11-27

### Neu
- **Korrektur Raumfühler (#98):** Je Raum unter *Thermostat & Fühler*: misst der Fühler dauerhaft zu
  wenig oder zu viel (zeigt 21,5 °C, real 22,2 °C → +0,7 K), rechnet Raumklima überall mit dem
  korrigierten Wert – Regelung, Abgleich, Schimmelschutz, Anzeige.
- **Ausschalten über „Fester Sollwert“ (#99):** Statt der Gerätegrenze (bei ViCare 3 °C) stellt
  Raumklima das Gerät im Aus-Zustand auf einen eigenen Wert, z. B. 16 °C. „Ausschalten über“ lässt sich
  jetzt direkt in der Einstellungskarte ändern.
- **„Betriebsart nie umschalten“ (#99):** Raumklima schreibt nur noch Sollwerte und stellt nie Modus
  oder Preset um – für eine Anlage, die das ganze Haus heizt (ViCare: „Heizen“ = Dauerbetrieb, „Aus“ =
  auch kein Warmwasser). Ausschalten dann über Minimaltemperatur oder festen Sollwert.
- **Ventil ≈ geschätzt (#83):** Meldet ein Thermostat keine Ventilstellung (z. B. Sonoff TRVZB), zeigt
  die Raumkarte die von Raumklima geschätzte Öffnung, klar als „geschätzt“ markiert. Ein Richtwert –
  wie weit das Gerät wirklich öffnet, entscheidet es selbst.

## 2.0.1b28 – 2026-11-26

### Verbessert
- **Verlauf: einen Raum mit einem Tipp zeigen (#97):** Ein Tipp auf einen Raum in der Legende zeigt nur
  noch diesen Raum, ein zweiter Tipp wieder alle – wie bei den Tagen im Zeitplan. Lang drücken (am PC
  Strg-/Umschalt-Klick) nimmt einen Raum dazu oder weg. Ist nur ein Teil sichtbar, erscheint „Alle“.
- **„Handverstellt“ auf der Raumkarte (#91):** Weicht der Wunsch ohne Ablaufzeit vom Grundwert aus den
  Einstellungen ab – typisch nach einem Dreh am Thermostat –, zeigt die Karte „Handverstellt · zurück
  auf 22,5 °C“. Ein Tipp stellt den Grundwert wieder her. Bisher sah man dann nur ein niedrigeres Ziel,
  ohne Hinweis warum.

## 2.0.1b27 – 2026-11-26

### Behoben
- **Abgleich im Notbetrieb:** Fällt der Raumfühler aus (oder hängt er), regelt Raumklima auf den
  Thermostatfühler – rechnete aber weiter den gelernten Abgleich auf den Sollwert. Im gemeldeten Fall
  standen bei 18 °C Ziel 19,5 °C am Bad-Thermostat, obwohl es selbst schon 18,6 °C maß. Zusätzlich
  wurde der Abgleich gegen den alten, gemerkten Raumwert weiter nachgeführt und stieg von 1,3 auf
  3,3 K. Im Notbetrieb gilt jetzt: kein Abgleich auf den Sollwert, und der gelernte Wert bleibt
  eingefroren, bis der Fühler wieder meldet.
- **Endlos derselbe Sollwert:** Übernahm ein Thermostat einen Sollwert nicht, forderte der Regeltakt
  ihn alle paar Minuten neu an – jedes Mal wieder als „Versuch 1“. Der Auftrag galt dadurch nie als
  gescheitert, der Status blieb „pending“, und das Gerät bekam denselben Befehl immer wieder (Livisi im
  Flur: 95 Sendungen in zwei Tagen, ohne Meldung). Derselbe Sollwert setzt die laufende Wiederholung
  jetzt nicht mehr zurück: nach den eingestellten Versuchen gilt er als nicht bestätigt (Problem-Sensor,
  Reparaturmeldung) und wird nur noch im langsamen Takt nachgefragt. Ein neuer Wert ersetzt den alten
  wie bisher.
- **Ventilstellung eines stummen Geräts:** Meldete sich ein Thermostat oder Stellantrieb nicht mehr
  (Batterie, Funk), blieb seine letzte Öffnung stehen – der Raum zeigte tagelang „heizt mit 25 %“.
  Hat der Ventilsensor seit 3 h nichts gemeldet, zählt sein Wert jetzt nicht mehr als Öffnung.

### Geändert
- **Raum hinzufügen nur noch über den Assistenten (#92):** Die Eingabefelder für einen neuen Raum in
  der Räume-Liste sind weg. „Raum hinzufügen“ startet den Assistenten im Raum-Modus – ein eigener
  Dialog, den das Neuzeichnen der Karte nicht leert. Ein Fehltipp löscht dort keine Eingaben mehr.

## 2.0.1b26 – 2026-11-26

### Behoben
- **Schimmelschutz heizt nicht mehr gegen trockene Winterluft an (#89):** Bei −4 °C draußen und
  56 % Feuchte verlangte die DIN-Rechnung für eine sanierte Außenwand rund 24 °C – Raumklima hob
  das Wohnzimmer nachts auf 23,5 °C, obwohl die Lüftungslogik gleichzeitig „kein Schimmelrisiko,
  Lüften trocknet sehr gut“ meldete. Jetzt gilt: Ist die Außenluft deutlich trockener (≥ 2 g/m³)
  und liegt die Feuchte unter 65 % ohne Schimmelwarnung, wird **nicht angeheizt** – Lüften wirkt in
  Minuten. Ohne Außenwerte bleibt der Schutz wie bisher.
- **Schimmelschutz-Deckel kleiner:** höchstens Wunsch **+1,5 K** (bisher 2,5 K), nachts **+0,5 K**
  (bisher 1,5 K). Wer einen eigenen Wert eingestellt hat, behält ihn.
- **Hängender Raumfühler (#94):** `sensor_stale_minutes` hatte keine Wirkung. Sendet der Fühler so
  lange (mindestens 2 h) gar nichts, bleibt sein Wert stehen und bewegt sich das Thermostat dabei um
  2,5 K oder mehr, regelt Raumklima mit dem Thermostatfühler (Notbetrieb, im Protokoll vermerkt).
  Ein ruhiger, gültiger Wert eines Fühlers, der nur bei Änderung sendet, bleibt gültig (#14).
- **Raum hinzufügen / Einrichtungsassistent (#92):** Halb ausgefüllte Felder wurden beim Neuzeichnen
  der Karte geleert, und ein Klick auf „Weiter“ oder „Raum hinzufügen“ ging verloren, wenn genau in
  dem Moment neu gezeichnet wurde. Solange eine Taste oder ein Finger gedrückt ist, zeichnet die Karte
  jetzt nicht neu; Eingaben im Feld „neuer Raum“ und im Assistenten bleiben erhalten.
- **Verlauf-Karte (#93):** Merkte sich die Räume nur beim ersten Laden – kam sie nach einem Neustart
  zu früh, blieb sie leer, ein neuer Raum fehlte bis zum Neuladen der Seite, und die Werte in der
  Legende blieben stehen. Die Raumliste wird jetzt laufend übernommen.
- **Klimaanlage als Heizquelle (#95):** Der Sollwert wird nur noch geschrieben, wenn er sich ändert
  (bisher in jedem Regelzyklus – mit Bestätigungston hörbar). Der Takt-Schutz (Mindestlaufzeit/
  -pause) übersteht einen Neustart.

## 2.0.1b25 – 2026-11-25

### Behoben
- **Einstellungen „verschwunden“ (#90):** War der Einrichtungsassistent offen, ersetzte er den ganzen
  Inhalt der Einstellungskarte – die Reiter oben (Allgemein, Räume, Bereiche) ließen sich antippen,
  änderten aber nichts, und „Abbrechen“ stand weit unten rechts. Jetzt schließt ein Tipp auf einen
  Reiter, Bereich oder die Ansicht den Assistenten und öffnet das Gewünschte. Zusätzlich hat der
  Assistent oben ein **×** zum Schließen.

## 2.0.1b24 – 2026-11-25

### Verbessert
- **Boost-Menü der großen Raumkarte (#88):** Öffnet jetzt direkt unter dem Boost-Knopf statt am
  Kartenende und scrollt sich bei Bedarf ins Bild – bei hohen Karten oder großen Dashboards musste
  man vorher suchen. Die Ansage ist eindeutig: „Noch nicht gestartet – Dauer wählen“ bzw. „Boost
  läuft noch 25 min“. Die Standarddauer ist als „(Standard)“ markiert und erscheint nicht mehr
  doppelt; der frühere Knopf „Dauer des Boosts: 30 min“ sah aus wie eine Statusanzeige.

## 2.0.1b23 – 2026-11-25

### Behoben
- **Thermostat schließt am Ziel nicht (Sollwert-Ausgleich, #89):** Misst das Thermostat am heißen
  Heizkörper deutlich mehr als der Raumfühler (z. B. +3 K, verstärkt durch Heizkörper-Lüfter),
  schrieb Raumklima auch am Ziel noch „Ziel + Abgleich“ ans Gerät. Das Gerät stand damit genau auf
  seinem eigenen Sollwert, schloss nicht und der Raum heizte über. Der Aufschlag wird jetzt auf den
  letzten 0,3 K vor dem Ziel gleitend ausgeblendet und ist am Ziel null – das Thermostat schließt,
  fällt der Raum wieder, kommt der Abgleich zurück. Gilt für Haupt- und Zusatz-Thermostate.
- **Am Thermostat gedreht (Sollwert-Ausgleich):** Die Rückrechnung auf den Raumwunsch nutzt den
  Abgleich, der wirklich am Gerät stand. Das Protokoll zeigt die Umrechnung
  („wird neue Wunschtemperatur 19,5 °C (am Gerät steht Wunsch + Abgleich +3 K)“).
- **Viessmann/ViCare: Warmwasser bleibt an (#58):** „Aus“ heißt bei ViCare Standby – damit war auch
  das Warmwasser aus, z. B. in der Heizpause. „Ausschalten über: Automatisch“ nimmt bei ViCare jetzt
  die Minimaltemperatur; der Kessel bleibt im Heizbetrieb und das Warmwasser läuft nach seinem
  eigenen Zeitprogramm. Steht der Kessel noch im Standby, holt Raumklima ihn zuerst heraus.

## 2.0.1b22 – 2026-11-25

### Intern
- **`config_flow.py` aufgeteilt:** Formulare, Vorschläge und Prüfungen der Einrichtung liegen in
  `config_schemas.py`, der Ablauf bleibt in `config_flow.py` – Definitionen unverändert.
- **Mehr Tests:** WebSocket-Befehle des Raums (Boost in allen Arten, Ändern mit Prüfung,
  Raumtyp-Wechsel, Darstellung speichern/lesen, Fortsetzen, „Warum“, Zurücksetzen, Löschen,
  unbekannte Räume) und für Protokoll-Abo, Spur und Diagnose. Abdeckung `ws_room` 62 → 91 %,
  `ws_report` 54 → 67 %; 776 Tests.
- Für Nutzer ändert sich nichts.

## 2.0.1b21 – 2026-11-25

### Intern
- **Weitere große Dateien aufgeteilt, ohne Verhaltensänderung:** `planning.py` nach Themen
  (`plan_const`, `plan_mold`, `plan_presence`, `plan_season`, `plan_schedule`, `plan_detect`,
  `plan_weather`), `report_pdf.py` (Texte, Bausteine, Seiten, Zusammensetzen) – beide bleiben als
  Fassade importierbar; Definitionen per Syntaxbaum-Vergleich unverändert.
- **Karte:** Die Ereignis-Verdrahtung der Einstellungen (`bind.js`, 850 Zeilen) in vier Bereiche
  geteilt – dieselben 124 Handler in derselben Reihenfolge. `shared.js` in `rooms.js`
  (Räume, Stockwerke, Layout), `labels.js` (Auswahltabellen) und `util.js` geteilt; alle 91
  Exporte bleiben gleich.
- Für Nutzer ändert sich nichts.

## 2.0.1b20 – 2026-11-25

### Intern
- **Große Dateien aufgeteilt, ohne Verhaltensänderung:** `controller.py` (1.505 → 880 Zeilen:
  Bedienung, Status, Zeitpläne und Messwerte als eigene Module), `insights.py` (Energieteil nach
  `insights_energy.py`), `hub_presence.py` (Kalender nach `hub_calendar.py`), `vent_manager.py`
  (Benachrichtigungen nach `vent_notify.py`, Konstanten nach `vent_const.py`). Die verschobenen
  Methoden sind unverändert (per Syntaxbaum geprüft).
- **Auswahllisten der Karte** (`ws_common._choices`, 197 Zeilen) über kleine Filter-Helfer
  zusammengefasst – gleiche Ausgabe, mit Zufallsdaten gegen die alte Fassung verglichen.
- Wer nur Nutzer ist: Für dich ändert sich nichts. Fällt dir nach dem Update etwas auf, bitte melden.

## 2.0.1b19 – 2026-11-25

### Behoben
- **Kamin/Holzofen: kein Nachlauf nach Neustart (#83):** War der Ofen-Sensor beim Start von Home
  Assistant kurz „unbekannt“ und dann „aus“, zählte das als „Ofen gerade ausgegangen“ – die
  Thermostate blieben eine halbe Stunde grundlos zu. Der Nachlauf startet jetzt nur nach einem
  echten Wechsel von „an“ auf „aus“. Ist der Nachlauf vorbei, regelt Raumklima sofort wieder
  (nicht erst beim nächsten 10-Minuten-Abgleich).
- **Kein Fehlalarm, wenn Raumklima selbst ausschaltet (#83):** Während der Kamin heizt (oder in der
  Sommerpause) meldete die Prüfung „Thermostat steht auf Dauerbetrieb“ und „übernimmt den Sollwert
  nicht“. Hat Raumklima den Raum bewusst ausgeschaltet, schweigen diese beiden Hinweise jetzt;
  schaltet sich ein Thermostat von selbst ab, wird es weiter gemeldet.
- **Kamin/Holzofen bei Funkaussetzer:** „an → nicht verfügbar → aus“ zählt als Ausgehen des
  Ofens, der Nachlauf gilt. Eine reine Attribut-Änderung des Sensors beendet ihn nicht mehr.
- **Raumnamen mit Sonderzeichen:** In Übersicht, Einstellungen und Verlauf wurden Raum- und
  Schalternamen nicht maskiert – ein Name mit „<“ oder „&“ konnte die Karte verschieben.

## 2.0.1b18 – 2026-11-24

### Neu
- **Fremdwärme: Kamin/Holzofen (#83, #77):** Unter *Raum → Heizquellen* lässt sich ein Schalter,
  Helfer oder Binärsensor als „Kamin/Holzofen heizt“ hinterlegen. Ist er an, bleiben die
  Thermostate des Raums zu (Status „Kamin/Holzofen heizt“), damit sie nicht gegen den Ofen
  arbeiten. Nach dem Ausschalten wartet Raumklima einen einstellbaren Nachlauf (Standard 30 min)
  ab, weil der Ofen nachglüht. Frostschutz und Fenster-Logik bleiben unberührt.

### Behoben
- **Helfer und Schalter als Präsenzmelder (#70):** Ein `input_boolean` oder `switch` ließ sich
  zwar auswählen, wurde beim Speichern aber verworfen. Jetzt werden sie wie Melder gespeichert.
- **Boost-Knopf auf der mittleren Karte (#88):** Der Knopf war immer rot hinterlegt und blieb auf
  iPhone/iPad nach dem Antippen „gedrückt“ aussehen. Jetzt grau, rot nur während der Boost läuft;
  dann beendet ein Tipp den Boost.

## 2.0.1b17 – 2026-11-23

### Behoben
- **„Leer seit“ übersteht einen Neustart (#87):** Nach einem Neustart melden viele Melder ihren
  Zustand mit neuer Uhrzeit – „Raum leer seit 27 s“, und die Wartezeit fürs Absenken begann neu
  (der Raum galt sogar für die Nachlaufzeit als belegt). Raumklima merkt sich „leer seit“ jetzt
  und übernimmt den Wert, solange seitdem kein Melder angeschlagen hat.
- **Flamme am Boost-Knopf (#86):** Der Knopf nutzte ein Symbol, das es in Home Assistant nicht
  gibt – auf schmalen Karten blieb ein leerer grauer Kasten. Jetzt mit Flamme.

### Verbessert
- **Belegt-Symbol auch bei Schaltern (#85):** Die Person auf Kachel und Raumkarte erscheint jetzt
  auch, wenn ein Schalter unter „Gilt für Personen“ an ist; ist er aus, zeigt sie die
  durchgestrichene Person (Raum wird abgesenkt), mit dem Grund im Tooltip. Räume mit Meldern
  sehen aus wie bisher.
- **Alle Auswahllisten sortiert und durchsuchbar (#84):** Listen aus mehreren Quellen (Lampen +
  Steckdosen, Melder + Geräte, Personen + Schalter …) sind jetzt insgesamt alphabetisch sortiert,
  und jede Auswahl mit mehr als 8 Einträgen hat ein Suchfeld.

## 2.0.1b16 – 2026-11-23

### Behoben
- **Schimmelschutz schaukelt sich nicht mehr hoch (#85):** Zieht der Feuchtefühler beim
  Aufheizen nicht nach (träge oder ungünstig platziert), stieg der berechnete Wasserdampf mit
  der Raumtemperatur – und damit die Mindesttemperatur, die weiter heizte (beobachtet: in
  0,5er-Schritten von 19 auf 21 °C bei konstant 57 % Feuchte). Solange der Schutz selbst heizt,
  bleibt der Dampfdruck jetzt auf dem Wert beim Einsetzen; kältere Außenluft darf den Boden
  weiter anheben. Nach 12 h wird neu bewertet.
- **Feuchte 0 % ist ein Fühlerfehler (#85):** Werte ≤ 0 % oder > 100 % werden verworfen statt
  als Messwert genutzt (dann zählt die Feuchte des Thermostats, falls vorhanden).
- **Präsenzstatus zeigt die Schalter aus „Gilt für Personen“ (#85):** z. B. „nicht belegt –
  ‚Gast 2 belegt‘ ist aus, Raum wird abgesenkt“. Ganz ohne Melder und Schalter steht
  „keine Melder eingetragen“ statt „unbekannt“.
- **Raumnamen auf schmalen Karten lesbar (#86):** Bei vielen Karten nebeneinander zeigt der
  Boost-Knopf nur das Symbol, und der Name rutscht notfalls in eine eigene Zeile.

## 2.0.1b15 – 2026-11-23

### Behoben
- **„SMTP-Bericht“ zeigt die SMTP-Integration (#82):** Die Auswahl unter *Benachrichtigungen*
  klappte auf, zeigte aber nur leere Zeilen, und beim Auswählen wurde nichts Brauchbares
  gespeichert. Jetzt stehen die notify-Entitäten der (per Oberfläche eingerichteten)
  SMTP-Integration mit Namen darin; gibt es keine, alle notify-Entitäten. Ein früher
  gespeichertes „undefined“ wird ignoriert.
- **Beschriftung Homeoffice-Schalter (#84):** heißt jetzt „Eigener Homeoffice-Schalter“; der
  Hilfetext erklärt in eigenen Sätzen, dass der Raum dann nicht mehr dem allgemeinen
  Homeoffice folgt, und verweist für „Raum belegt“ auf die Melder.

### Neu
- **Protokoll: mehrere Räume zugleich (#81):** Raum-Filter lassen sich jetzt kombinieren –
  antippen schaltet einen Raum dazu oder weg, „Alle Räume“ hebt die Auswahl auf.

## 2.0.1b14 – 2026-11-23

### Behoben
- **„Hysterese“ auch beim Einrichten wählbar (#59):** Im HA-Dialog (*Gerät hinzufügen /
  konfigurieren → Erweitert (Technik) → Kalibrierart*) fehlte „Hysterese“; sie war nur in der
  Raumklima-Karte einstellbar. Die Auswahl heißt jetzt wie in der Karte (Sollwert-Ausgleich,
  Offset am Thermostat, Hysterese, Ohne Abgleich), und der Hilfetext erklärt, wann man welchen
  Modus nimmt. Das alte „Offset (empfohlen)“ ist weg – empfohlen ist der Sollwert-Ausgleich.

## 2.0.1b13 – 2026-11-23

### Neu (Beta-Schalter)
- **Übersicht nach Stockwerken (#80) – zum Ausprobieren:** *Einstellungen → Darstellung →
  „Neue Übersicht testen (Beta)“*. Eingeschaltet liest Raumklima Bereich und Stockwerk der Räume
  aus Home Assistant und gruppiert die Übersicht und die Raumkarten im generierten Dashboard je
  Stockwerk mit einer Überschrift (Ebene aufsteigend, Räume ohne Stockwerk unter „Weitere
  Räume“). Gleich benannte Räume brauchen so kein „EG/OG“ mehr im Namen. **Standard ist aus** –
  wer nichts einschaltet, sieht alles wie bisher. Nach dem Umschalten das Dashboard einmal neu
  laden.

### Behoben
- **Protokoll: Filter-Knöpfe springen nicht mehr (#81):** Der Hinweis „+n neue Einträge sind
  durch die Filter ausgeblendet“ stand über den Filtern und verschwand erst nach dem Laden –
  die Knöpfe rutschten weg, der nächste Klick traf den falschen. Er steht jetzt unter dem
  Suchfeld in einer festen Zeile.

## 2.0.1b12 – 2026-11-22

### Neu
- **Anwesenheit über WLAN/Router wählbar (#79):** *Zentrale → Anwesenheit → „Anwesenheit
  erkennen über“*: GPS und WLAN (Standard) / nur GPS / nur WLAN. Router-Tracker ohne
  Koordinaten zählen mit „home“, auch wenn ein anderes Handy eine alte, ferne GPS-Position
  meldet. „Nur WLAN“ braucht keine Zone mit Koordinaten. Die Personen-Chips zeigen
  „da (WLAN)“ bzw. „da (GPS)“.
- **Einstellungs-Check im Selbsttest (#75):** benennt widersprüchliche Einstellungen samt
  Abhilfe – z. B. Raumfühler vorhanden, aber „Ohne Abgleich“; mehrere Thermostate ohne
  Raumfühler; „Hysterese“ ohne Raumfühler.
- **Schattenrechnung mit Grundlast (#28):** Die berechnete Ventilöffnung lernt, wie viel der
  Raum zum *Halten* des Ziels braucht (je Kelvin Differenz zur Außentemperatur), und hat einen
  langsamen Nachlauf, wenn der Raum länger unter dem Ziel bleibt. Vorher rechnete sie am Ziel
  0 %, obwohl das Thermostat zum Halten heizen muss. Die Diagnose zeigt `base_pct`,
  `integral_pct` und `base_per_k`. Bei direkter Ventilsteuerung wirkt nur der Nachlauf; die
  Grundlast wird nach einem Neustart neu gelernt.
- **Mail ohne Anmeldung (#76):** Schalter „Anmeldung am Server: mit Benutzer/Passwort / ohne“.
  Ohne Anmeldung werden Benutzer und Passwort ausgeblendet und gelöscht, und der Absender wird
  direkt abgefragt. Vorher nutzte der Test einen gespeicherten Benutzer weiter.
- **Lampen und Steckdosen als Anwesenheit (#72):** Auch Schalter/Steckdosen (z. B. PC) zählen
  als „jemand im Raum“; die Einstellung steht jetzt direkt unter den Meldern statt unter
  „Weitere Einstellungen“ – auch in Räumen ohne Melder.

### Behoben
- **Selbsttest ohne Raumfühler (#68):** Räume ohne eigenen Fühler sind kein Fehler mehr, sondern
  ein Hinweis „es zählt der Thermostat-Fühler“.
- **„Nur an anwesende Personen“ greift bei Handy-Apps (#78):** `notify.mobile_app_<gerät>` wird
  über den Geräte-Tracker der Person zugeordnet, nicht nur bei gleichem Namen.
- **Hilfetexte Kalibrierung (#71):** Jeder Modus erklärt, wann man ihn wählt (Hysterese gegen
  Sollwert-Ausgleich); „Offset am Thermostat“ erscheint nur bei Geräten mit Kalibrier-Entität.

## 2.0.1b11 – 2026-11-22

Enthält alles aus 2.0.1b10 (wurde nicht einzeln veröffentlicht).

### Behoben
- **Ohne externen Fühler kein „Fühler ausgefallen“ mehr (#68):** Ist kein Raumfühler
  eingetragen, regelt Raumklima auf den Fühler des Thermostats – das ist jetzt ein gültiger
  Zustand statt eines Ausfalls. Abgleich (Offset/Sollwert-Ausgleich) bleibt in diesem Fall
  aus, weil es nichts abzugleichen gibt. Die Diagnose sagt „keiner eingetragen, es zählt der
  Thermostat-Fühler“.
- **Gerät konfigurieren zeigt gespeicherte Werte (#69):** CO₂-Grenze, Hinweise pro Tag und
  Meldetakt erschienen beim erneuten Öffnen leer, obwohl sie gespeichert waren. Die Felder sind
  jetzt echte Auswahllisten mit Beschriftung („unbegrenzt“, „automatisch lernen“, „1000 ppm
  (Standard)“); gespeichert wird weiter als Zahl.
- **Homeoffice pro Raum wirklich getrennt (#72):** Hat ein Raum einen eigenen
  Homeoffice-Schalter, folgt er nur diesem – das allgemeine Homeoffice schaltet ihn nicht mehr
  mit ein. Umschalten wirkt sofort, nicht erst beim nächsten Takt.
- **Verlaufskurven ohne Überschwinger (#73):** Temperatur- und Feuchtekurven werden monoton
  geglättet. Bei Fühlern mit 0,5-K-Stufen schossen die Linien vorher über die Messwerte hinaus
  und schienen sich zu kreuzen.

## 2.0.1b10 – 2026-11-21

### Neu
- **Alternativen zum Präsenzmelder (#70):** Neben PIR/mmWave können jetzt auch **Geräte und Schalter** als Präsenzquelle gewählt werden (z. B. PC an/aus, Lampe). Für Verbrauchsschwellen wie „< 3 W“ kann ein Template-Binary-Sensor verwendet werden.
- **Homeoffice pro Raum (#72):** Jeder Raum kann eine eigene **Homeoffice-Entität** bekommen (z. B. `input_boolean` pro Büro). Damit lassen sich mehrere Räume unabhängig steuern, auch wenn die globale Homeoffice-Zeit weiter gilt.
- **Klarere Kalibrierungs-Hilfe (#71):** Für „Sollwert-Ausgleich“, „Ohne Abgleich“ und „Hysterese“ gibt es jetzt einen passenden Hilfetext; „Ohne Abgleich“ erklärt den 1:1-Modus.

### Tests
- Backend: 738 Tests auf Home Assistant 2026.2.3 grün; auf 2026.10.4 737 grün, ein bekannter Test zum Automatik-Modus bleibt offen.
- Frontend: 125 Tests grün.

## 2.0.1b9 – 2026-11-21

### Behoben
- **Mehrere Thermostate in einem Raum:** Der Raum gilt als „heizt“, sobald irgendeines seiner Thermostate heizt – nicht mehr nur das Haupt-Thermostat. Vorher konnte „Wartet auf Wärme“ erscheinen, obwohl ein weiteres Thermostat im Raum längst offen war.

### Neu
- **„Wartet auf Wärme“ mit Grund:** Die Raumkarte und die Übersicht sagen, woran es hängt:
  - Wärmepumpe lädt Warmwasser, taut ab oder steckt in einer Sperrzeit des Netzbetreibers (erkannt an Status-Sensoren wie `…warmwasserbetrieb`, `…abtauung`/`…defrost`, `…sperrzeit`),
  - das Thermostat misst am Heizkörper schon genug,
  - das Ventil ist zu.
  Neues Attribut `wait_reason` an der Raum-Entität.

## 2.0.1b8 – 2026-11-21

### Behoben
- **Karte neu gebaut:** gleicher Stand wie 2.0.1b7, aber mit aktualisierter `raumklima-card.js` (die erste b7 hatte die neue Karte noch nicht im Tag).

## 2.0.1b7 – 2026-11-21

### Behoben
- **Externen Temperaturfühler entfernen (#68):** Das Feld ist in der Gerätekonfiguration jetzt optional. Ohne externen Fühler fällt Raumklima auf den Fühler des Thermostats zurück. Der alte Pflichtwert verhinderte das Entfernen.
- **Gespeicherte Werte sichtbar (#69):** Die Raum-Einstellungen zeigen jetzt eine kompakte Übersicht „Gespeicherte Werte“ mit CO₂-Grenze, Hinweisen pro Tag und Meldetakt. Damit sind die Werte sofort sichtbar, auch wenn sie in den Untergruppen oder ohne CO₂-Sensor stehen.

### Tests
- Backend: 738 Tests auf Home Assistant 2026.2.3 grün; auf 2026.10.4 737 grün, ein bekannter Test zum Automatik-Modus bleibt offen.
- Frontend: 125 Tests grün.

## 2.0.1b6 – 2026-11-20

### Behoben
- **Offset pro Heizkörper (#67):** Weitere Thermostate, die noch nicht in `heat_sources` stehen, werden beim Anlegen einer Quelle nicht mehr aus der Regelung geworfen. Sie laufen mit Offset 0 weiter. Ein einzelner TRV kann jetzt unter *Heizquellen* einen eigenen Offset bekommen (z. B. +0,5 K), damit ein langsamer Heizkörper früher anläuft. Die Anzeige „Weitere Thermostate“ und die erwartete Solltemperatur berücksichtigen den Offset.

### Tests
- Regressionstest für `_source_config`: konfigurierte Quelle mit Offset, übrige Zusatz-Thermostate bleiben mit Offset 0 erhalten.
- Offset im Summary eines weiteren Thermostats.
- Backend: 738 Tests auf Home Assistant 2026.2.3 grün; auf 2026.10.4 737 grün, ein bekannter Test zum Automatik-Modus bleibt offen.
- Frontend: 125 Tests grün.

## 2.0.1b5 – 2026-11-19

### Neu
- **Debug-Protokoll abschaltbar (#66):** In *System & Diagnose* gibt es jetzt den Schalter „Debug-Protokoll“, standardmäßig an. Aus: Raumklima setzt den Logger nicht auf DEBUG, das HA-Log bleibt beim eingestellten Level; der Ringpuffer sammelt weiterhin Warnungen und Fehler für die Diagnose.

### Tests
- Regressionstest für den Logger-Level je Schalterstellung.
- Backend: 737 Tests auf Home Assistant 2026.2.3 grün; auf 2026.10.4 736 grün, ein bekannter Test zum Automatik-Modus bleibt offen.
- Frontend: 125 Tests grün.

## 2.0.1b4 – 2026-11-19

### Behoben
- **Boost lässt sich wieder ausschalten (#65):** Ein zweiter Klick auf den aktiven Boost-Knopf beendet den Boost jetzt direkt. Bisher öffnete er nur das Auswahlblatt; Beenden war dort zwar möglich, aber nicht offensichtlich.
- **Sollwert-Ausreißer werden nicht mehr gesendet (#64):** Weicht ein Sollwert um mehr als 2 K vom erwarteten Gerätewert ab, schreibt Raumklima ihn nicht mehr. Das verhindert, dass ein Thermostat, der einen alten hohen Wert hält, immer wieder mit 26 °C überschrieben wird. Der Vorgang wird als Warnung protokolliert.
- **Ziel-History in der Diagnose (#64):** Je Raum enthält die Diagnose jetzt die letzten Sollwert-Wechsel mit Zeit, Sollwert, Plan-Ziel, Erwartwert und Grund. Damit ist im Nachhinein sichtbar, warum ein Wert geschrieben wurde.

### Tests
- Regressionstests für Guard und Ziel-History.
- Frontend: 125 Tests grün.
- Backend: 736 Tests auf Home Assistant 2026.2.3 grün; auf 2026.10.4 735 grün, ein bekannter Test zum Automatik-Modus bleibt offen.

## 2.0.1b3 – 2026-11-19

### Behoben
- **Wartezeit bei mehreren Bewohnern (#61):** Steht eine Person an einem Arbeitsplatz und eine andere ist gerade erst kurz weg, gilt wieder die normale Wartezeit. Die Arbeitsplatz-Ausnahme greift nur noch, wenn alle Bewohner am Arbeitsplatz sind. Bisher wurde die Wartezeit schon übersprungen, sobald irgendeine Person dort war.
- **Klareres Protokoll:** Bei der Arbeitsplatz-Ausnahme steht jetzt „alle am Arbeitsplatz – keine Wartezeit“ statt der irreführenden Angabe „Wartezeit 30 min“.

### Tests
- Regressionstest für eine Person am Arbeitsplatz und eine Person, die gerade erst weg ist.
- Backend: 734 Tests auf Home Assistant 2026.2.3 grün; auf 2026.10.4 733 grün, ein bekannter Test zum Automatik-Modus bleibt offen.
- Frontend: 124 Tests grün.

## 2.0.1b2 – 2026-11-19

### Behoben
- **Anwesenheit ohne Handy-App (#60):** Wer nur über WLAN/Router als `home` gemeldet wird und keine GPS-Koordinaten liefert, gilt jetzt trotzdem als anwesend. Bisher zählte nach der Startphase nur GPS; die Heizung senkte ab, obwohl die Person zu Hause war. Sobald Koordinaten vorliegen, entscheidet weiterhin die GPS-Entfernung.
- **Abwesenheit bleibt eindeutig:** `not_home` ohne GPS zählt weiterhin als abwesend; „unknown“ oder „unavailable“ wird nicht als anwesend gewertet.

### Tests
- Person `home` ohne GPS bleibt dauerhaft anwesend; `not_home` ohne GPS bleibt abwesend; direkter Tracker zählt ebenfalls.
- Backend: 733 Tests auf Home Assistant 2026.2.3 grün; auf 2026.10.4 732 grün, ein bekannter Test zum Automatik-Modus bleibt offen.

## 2.0.1b1 – 2026-11-19

### Neu
- **Mittlere Raumkarte:** In „Darstellung“ gibt es pro Raum jetzt „große Karte“, „mittlere Karte“, „Kachel“ und „aus“. Die mittlere Karte zeigt Name, Status, Ist-Temperatur, Ziel/Grund, +/−, Ein/Aus, Boost sowie Feuchte, Ventil und Außentemperatur – ohne Drehregler, Statistikraster und Boost-Auswahl. Ein Boost startet dort mit der eingestellten Standarddauer; die Dauer ändern lässt sie sich weiterhin in der großen Karte.
- **Kompakte Karte direkt wählbar:** `custom:raumklima-medium-card` steht als eigene Kartenvariante bereit. Die Dashboard-Strategie nutzt sie automatisch für Räume mit „mittlere Karte“ und behält dabei die Reihenfolge bei.

### Tests
- Frontend: 124 Tests grün, inklusive mittlerer Karte und Karten-Alias.
- Backend: Layout-Tests auf Home Assistant 2026.2.3 und 2026.10.4 grün (je 4/4).

## 2.0.0 – 2026-11-18

**Stabile Version:** bündelt alle Änderungen seit 1.3.2 – von Entfeuchter und Anwesenheit über das Energie-Dashboard bis zu Boost und Fußbodenheizung.

### Neu
- **Boost mit Standarddauer:** Die in den Einstellungen gewählte Dauer gilt jetzt sofort beim Klick auf „Boost“. Der Pfeil daneben öffnet weiterhin die Auswahl (15/30/60/120 min, bis Zeitfenster, ohne Limit) für einen einzelnen Boost.
- **Entfeuchter:** Eigene Ein-/Ausschaltschwellen, Status-Chip in Raum- und Übersichtskarte, Einschaltverzögerung von 0–120 Minuten sowie optionale Leistungs- und kWh-Sensoren mit Verbrauch, Starts, Laufzeit und Kosten.
- **Anwesenheit:** Personen-Chips färben sich nach der Person (zu Hause, kommend, unterwegs, unbekannt); „Gilt für Personen“ ist ein aufgeräumtes Dropdown; Kinderzimmer werden vorgeheizt, wenn ihr Bewohner heranfährt.
- **Zeitplan und Vorheizen:** „Außerhalb der Zeitfenster“ direkt beim Zeitplan, Warnung bei unlogischen Temperaturen, Zeitplan-Zeile auf der Raumkarte, Vorheizen auch bei lückenlosem Zeitplan, Wechsel auf die Minute, Status „Wartet auf Wärme“.
- **Fußbodenheizung:** Sollwerte werden auf die Schrittweite des Geräts gerundet (z. B. 1-K-Gerät statt 21,5 °C); keine falschen „Sollwert nicht übernommen“-Warnungen mehr.
- **Energie-Dashboard:** Neue Blöcke für Geldfluss, Wärmepumpen-Laufzeiten, Heizkennlinie, Wärmepreis, PV/Akku, Hausstrom mit Grundgebühr und Einspeisung; Jahreszahl aus zwölf Monaten; Übernahme aus dem HA-Energie-Dashboard; Arbeitszahl laut Wärmepumpe und gemessen; „?“-Erklärungen an den Kacheln.
- **Dashboard:** Die Raumklima-Strategie lässt sich direkt beim Anlegen eines Dashboards auswählen; Handbuch und Installationsanleitung sind in Deutsch, Englisch und Französisch angeglichen.

### Behoben
- **Nachtlüften übersteht einen Neustart:** War ein Fenster im Nachtlüften offen, blieb diese Einstufung nach einem Neustart erhalten – keine falschen Fenster-Meldungen mehr.
- **Keine Fenster-Fehlalarme beim Start:** In den ersten Minuten nach dem Neustart zählt der Personenstatus, solange noch keine Ortung vorliegt; die Meldung kommt frühestens fünf Minuten nach dem Start.
- **Boost und Handverstellung enden pünktlich:** Raumklima stellt einen Wecker auf das Ende, statt bis zum nächsten Abgleich zu warten.
- **Diagnose:** Keine Koordinaten mehr, nur Log-Zeilen der eigenen Wohnung, Log-Puffer übersteht den Neustart, Entscheidungsprotokoll und Kurzverlauf über 24 Stunden.
- **Energie:** Arbeitszahl bei später eingebautem Wärmezähler über die gemeinsame Messzeit, keine Jahreshochrechnung ohne ausreichende Gradtage, Zeitraum ab dem ersten Messwert, Datum auf jeder PDF-Seite.
- **Bericht:** Der Zeitraum steht auf jeder Seite des PDF-Berichts.

### Tests
- Frontend: 123 Tests grün, inklusive Boost-Standarddauer, Personen-Chips, Entfeuchter und Fußbodenheizung.
- Backend: 731 Tests auf Home Assistant 2026.2.3 grün; auf 2026.10.4 730 grün, ein bekannter Test zum Automatik-Modus ist noch offen.

## 1.3.16b2 – 2026-11-17

### Behoben
- **Nachtlüften übersteht einen Neustart:** War ein Fenster im Nachtlüften offen, ging diese Einstufung bei einem Neustart verloren. Der Raum galt dann als „Dauerlüftung“, und es kamen Fenster-Meldungen. Jetzt wird Nachtlüften gespeichert und übernommen, solange das Fenster noch offen ist.
- **Keine Fenster-Fehlalarme beim Start:** Direkt nach dem Neustart liefern die Handys oft noch keine Koordinaten. Für einen Moment galt deshalb „niemand zu Hause“, und es kam „Fenster offen – niemand ist zu Hause“ (dringend, auch in der Ruhezeit). Jetzt zählt in den ersten 10 Minuten der Zustand der Person, solange noch keine Ortung da ist. Die Meldung kommt außerdem frühestens 5 Minuten nach dem Start.
- **Fenster-Meldungen nicht doppelt:** „Fenster bleibt offen – ich erinnere nicht mehr“ und die Spät-Erinnerung merken sich die Öffnung über einen Neustart.
- **Heimkommen:** Kommt jemand nach Hause, wird ein offenes Fenster sofort neu geprüft und gegebenenfalls als Nachtlüften gewertet, nicht erst beim nächsten Abgleich.

### Tests
- Nachtlüften bleibt nach dem Neustart erhalten, ohne Fenster-Meldungen.
- Person „home“ ohne Koordinaten zählt in der Startphase als anwesend, danach nicht mehr.

## 1.3.16b1 – 2026-11-17

### Neu
- **Einschaltverzögerung für den Entfeuchter:** Pro Raum einstellbar von 0 = sofort bis 120 Minuten. Die Feuchte muss so lange dauerhaft über der Einschaltschwelle bleiben; kurze Duschspitzen starten das Gerät nicht mehr. Fällt die Feuchte vorher oder geht ein Fenster auf, beginnt die Zeit neu.
- **Optionale Verbrauchsanzeige:** Wenn der Entfeuchter an einer messenden Steckdose hängt, lassen sich Leistungs- und kWh-Sensor zuordnen. Die Raumeinstellungen zeigen dann aktuelle Leistung, Gesamtverbrauch, Starts und Laufzeit; mit hinterlegtem Strompreis auch die Kosten.

### Tests
- Einschaltverzögerung startet erst nach Ablauf, kurze Spitzen starten nicht.
- kWh-Zähler wird mitgezählt; Leistung/Verbrauch bleiben ohne Sensor ausgeblendet.

## 1.3.15b1 – 2026-11-17

### Behoben
- **Anwesenheits-Chips auf dem Dashboard:** Die Farbe richtet sich jetzt nach der Person, nicht mehr nach dem Status der Wohnung. Grün nur, wenn die Person zu Hause ist; gelb für „kommend“, rot für unterwegs, grau für unbekannt. Damit ist ein abwesender Bewohner nicht mehr grün, nur weil jemand anderes da ist.
- **Fußbodenheizung mit Viessmann/ViCare (#58):** Raumklima runden den Sollwert jetzt auf die Schrittweite des Geräts. Ein Gerät mit 1-K-Schritten bekommt 22 °C statt abgelehnter 21,5 °C; die Gegenprobe nutzt denselben Wert und meldet keine falschen „Sollwert nicht übernommen“-Warnungen.

### Tests
- Personen-Chips: grün nur zu Hause, gelb bei „approaching“, rot bei „away“, grau bei „unknown“.
- Fußbodenheizung: 1-K-Gerät erhält keinen 0,5-K-Sollwert.

## 1.3.14b3 – 2026-11-17

### Behoben
- **„danach“ in der Zeitplan-Zeile:** Die Raumkarte zeigte bei „Zeitplan: 17,5 °C bis 18:00 · danach …“ immer den Wert außerhalb der Zeitfenster (z. B. die Wunschtemperatur). Schließt der nächste Block direkt an, steht jetzt dessen Temperatur dort – nur bei einer Lücke der Wert außerhalb.

### Neu
- **Absenkung bleibt sichtbar, wenn der Schimmelschutz anhebt:** Hebt der Schimmelschutz eine Absenkung an (z. B. niemand da → 16,5 °C, Schimmelschutz hält 17,5 °C), zeigt die Karte weiter „Abgesenkt – niemand da“ statt „Temperatur erreicht“, dazu ein kleines Schild mit dem gehaltenen Wert („Schimmelschutz hält 17,5° (statt 16,5°)“ beim Darüberfahren). Das Schild erscheint auch, wenn Zeitplan oder Ruhezeit angehoben werden; heizt der Raum deswegen, bleibt „Heizt“ mit Schild.

### Tests
- „danach“ mit lückenlosem Zeitplan und mit Lücke, ursprüngliche Regel unter dem Schimmelschutz.

## 1.3.14b2 – 2026-11-17

### Behoben
- **Vorheizen bei lückenlosem Zeitplan:** Ist jede Stunde des Tages mit einem Block belegt (z. B. 00:00–05:30 17,5 °C, dann 05:30–07:45 22 °C), gewann bisher immer der laufende Block – das Vorheizen auf den nächsten, wärmeren Block kam nie zum Zug, obwohl die Aufheizzeit gelernt war. Jetzt wird der wärmere Block rechtzeitig vorgezogen. „Vorheizen aus“, „frühestens um …“ und „höchstens … min vorher“ gelten weiter; ein kühlerer nächster Block wird nicht vorgezogen.
- **Zeitplanwechsel auf die Minute:** Ein neuer Block (und der berechnete Vorheizbeginn) wurde erst beim nächsten 10-Minuten-Abgleich übernommen – z. B. 05:52 statt 05:45. Jetzt stellt jeder Raum einen Wecker auf den nächsten Wechsel.
- **Nachtlüften für ein schon offenes Fenster:** Wird Nachtlüften eingeschaltet oder beginnt das Nachtfenster, während das Fenster bereits offen ist, gilt es jetzt sofort als Nachtlüften. Bisher blieb es bis zum Schließen „normales Lüften“ – mit „Raum kühlt aus“-Meldungen die ganze Nacht.
- **Diagnose:** Im Thermostat-Verlauf trägt jede Änderung (Sollwert, heizt/heizt nicht) ihren eigenen Zeitstempel statt den des letzten Moduswechsels.

### Neu
- **Status „Wartet auf Wärme“:** Liegt ein Raum mindestens 0,5 K unter dem Ziel, das Thermostat meldet aber „heizt nicht“ (z. B. verzögerte Cloud-Meldung oder die Heizungsanlage ist noch in ihrer eigenen Nachtabsenkung), zeigt die Karte das statt „Temperatur erreicht“.

### Tests
- Vorheizen bei lückenlosem Zeitplan (wärmer/kühler/aus), Wecker auf den Blockwechsel, Status „Wartet auf Wärme“, Nachtlüften nach nachträglichem Einschalten.

## 1.3.14b1 – 2026-11-16

### Behoben
- **Diagnose ohne Koordinaten:** Der Ortungsfilter stand mit Breiten- und Längengrad in der Datei – jetzt nur noch die Entfernung zum Zuhause, Zeit und Genauigkeit. Bitte ältere Diagnose-Dateien nicht öffentlich teilen.
- **Diagnose nur mit der eigenen Wohnung:** Log-Zeilen aus Räumen anderer Wohnungen werden herausgefiltert.
- **„Keine Ortung verfügbar“ nicht mehr direkt nach dem Start:** In den ersten 15 Minuten melden sich die Handys erst – erst danach wird gewarnt.

### Neu
- **Log-Puffer übersteht den Neustart:** Die letzten Log-Zeilen (bis 12 h) werden beim Beenden gespeichert und beim Start wieder vorangestellt, mit Markierung „— Neustart —“. Damit fehlt in der Diagnose nicht mehr alles vor einem Update.

## 1.3.13b1 – 2026-11-16

### Behoben
- **Kinderzimmer kühlt beim Heimkommen nicht mehr ab:** Ist ein Raum bestimmten Personen zugeordnet und fährt eine davon heran (im Vorheiz-Umkreis), wird ihr Raum vorgeheizt – auch wenn schon jemand anderes zu Hause ist. Bisher fiel das Zimmer kurz auf „kurz weg“, wenn ein Elternteil vor dem Kind ankam.
- **Richtiger Text:** In Räumen mit zugeordneten Personen heißt es jetzt „Kim nicht da – Absenkung …“ statt „alle weg“, wenn andere zu Hause sind.
- **Boost und Handverstellung enden pünktlich:** Raumklima stellt einen Wecker auf das Ende. Bisher lief ein Boost bis zum nächsten Abgleich (bis zu 10 min) weiter, und die Karte zeigte ein abgelaufenes „bis …“.

### Neu
- **„Fortsetzen“ wird protokolliert** („Handverstellung beendet – Automatik fortgesetzt“, mit Namen) – damit ist nachvollziehbar, warum eine Handverstellung endete.
- **Gesundheit: Thermostat springt auf den eigenen Zeitplan** – ab 3× in 24 h ein Hinweis; bei tado° mit Anleitung (Geofencing/Auto-Assist aus, „Manuelle Steuerung: bis ich sie beende“).
- **Diagnose reicht weiter zurück:** Entscheidungsprotokoll der letzten 24 h (statt 50 Zeilen), Anwesenheitswechsel der letzten 72 h, Kurzverlauf der Personen (ohne Orte) und Thermostate (Modus, Sollwert, Preset) über 24 h, Log-Puffer 12 h statt 6 h; die häufigste Debug-Zeile wird nur noch bei Änderung geschrieben. notify-Entitäten gelten als vorhanden.

### Tests
- Vorheizen bei herannahender Person trotz „jemand da“, Text mit Namen, Fortsetzen im Protokoll, Boost-Ende auf die Minute, tado-Hinweis, längere Diagnose.

## 1.3.12b1 – 2026-11-16

### Behoben
- **Klimaanlage leichter zu finden:** Im Reiter *Regelung* steht jetzt auch ohne Klimaanlage die Zeile „Kühlen – keine Klimaanlage“ mit dem Weg dorthin (*Heizquellen → Quelle hinzufügen*). Der missverständliche Begriff „AC-Quelle“ ist weg. Die Einstellungssuche findet die Heizquellen auch mit „AC“, „Klima“, „Klimagerät“, „Split“ und „Kühlen“.

## 1.3.11b1 – 2026-11-16

### Neu
- **Übernehmen aus dem Energie-Dashboard von Home Assistant:** Die Energie-Einstellungen zeigen, was dort schon eingetragen ist – Netzbezug, Einspeisung mit Vergütung, Preis-Entität oder fester Preis, PV, Akku geladen/entladen, bei Gas Zähler und Preis, und ein Gerät „Wärmepumpe“ als Zähler-Vorschlag. Ein Knopf füllt nur leere Felder; die eigene Auswahl bleibt. Versteht die heutige und die ältere Form der Energie-Einstellungen.
- **Hausverbrauch ohne eigenen Zähler:** Sind Netzbezug, PV-Ertrag und Einspeisung gewählt, rechnet Raumklima den Hausverbrauch Stunde für Stunde selbst aus (Netzbezug + PV − Einspeisung + Akku entladen − Akku geladen).

### Tests
- Vorschläge aus beiden Formen der Energie-Einstellungen, errechneter Hausverbrauch.

## 1.3.10b1 – 2026-11-16

### Neu
- **Strom im ganzen Haus:** Neuer Block im Energie-Dashboard – Netzbezug je Stunde × Stundenpreis plus volle Grundgebühr, also das, was der Versorger abrechnet. Aufgeteilt in Heizung und übriges Haus, mit Ø-Preis des Netzstroms und Anteil Selbstversorgung. Akku-Ladung aus dem Netz ist enthalten.
- **Einspeisevergütung** (*Energie → Schritt 3*, sobald ein Einspeise-Zähler gewählt ist): wird von der Hausrechnung abgezogen („unterm Strich“). Die Hilfe erklärt den Mischsatz bei Teileinspeisung.

### Behoben
- **Jahreszahl:** Misst der Zähler schon zwölf Monate, gilt immer diese Summe – auch bei „7 Tage“ oder „30 Tage“. Vorher wurde aus einer kalten Novemberwoche über die Außentemperatur hochgerechnet (z. B. 2.150 € statt ≈ 1.100 €).

### Tests
- Hausrechnung mit Grundgebühr und Einspeisevergütung.

## 1.3.9b1 – 2026-11-16

### Neu
- **Energie-Dashboard ausgebaut:** Neue Blöcke „Wohin geht das Geld?“ (Heizung, Warmwasser, Grundgebühr, PV-Ersparnis), „Wann läuft die Wärmepumpe?“ (Wochentag × Stunde mit Ø-Preis), „Heizkennlinie deines Hauses“ (je 1 °C kälter, Heizgrenze), „Was kostet 1 kWh Wärme?“ (Vergleich mit Gas, Öl, Wärmepumpe; Vergleichspreise einstellbar), „PV & Akku“ und „Wärme erzeugt“. Dazu, was der dynamische Tarif gegenüber dem Börsen-Mittel gespart hat und was die günstigsten Stunden höchstens gebracht hätten. Blöcke erscheinen nur, wenn die Daten dafür da sind.
- **Akku richtig gerechnet:** Neue Einstellungen „Akku geladen“ und „Akku entladen“. Raumklima verfolgt Stunde für Stunde, wie viel des gespeicherten Stroms aus dem Netz kam – nachts aus dem Netz geladener Akku-Strom zählt zum Ladepreis statt als kostenlos.
- **Arbeitszahl zweimal:** Neue Einstellung „Strom laut Wärmepumpe“ – das Dashboard zeigt die Arbeitszahl laut Wärmepumpe und gemessen mit deinem Zähler (z. B. „4,3 – 5,1“).
- **Einspeisung** als eigener Zähler für den PV-Block.
- **„?“ an jeder Kachel und jedem Block** mit einer kurzen Erklärung, was man sieht und was ein guter Wert ist.
- **Jahreszahl aus den letzten 12 Monaten,** wenn der Zähler so lange misst und die Außentemperatur für eine Hochrechnung fehlt. Ältere Tage holen die Außentemperatur aus der Statistik des eigenen Außenfühlers.
- **Lernen** liegt jetzt im Reiter „Verlauf & Lernen“, der Reiter „Energie“ zeigt nur noch Energie.

### Behoben
- Einheiten an allen Zahlen (kWh, €, ct/kWh), Achsen mit Werten in kWh und °C, Datum je Woche, Tag antippen zeigt seine Werte.
- Strompreis mit Achse in ct, „jetzt“-Strich und Legende; Preisquellen ohne überlappende Texte und doppelte Namen.
- „Wer verbraucht die Wärme?“ zeigt die Ventilstunden und weist auf Räume hin, die deutlich mehr brauchen.

### Tests
- Akku aus dem Netz geladen kostet den Ladepreis, mit PV geladen bleibt er kostenlos; Wochenraster, Lastverschiebung, Heizkennlinie, Wärmepreis-Vergleich; Energiekarte mit Achsen, Einheiten, Erklärungen und ohne PV-Block bei Gas.

## 1.3.8b1 – 2026-11-16

### Behoben
- **Entfeuchter von außen eingeschaltet – Karte zeigt es sofort:** Wird der Entfeuchter per App, Taster oder Automation geschaltet, beobachtet Raumklima die Entität jetzt selbst und aktualisiert den Raum sofort. Bisher erschien der Chip erst mit der nächsten Temperatur- oder Feuchte-Meldung, und „seit …“ blieb bei Handbedienung leer.
- **Übersicht:** Die Raumkacheln zeigen einen laufenden Entfeuchter jetzt auch – als kleines Symbol mit Laufzeit (orange, wenn er ohne Besserung läuft). Bisher gab es den Chip nur auf der einzelnen Raumkarte; dort steht jetzt ebenfalls die Laufzeit.
- **Energie – Arbeitszahl bei später eingebautem Wärmezähler:** Zeichnet die Wärmemenge (z. B. Stiebel) erst seit September auf, der Stromzähler aber seit einem Jahr, wird die Arbeitszahl nur über die gemeinsame Zeit gerechnet (vorher 0,48 statt ≈ 3). Gleiches gilt für den Warmwasser-Anteil bei „Zähler misst Heizung + Warmwasser“.
- **Energie – Jahreshochrechnung:** Ist die Außentemperatur nur für einen kleinen Teil des Zeitraums bekannt, rechnet Raumklima nicht mehr über Gradtage hoch (vorher z. B. 17 600 € statt ≈ 1 100 €). Bei einem ganzen gemessenen Jahr gilt die gemessene Summe.

### Tests
- Entfeuchter von außen geschaltet: Raum zeigt Status und Laufzeit sofort; Hochrechnung ohne ausreichende Gradtage.

## 1.3.7b1 – 2026-11-16

### Neu
- **Zeitplan einfacher (Issue #52):** „Außerhalb der Zeitfenster“ steht jetzt direkt unter den Zeitfenstern statt unter „Weitere Einstellungen“, mit einer Zeile, was gilt („im Zeitfenster gilt seine Temperatur, außerhalb 17 °C“). Beim ersten Zeitfenster eines Raums stellt Raumklima „Außerhalb“ von selbst auf „Kurz weg“ – sonst heizt der Raum zwischen den Fenstern auf die Wunschtemperatur weiter und der Zeitplan scheint nicht zu wirken. Eine bewusste Wahl bleibt unangetastet.
- **Warnung,** wenn es außerhalb der Fenster wärmer wäre als in einem Fenster.
- **Raumkarte zeigt den Zeitplan:** „Zeitplan: 20 °C bis 20:00 · danach 17 °C“ bzw. „ab 06:00 22 °C · bis dahin 17 °C“ – auch mit Zeitplan-Helfer.
- **Handbuch:** Abschnitt „Zeitplan: wann welche Temperatur“ (de/en/fr).

### Tests
- Ende des laufenden Fensters (auch über Mitternacht und ganztägig), Zeitplan-Status für die Raumkarte.

## 1.3.6b1 – 2026-11-16

### Behoben
- **„Gilt für Personen“ in der Raumregelung:** Die lange Reihe aller Personen und Schalter ist jetzt eine aufgeräumte Auswahl. Nur gewählte Einträge erscheinen als entfernbare Chips; neue Personen oder Schalter (z. B. ein TV-ZDF-Schalter) lassen sich über ein Dropdown hinzufügen.

### Tests
- Dropdown enthält nur noch nicht gewählte Personen/Schalter, Auswahl bleibt erhalten und nicht gewählte Einträge bekommen keinen Chip.

## 1.3.5b1 – 2026-11-16

### Neu
- **Entfeuchter-Status in der Raumkarte:** Solange der Entfeuchter läuft, erscheint in der Raumkarte ein eigener Chip. Läuft er länger als drei Stunden ohne Besserung, wird der Chip zur Warnung; beim Ausschalten verschwindet er wieder.

### Tests
- Chip erscheint nur bei laufendem Entfeuchter, zeigt den Warnzustand und wird beim Ausschalten ausgeblendet.

## 1.3.4b1 – 2026-11-16

### Neu
- **Entfeuchter mit eigenen Schwellen:** Einschalten und Ausschalten lassen sich je Raum getrennt einstellen – unabhängig vom Lüfthinweis. Ohne eigene Wahl gilt weiterhin die Feuchtegrenze und 5 % darunter; die Ausschaltschwelle bleibt immer mindestens 1 % unter dem Einschalten.
- **Aktueller Raum im Kopf:** Die Raumeinstellungen zeigen oben dauerhaft Raumname und Wohnung – auch beim Scrollen.

### Tests
- Getrennte Ein-/Ausschaltschwelle 65/55, Begrenzung einer zu hohen Ausschaltschwelle und Validierung im Raum-Update.
- Karte zeigt beide Schwellen samt Rückfallwerten und blendet den Raumkopf in der Suche aus.

## 1.3.3b1 – 2026-11-16

### Neu
- **Benachrichtigungen je Wohnung:** In den Einstellungen gibt es unter „Wer bekommt was“ die Gruppe „Wohnungen je Empfänger“. Für jede Push-Nummer lässt sich pro Wohnung ein Häkchen setzen – ohne Häkchen bekommt die Person dort keine Meldungen. Die Nachrichtenarten (Lüften, Frost, Bericht …) bleiben in der jeweiligen Wohnung einstellbar.

### Behoben
- **Datum im Bericht:** Jede Seite des PDF-Berichts zeigt jetzt den konkreten Zeitraum – auch bei einem Wochenbericht und in der Energie-/Kostenseite.

### Tests
- Wohnungs-Auswahl in der Karte, Umschalten schreibt nur in die gewählte Wohnung, keine Zustellung über Wohnungen hinweg.
- Zeitraum auf jeder PDF-Seite.

## 1.3.2 – 2026-11-16

### Neu
- **„Zähler misst: nur Heizung / Heizung + Warmwasser“** (*Energie → Schritt 2*): Misst ein Zähler beides zusammen – z. B. ein Energiemanager, der die Wärmepumpe stündlich misst –, teilt der Warmwasser-Zähler nur noch auf und wird nicht doppelt gezählt. So lässt sich der fein messende Zähler für die Kosten nehmen und der träge Zähler der Wärmepumpe nur für die Aufteilung.

### Behoben
- **Zeitraum ab dem ersten Messwert:** „365 Tage“ rechnete zwölf Grundgebühren, auch wenn der Zähler erst seit zwei Monaten aufzeichnet. Jetzt beginnt der Zeitraum beim ersten Messwert, das Dashboard zeigt „Daten ab …“.
- **Kurze Namen der Preisquellen:** ohne lange Kennungs-Ziffern, dafür mit dem Namen der Integration – dreimal „EPEX Spot Data Total Price“ ist jetzt unterscheidbar.

### Tests
- Gesamtzähler aufteilen (Warmwasser nie mehr als das Ganze), kurze Quellennamen.

## 1.3.1 – 2026-11-16

### Neu
- **Plan-Umschalter (Issue #52):** Ein Auswahl-Helfer, eine Auswahl-Entität oder ein Schalter schaltet zwischen Plänen um – z. B. „Arbeitszeit“, „frei“, „krank“ (*Allgemein → Anwesenheit & Absenkung*). Je Raum legst du unter *Zeitplan → Weitere Einstellungen* fest, was in welchem Plan gilt: eigene Zeitfenster, ein Zeitplan-Helfer, ganztägig die Wunschtemperatur oder gar kein Zeitfenster. Ein Wechsel wirkt sofort.

### Behoben
- **„Feuchte steigt – lüften statt heizen“ bei sinkender Feuchte (Issue #55):** Die Meldung kam, wenn mehr Wasserdampf in der Luft war, die relative Feuchte aber sank, weil der Raum wärmer wurde („von 58 auf 57 %“). Jetzt muss auch die relative Feuchte um mindestens 3 Prozentpunkte steigen, und Anfangs- und Endwert sind Mittelwerte derselben Zeitfenster wie die Prüfung.

### Tests
- Plan-Umschalter je Raum (Helfer, ganztägig, kein Zeitfenster, wie sonst); wärmer werdender Raum löst keine Feuchte-Meldung aus.

## 1.3.0 – 2026-11-15

Die große Herbst-Version: Energie und Kosten für alle Heizungsarten, ein neuer PDF-Bericht, Heizöl mit Tank, Entfeuchter, Schulferien, Zeitplan-Helfer und Hysterese. Alle Einzelheiten stehen in den Beta-Einträgen darunter (1.2.3b1 bis 1.3.0b9).

### Neu
- **Energie & Tarife neu:** vier Schritte mit Anleitung und Erklärung bei jeder Einstellung – Wärmepumpe, Gas, Heizöl, Fernwärme oder Strom direkt. **Warmwasser** und **Hausstrom** (PV und Batterie Stunde für Stunde abgezogen), **Preisquellen mit Reserve** (z. B. Anbieter-Sensor plus EPEX Spot), Kosten bei dynamischem Tarif Stunde für Stunde. Raumklima rechnet nur aus und steuert die Heizung nicht.
- **Energie-Dashboard neu:** Kosten mit Hochrechnung, gemessene Arbeitszahl, bezahlter Ø-Preis, Tagesbalken mit Außentemperatur, Strompreis-Kurve, Kosten je Raum, Datenqualität.
- **PDF-Bericht neu:** Seite 1 „Auf einen Blick“ in ganzen Sätzen mit den drei besten Tipps, danach „Energie und Kosten“ und alle Details. Per E-Mail steht die Kurzfassung im Mailtext.
- **Heizöl:** Preis je Liter, Tankfüllstand mit Reichweite und Bestellhinweis, letzter Winter, Preisverlauf, Marktpreis.
- **Entfeuchter** je Raum, **Schulferien-Kalender** (Morgenfenster später), **Suche** in den Einstellungen.
- **Zeitplan-Helfer** (`schedule.*`) statt eigener Zeitfenster, **Schalter und Präsenz-Sensoren** in „Gilt für Personen“, **Hysterese-Regelung** (Ventil ganz auf/zu).
- **Gesundheitshinweis** „Thermostat heizt über dem Ziel“.

### Behoben
- Ganztägige Zeitfenster `00:00–00:00`, Abwesenheit nie wärmer als der Zeitplan, Vorheizen für zugeordnete Personen.
- Ventil zu zählt nie als Heizen – auch im Modus „Auto“; Batteriesensoren werden nicht mehr als Ventilstellung erkannt.
- Steuerung und Bericht rechnen mit demselben Preis (netto/MwSt/Abgaben); Jahreshochrechnung einheitlich nach Gradtagen.
- Aufgeklappte Abschnitte bleiben beim Neuzeichnen offen; „ganztägig“ statt „00:00–00:00“ beim Lernen; ungültige Räume bei „Gäste gelten für“ werden ignoriert.

### Tests
- Backend 696 Tests, Frontend 112 Tests grün.

## 1.3.0b9 – 2026-11-15

### Neu
- **PDF-Bericht neu gedacht – oben kurz, unten lang:** Seite 1 „Auf einen Blick“ erzählt in ganzen Sätzen, was los war (Kosten, Vergleich, Wetter, wer am meisten Wärme brauchte, Arbeitszahl, günstige Stunden, Wohlfühlzeit), dazu die drei wichtigsten Tipps. Die erste Kennzahl ist jetzt die Kosten, wenn sie bekannt sind.
- **Energie und Kosten als Seite 2:** Kosten mit Tageswert und Jahreshochrechnung, Verbrauch Heizung + Warmwasser, Arbeitszahl (Heizung und Warmwasser), bezahlter Ø-Preis gegen Mittel, Wärmepreis, Anteil aus PV und Batterie, Anteil am Hausstrom, Tagesbalken mit Außentemperatur, **Kosten je Raum**, Einzelwerte – Entitäten nur noch kleingedruckt unter „Datenquellen“.
- **E-Mail:** Die Kurzfassung steht im Mailtext, darunter die wichtigsten Hinweise und ein Tipp; das ausführliche PDF hängt an.

### Behoben
- Feste deutsche Texte auf der Energieseite („Ölpreis“, „€/Jahr“, „30-Tage-Ø“) sind jetzt übersetzt.

### Tests
- Wärmepumpen-Bericht mit Warmwasser, Kosten je Raum, Kurzfassung und E-Mail-Text in de/en/fr.

## 1.3.0b8 – 2026-11-15

### Behoben
- **Aufgeklappte Abschnitte bleiben offen:** Anleitungen in *Energie & Tarife*, „Details und Sensoren“, Entscheidungen im Protokoll und ähnliche Aufklapper gingen nach Sekunden wieder zu – die Karten zeichnen bei jeder Zustandsänderung in Home Assistant neu. Jetzt merkt sich jede Karte, was offen ist.

## 1.3.0b7 – 2026-11-15

### Neu
- **Hysterese-Regelung (Issue #54):** neue Kalibrierart „Hysterese (auf/zu)“ je Raum. Unter Ziel − ½ Hysterese stellt Raumklima den Sollwert am Thermostat ganz hoch (Ventil auf), über Ziel + ½ ganz runter (Ventil zu), dazwischen bleibt es. Weniger Ventilbewegungen, etwas mehr Schwankung. Breite einstellbar (Standard 0,5 K).
- **Zeitplan-Helfer (Issue #52):** pro Raum ein HA-Zeitplan-Helfer (`schedule.*`) statt der eigenen Zeitfenster. „An“ = Zeitfenster aktiv; `temperature` im Datenfeld des Blocks wird übernommen, sonst die Wunschtemperatur. Vorgeheizt wird auf den nächsten Start (`next_event`).
- **Schalter in „Gilt für Personen“ (Issue #53):** neben Personen auch `input_boolean` (z. B. Gast-Schalter) und Präsenz-Sensoren (`binary_sensor` mit Klasse presence/occupancy). „An“ zählt wie „Person da“.
- **Gesundheitshinweis „Thermostat heizt über dem Ziel“ (Issue #51):** wenn ein Gerät eine halbe Stunde lang heizt, obwohl der Raum mindestens 1 K über dem Ziel liegt – mit den typischen Ursachen.

### Behoben
- **Ventil zu = heizt nicht, auch im Modus „Auto“ (Issue #34):** Läuft das Thermostat mit eigenem Programm, wurde die Ventil-Prüfung übersprungen.
- **Energie-Karte:** „Details und Sensoren“ klappte sofort wieder zu – die Karte zeichnete bei jeder Zustandsänderung neu.
- **Lernen:** ganztägige Anwesenheit heißt „ganztägig“ statt „00:00–00:00“.
- **Gäste:** unbekannte Raum-Kennungen in „Gäste gelten für“ (z. B. „undefined“ aus einer alten Karte) zählen nicht mehr als Auswahl.

### Tests
- Ventil-Prüfung im Auto-Modus, „heizt über dem Ziel“, Gast-Schalter pro Raum, Zeitplan-Helfer, Hysterese-Schaltpunkte.

## 1.3.0b6 – 2026-11-15

### Neu
- **Energie & Tarife neu aufgebaut:** vier Schritte – *Wie heizt ihr?*, *Was wird gemessen?*, *Was kostet die kWh?*, *Vergleich mit Klimagerät* – mit aufklappbarer Anleitung je Schritt und einer Erklärung hinter jedem **?**. Es erscheinen nur die Felder, die zur gewählten Heizung passen; „automatisch“ als Energiequelle entfällt.
- **Warmwasser:** eigener Zähler für Strom und – bei Wärmepumpen – erzeugte Wärme. Warmwasser zählt zu den Kosten, erscheint aber als eigener Balken; die Kosten je Raum zeigen nur das Heizen.
- **Hausstrom:** optional Hausverbrauch und Netzbezug. Daraus Anteil der Heizung am Hausstrom und – Stunde für Stunde – wie viel Strom aus PV und Batterie kam (kostet nichts).
- **Preisquellen mit Reserve:** eine Hauptquelle (z. B. Sensor des Anbieters) und beliebig viele Reserven (z. B. EPEX Spot von Energy-Charts, SMARD, Awattar). Liefert die Hauptquelle nichts, springt die nächste ein – auch im Verlauf, Stunde für Stunde.
- **Preisvorschau:** gelesen aus EPEX Spot (`data`), 1KOMMA5° (`forecast`), Nordpool (`raw_today`) und Tibber-Formaten; das Dashboard zeigt die Strompreis-Kurve mit günstigen und teuren Stunden.
- **Energie-Dashboard neu:** Kosten mit Tageswert und Jahresprognose, Verbrauch Heizung + Warmwasser, gemessene Arbeitszahl, bezahlter Ø-Preis gegen Tagesmittel und Anteil günstiger Stunden, Tagesbalken mit Außentemperatur, Kosten je Raum, Preisquellen und Hinweise zur Datenqualität; Sensor-Details eingeklappt.
- **Grundgebühr-Anteil:** ganz (eigener Wärmepumpen-Zähler) oder nach Anteil am Hausverbrauch.

### Behoben
- **Dynamischer Tarif:** Kosten werden jetzt als Σ kWh × Preis der jeweiligen Stunde gerechnet statt mit dem ungewichteten Durchschnittspreis.
- **Gleicher Preis überall:** Netto/MwSt und Abgaben gelten jetzt auch für den Preis in der Steuerung (Klimagerät-Vergleich), nicht nur im Bericht. Bei netto kommt die MwSt auf Preis *und* Abgaben.
- **Jahresprognose:** einheitlich nach Gradtagen (Warmwasser und Grundgebühr nach Tagen); zu wenige Heiztage → keine Hochrechnung statt einer linearen Schätzung.
- **Preis-Sensoren ohne Statistik** (ohne `state_class`) werden aus dem Verlauf gemittelt.
- Bei Gas, Öl und Fernwärme nutzt der Klimagerät-Vergleich den Preis aus *Energie & Tarife* – kein doppelter Gaspreis mehr.

### Entfernt
- Einstellungen „Preisgrenze“ und „Bei günstigem Strom vorheizen“ sind ausgeblendet: Raumklima rechnet bei der Energie nur aus und steuert nichts.

### Tests
- Preis-Umrechnung, Preisvorschau-Formate, Kosten je Stunde, PV-Anteil, Arbeitszahl, Warmwasser in der Hochrechnung, Grundgebühr-Anteil, Reserve-Preisquelle.

## 1.3.0b5 – 2026-11-15

### Neu
- **Suchfeld in Auswahllisten:** Lange Entitäts- und Zähler-Auswahllisten haben jetzt ein Suchfeld direkt über der Auswahl.
- **PV-Ertrag:** Gesamtzähler ohne Reset werden jetzt auch erkannt, wenn sie „Lebensdauer“, „erzeugte Energie“ o. Ä. heißen. MWh wird automatisch in kWh umgerechnet.
- **Bessere Hilfe für die Zählerwahl:** Die Texte erklären jetzt, dass bei einer Wärmepumpe der Stromzähler der Wärmepumpe als Hauptzähler dient und Tages-/Wochenwerte mit Reset ungeeignet sind; die Wärmemenge kommt in ihr eigenes Feld.
- **Energie im PDF-Bericht:** Der Bericht bekommt eine Seite „Energie und Kosten“ mit Quelle, Zähler, Tarif, Verbrauch, Kosten, PV-Ertrag, Wärmemenge und – bei Öl – Tankfüllstand und Bestellhinweis.

### Tests
- Suchfeld für lange Auswahllisten, Energie- und Kostenseite im PDF.

## 1.3.0b4 – 2026-11-15

### Neu
- **Marktpreis für Heizöl:** Optionale Preis-Entität in €/L. Die Energie-Karte zeigt den aktuellen Marktpreis, den 30-Tage-Vergleich und die Differenz zu deinem eigenen Einkaufspreis.

### Tests
- Preisumrechnung (€/L, ct/L, €/m³, €/kWh) und Marktpreis-Anzeige.

## 1.3.0b3 – 2026-11-15

### Behoben
- **Öltank:** Kurzes Prellen des Füllstands (z. B. ±20 l/Tag) wird nicht mehr als Verbrauch gezählt. Der Verbrauch wird jetzt als Netto-Differenz pro Segment zwischen zwei Tankfüllungen berechnet.

### Neu
- **Letzter Winter:** Liter und Tage aus dem letzten Winter manuell eintragen; Raumklima zeigt daraus den durchschnittlichen Tagesverbrauch.
- **Preisverlauf:** Beim Ändern des Ölpreises wird der Preis mit Datum automatisch notiert; die letzten Werte erscheinen in der Energie-Karte.
- **Energie-Zeitraum:** Die Energie-Karte kann jetzt auch 180 und 365 Tage zeigen.

### Tests
- Tank-Jitter, Netto-Verbrauch pro Segment und echte Nachfüllungen.

## 1.3.0b2 – 2026-11-15

### Behoben
- **Ganztägige Zeitfenster:** `00:00–00:00` gilt jetzt als ganzer Tag statt als leeres Fenster.
- **Abwesenheit:** Die Absenkung liegt nie über dem gerade gültigen Zeitplan; „kurz weg“ kann einen niedrigeren Nachtwert nicht mehr überstimmen.
- **Vorheizen:** Fährt eine dem Raum zugeordnete Person heran, wird auch dieser Raum vorgeheizt – nicht nur Räume ohne Personenzuordnung.

### Neu
- **Suche in den Einstellungen:** Unter den Treffern erscheint „Auch in“ mit Raum und Reiter, wenn derselbe Begriff in anderen Räumen vorkommt.

### Tests
- Ganztagsfenster, Abwesenheit gegen Zeitplan, Vorheizen für zugeordnete Personen und „Auch in“-Treffer.

## 1.3.0b1 – 2026-11-15

### Neu
- **Schulferien-Kalender:** Ein eigener Kalender mit ganztägigen Ferienterminen kann Morgen-Zeitfenster nach hinten verschieben. Zeitfenster, die vor 12:00 beginnen, starten an Ferientagen um die eingestellte Zeit später (Standard 60 min, 0 = aus); die gespeicherten Zeiten bleiben unverändert.
- **Entfeuchter:** Pro Raum optional eine Steckdose, ein Ventilator oder ein natives Entfeuchter-Gerät. Raumklima schaltet ab der Feuchtegrenze ein und 5 % darunter wieder aus, nicht bei offenem Fenster. Läuft der Entfeuchter, verzichtet der Schimmelschutz auf den Heizboost; nach drei Stunden ohne Besserung schützt die Heizung wieder.
- **Heizöl als Energiequelle:** Ölverbrauch in Litern, Preis je Liter und Umrechnung in kWh; die Kosten erscheinen wie bei den anderen Quellen im Energie-Reiter und im Bericht.
- **Öltank:** Optionaler Füllstandsfühler in `%`, `L` oder `m³`. Raumklima schätzt Verbrauch und Resttage aus sinkendem Füllstand, ignoriert Nachfüllungen und zeigt „Öl bestellen“, wenn die eingestellte Restmenge oder eine Restlaufzeit von 14 Tagen erreicht ist.

### Tests
- Ferienkalender: ganztägiger Termin erkannt, Morgenfenster verschoben, übrige Fenster unverändert, Ende der Ferien setzt den Zeitplan zurück.
- Entfeuchter: Schalten an der Feuchtegrenze, Hysterese, Fenster-aus und Rückfall auf den Schimmelschutz.
- Heizöl: Liter-Umrechnung, Tankverbrauch mit Nachfüllung, Resttage und Bestellhinweis.

## 1.2.3b1 – 2026-11-15

### Behoben
- **Ventilsensor-Erkennung:** Batterie-Sensoren werden nicht mehr als Ventilstellung verwendet, auch wenn sie in Prozent melden. Das verhindert die Fehlerkennung eines Ventilator-Batteriesensors in allen Räumen (Issue #48).

### Tests
- Neuer Regressionstest: Ein Batteriesensor in Prozent wird nicht als Ventil erkannt.

## 1.2.2 – 2026-11-14

Korrekturen nach der vollständigen Code-Prüfung.

### Behoben
- **E-Mail über die SMTP-Integration von Home Assistant:** Der Aufruf von `smtp.send_message` war falsch gebaut
  (Ziel in den Daten statt als Ziel des Aufrufs, PDF-Anhang als Text statt als `media_source`-Angabe). Test-Mail
  und Berichtsversand über diesen Weg schlugen fehl – jetzt wie in der HA-Doku.
- **Einrichtungsassistent:** Mit gewählten Präsenzmeldern wurde der Raum abgelehnt (das Feld gehört nicht zu
  „Raum anlegen“) – die Melder werden jetzt danach gesetzt. Fehlen Thermostat oder Fühler, sagt der Assistent,
  dass kein Raum angelegt wurde.
- **Mehrere Wohnungen:**
  - „Raum hinzufügen“ und der Assistent legen den Raum in der gewählten Wohnung an (vorher immer in der ersten),
    der Assistent ändert nur die gewählte Wohnung.
  - Sichern/Wiederherstellen gilt je Wohnung: nur ihre Räume, nur ihre Einstellungen (vorher eine beliebige Wohnung
    mit allen Räumen).
- **Klimaanlage statt Gas:** In Gas-/Fernwärme-Haushalten wurde der Gaspreis als Strompreis gerechnet – die
  Klimaanlage galt bei jedem COP über 1 als günstiger. Neu: *Strompreis* unter *Energie & Tarife → Weitere
  Einstellungen*; ohne ihn wird nicht verglichen. Gilt auch für „bei günstigem Strom vorheizen“.
- **Raum neu laden:** Laufende Timer (Bestätigung eines Handeingriffs, Ende der Ventilpflege) werden abgebrochen,
  ein entladener Raum schreibt nicht mehr in den Speicher – vorher konnte er frische Werte überschreiben.
- **Raum löschen** entfernt auch seine Speicherdatei.
- **Unwetter-Warnung** kam nach jedem Neustart erneut (gemerktes Ereignis wurde beim Start gelöscht).
- **Sprachansagen** beachten „nur wenn jemand zu Hause ist“ wie Push-Nachrichten.
- **Wetter in den Einstellungen:** Sonnenauf- und -untergang statt Dämmerung; „gefühlt“ nur, wenn das Wetter es
  liefert; die leere Zeile „Nächste Stunden“ ist entfernt.
- „Raum zurücksetzen“ und „Vorlage anwenden“ nehmen nur Raumklima-Räume an.

## 1.2.1 – 2026-11-14

Korrekturen nach der Code-Prüfung von 1.1/1.2.

### Behoben
- **Frostschutz je Raum ist eine Untergrenze, keine Regel:** Unter 5 °C galt bisher nur das Ziel 5 °C –
  ein höherer Wunsch, Boost oder Zeitplan griff erst darüber. Jetzt wird mindestens auf den Frostschutz
  geheizt, ein höheres Ziel gilt weiter; frei erst 0,5 K darüber (kein Takten an der Grenze).
- **„Frostschutz“ in Nachtabsenkung und außerhalb der Zeitfenster wieder wie bis 1.1:** Seit 1.2.0 galten dort
  still 5 °C statt der Sicherung der Wohnung (Standard 16 °C). Jetzt wieder die Sicherung, nie unter dem
  Raum-Frostschutz.
- **Kalender:** „Urlaub“ zählt nur noch aus dem eingestellten Kalender – „Urlaub Müller“ im Teamkalender
  schaltete die ganze Wohnung ab. Schlagwörter als ganzes Wort oder Wortende („Dienstreise“ ja, „Preise“,
  „Reisepass“ nein). Bei `off` meldet HA den *nächsten* Termin – der zählt nur noch, wenn er laut Start/Ende
  jetzt läuft. Weitere Kalender werden höchstens alle 10 Minuten abgefragt (vorher jede Minute).
- **Vor-Stopp (Lernmodell 2.0):** Galt dauerhaft – Räume blieben bis 0,5 K unter dem Wunsch, der Sollwert sprang
  bei jedem Messwert. Jetzt nur nach einer echten Aufheiz-Phase mit erwarteter Sonne, mit Hysterese.
- **Fußbodenheizung:** Das Band verglich die Raumtemperatur statt des Sollwerts – ein gesenkter Wunsch blieb hängen.
- **Kühlen:** nicht mehr bei offenem Fenster oder ausgeschaltetem Raum; 1 K Hysterese unter der Kühlgrenze;
  eine Klimaanlage im Modus „cool“ wird beim Heizen auf „heat“ gestellt.
- **Direkte Ventilsteuerung:** nimmt nie mehr `valve_closing_degree` (Sonoff TRVZB), sondern die Öffnung;
  der Thermostat-Sollwert wird weiter gesetzt; Änderungen unter 5 % werden nicht gefunkt (Batterie).
- **Verschattung:** fährt nicht vor ein offenes Fenster / eine offene Tür (Aussperren); Hysterese gegen
  Auf/Zu alle 5 Minuten; Rollläden ohne Positionsangabe werden nicht dauernd erneut gefahren; Protokolltext
  bei 0 Minuten Pause korrigiert.
- **Prüfungen:** `recorder` als `after_dependencies` (hassfest), Lint bereinigt.

## 1.2.0 – 2026-11-14

### Neu
- **Frostschutz je Raum:** Neben Wunschtemperatur und den beiden Absenkungen lässt sich pro Raum ein Frostschutz einstellen (Standard 5 °C). Fällt die gemessene Raumtemperatur darunter, heizt Raumklima unabhängig von Zeitplan, Abwesenheit oder Heizpause. Der Wert wird auch für „Frostschutz“ in der Nachtabsenkung und als Wert außerhalb der Zeitfenster verwendet.
- **Wetterbereich:** Wetterquelle und Außentemperatur-Geber sind jetzt direkt im Reiter „Wetter“ wählbar; Sonnenaufgang und Sonnenuntergang werden angezeigt.
- **System & Diagnose:** Der Bereich „Erweitert“ zeigt zusätzlich die Kartenversion, die Datenquelle und Schnellzugriffe auf Selbsttest, Diagnose-Datei und Fehlerbericht.

### Tests
- Backend **638/638** auf HA 2026.11.1; HA 2026.10.4: **637/638** (bekannter `test_health_meldet_automatik_modus`). Frontend **106/106**, Build und Check grün.
- Live auf CT 999: Frostschutz 5,0 °C, Wetter- und Erweitert-Bereich geprüft.

## 1.1.1 – 2026-11-14

### Behoben
- **Update-Erkennung:** 1.1.1 löst 1.1.0 ab, damit die Beta **1.1.0b8** nicht mehr als neuere Version angezeigt wird. Inhaltlich entspricht 1.1.1 der stabilen 1.1.0.

## 1.1.0 – 2026-11-14

Erste stabile Vollversion der Einstellungen 2.0. Sie bündelt die Beta-Reihe **1.1.0b1–b8** und die Stabilisierungen aus **0.62.48b1–0.62.50b3**.

### Neu
- **Dashboard 2.0:** Räume als Startansicht, eigener Reiter „Energie & Lernen“ mit Zähler, Tarif, PV-Eigenverbrauch, Kostenschätzung, Aufheizrate, Nutzung und Lüftmustern.
- **Verschattung, Fußbodenheizung und Lernmodell 2.0:** Rollläden/Jalousien mit Sonnenprognose, breiteres Regelband und Vorlauf für Fußbodenheizung, gelernte Aufheiz-/Abkühlraten und solarer Zugewinn.
- **Stufenlose Ventilsteuerung und Klimaanlagen:** direkte Ventilöffnung, getrennte Kühlgrenze, Mindestlaufzeit/Mindestpause sowie COP-/Gaspreisvergleich beim Heizen mit der Klimaanlage.
- **Wärmeanforderung, dynamische Tarife und PV:** zentraler Sensor für Vorlauf und Heizlücke; dynamischer Tarif, günstiges Vorheizen und PV-Überschuss.
- **Energieabrechnung 2.0 und Auswertung:** Strom, Gas, Wärmepumpe und Fernwärme; Preise brutto/netto, MwSt., Abgaben und Prognose im Verlauf.
- **Räume direkt verwalten und Einrichtungsassistent:** Räume anlegen/löschen, geführter Assistent inkl. Raum-Modus, Messmodus und Geräteauswahl.
- **Handverstellung beenden:** „Zeitplan fortsetzen“ bzw. „Wunschtemperatur fortsetzen“ stellt den hinterlegten Wunsch wieder her – auch ohne Zeitplan.
- **SMTP über Home Assistant, Selbsttest, Raum-Vorlagen und Demo-Modus:** PDF-Versand über HA-SMTP, lesender Selbsttest, sichere Raumvorlagen und simulierte Demo-Ansicht.

### Behoben
- **Quelle hinzufügen:** Auswahl wird neben dem Knopf gesucht, Fokus gelöst; gilt auch für Melder, Lampe und Signal.
- **Zeitfenster:** Aufklappzustand bleibt beim Bearbeiten erhalten.
- **Karte nach dem Update:** Alle vorhandenen Lovelace-Ressourcen werden auf die aktuelle Karten-URL aktualisiert.
- **Einrichtungsassistent:** Keine virtuellen Raum-Thermostate oder belegten Geräte mehr in der Auswahl; „keine“ steht links, „Nur messen“ filtert belegte Fühler und zeigt den Fühlerschritt.

### Tests
- Backend **637/637** auf HA 2026.11.1; HA 2026.10.4: **636/637** (bekannter `test_health_meldet_automatik_modus`). Frontend **105/105**, Build und Check grün.
- Live auf CT 999: Diagnose `1.1.0`, HA `2026.11.1`, Python `3.14.2`; Assistentenablauf inkl. Anlegen und Löschen eines Messraums geprüft.

## 1.1.0b8 – 2026-11-14

### Behoben
- **Einrichtungsassistent – Optik:** „keine“ in den Mehrfachauswahlen steht nicht mehr am rechten Rand, sondern links beim Feld. Belegte Thermostate werden nicht mehr angeboten; der Haupt-Thermostat erscheint nicht doppelt in „Weitere Thermostate“.
- **Einrichtungsassistent – Nur messen:** Der Fühler-Schritt bleibt sichtbar, der Thermostat entfällt. Räume ohne freien Thermostat starten direkt im Messmodus.
- **Einrichtungsassistent – Geräteliste:** Von Raumklima erzeugte virtuelle Raum-Thermostate werden nicht mehr als auswählbare Geräte angeboten. Im Messmodus werden Fühler ausgeblendet, die bereits zu einem Messraum gehören.

### Tests
- Backend 637/637 auf HA 2026.11.1; HA 2026.10.4: 636/637 (bekannter `test_health_meldet_automatik_modus`). Frontend 105/105, Build und Check grün.

## 1.1.0b7 – 2026-11-14

### Behoben
- **Einrichtungsassistent speichert Raumantworten:** Wunschtemperatur, kurze/lange Absenkung, CO₂-Grenze, Präsenzauswertung und Verschattungsmodus werden beim Anlegen übernommen. Bei Fußbodenheizung wird diese aktiviert.

## 1.1.0b6 – 2026-11-14

### Behoben
- **Einrichtungsassistent für weitere Räume:** Im Raum-Modus werden PV und Energie/Tarif nicht mehr abgefragt. Der Assistent fragt nur noch die Raumdaten; die Wohnungs-/Energieeinstellungen bleiben unverändert.

## 1.1.0b5 – 2026-11-14

### Behoben
- **Einrichtungsassistent:** Weitere Thermostate, Fenster, Präsenzmelder und Rollläden werden jetzt über „Auswählen + Hinzufügen“ gepflegt – mit Chips und Entfernen-Knopf statt Mehrfach-Auswahlfeld.

## 1.1.0b4 – 2026-11-14

### Behoben
- **Einrichtungsassistent:** Weitere Thermostate lassen sich jetzt als Mehrfachauswahl anlegen; Fenster, Präsenzmelder und Rollläden waren bereits mehrfach wählbar.

## 1.1.0b3 – 2026-11-14

### Behoben
- **Einrichtungsassistent:** Der Assistent läuft jetzt als eigene Seite in der Einstellungs-Karte statt als Overlay. Er verschwindet nicht mehr sofort; zusätzlich gibt es einen „Assistent“-Knopf in der Raumliste.

## 1.1.0b2 – 2026-11-14

### Neu
- **Raumverwaltung:** Räume lassen sich direkt in der Einstellungs-Karte anlegen und löschen.
- **Einrichtungsassistent:** Geführter Assistent mit Ja/Nein-Zweigen durch Wohnung, Heizung, PV, Energie, Anwesenheit, Komfort, Lüften, Verschattung und Fußboden; für weitere Räume startet er im Raum-Modus.

## 1.1.0b1 – 2026-11-14

### Neu
- **Dashboard 2.0:** Das Dashboard beginnt mit der ursprünglichen Ansicht „Räume“. Energie und Lernen liegen in einem eigenen Reiter „Energie & Lernen“; die frühere Ansicht „Heute“ ist entfallen. Die Energiekarte zeigt Zähler, Tarif, Arbeits- und Grundpreis, PV-Eigenverbrauch sowie eine Euro-Schätzung für 7, 30 oder 90 Tage. Die Lernkarte zeigt je Raum Aufheizrate, prognostizierte +2 K, Nutzung, Lüftmuster und Schlafzeiten; dazu Präsenzprofil und Vorschlag.
- **Energie-WebSocket:** `raumklima/energy` liefert Zeitraum, Zähler, Quelle, Tarif und Kosten. `settings_summary()` liefert zusätzlich `usage`, `airing` und `airing_top` für die Lernkarte.
- **Verschattung:** Rollläden und Jalousien lassen sich je Raum auswählen und auf „Aus“, „Nur empfehlen“ oder „Automatisch“ stellen. Automatisch schließt bei erwarteter Sonne auf der eingestellten Fassade, sobald Raum- oder Außentemperatur den Grenzwert erreicht; nachts schließt oder öffnet sie je Einstellung. Handbedienung pausiert die Automatik für die eingestellte Zeit. Der Zustand steht in `settings_summary()` unter `shading`.
- **Fußbodenheizung:** Eigene Regelcharakteristik je Raum – breiteres Band, begrenzter Vorlauf, einstellbarer Takt und Vorlauf vor Zeitfenstern. Optionale Vor-/Rücklauffühler zeigen die Spreizung und warnen bei zu kleinem Durchfluss. Der Zustand steht in `settings_summary()` unter `floor`.
- **Lernmodell 2.0:** Je Raum werden jetzt auch Abkühlraten und der solare Zugewinn gelernt. Aus Aufheiz- und Abkühl-Episoden entsteht ein Wärmemodell; die Lernkarte zeigt Aufheizrate, Wärmeverlust und Sonne. Das Modell stoppt die Heizung etwas früher vor dem Ziel, um Überschwingen zu reduzieren. Der Zustand steht in `settings_summary()` unter `thermal`.
- **Stufenlose Ventilsteuerung:** Für Thermostate mit einstellbarer Ventilöffnung (z. B. SONOFF TRVZB) kann Raumklima das `number`-Stellglied direkt fahren: berechnete Öffnung statt nur Sollwert. Automatisch nutzt das Stellglied, wenn es gefunden wird; „Immer“ erzwingt es, „Aus“ bleibt beim Sollwert. Der Zustand steht in `settings_summary()` unter `valve`.
- **Klimaanlagen:** Kühlgrenze und Sollwert bleiben getrennt; die Klimaanlage bekommt eine Mindestlaufzeit und Mindestpause gegen häufiges Takten. Beide Werte sind je Raum einstellbar und stehen in `settings_summary()` unter `ac_min_on`/`ac_min_off`.
- **Wärmeanforderung an den Erzeuger:** Die Zentrale summiert die Heizlücke aller fordernden Räume und schlägt einen Vorlauf vor. Der neue Sensor `sensor.raumklima_allgemein_warmeanforderung` zeigt `heat`/`idle`; Attribute nennen Vorlauf, Heizlücke, fordernde Räume und deren Anzahl.
- **Dynamische Tarife und PV-Überschuss:** Der Tarif-Sensor kann als dynamisch markiert werden; die Energiekarte zeigt den aktuellen Preis und den PV-Überschuss. Ist Strom günstig, kann die Heizung bis zu 60 min vor einem Zeitfenster vorheizen. Die Kostenschätzung nutzt weiterhin den aktuellen Preis.
- **Energieabrechnung 2.0:** Dynamische Tarife werden aus dem Preisverlauf gemittelt; die Einstellungen zeigen den aktuellen Sensorwert und die Preisbasis (brutto/netto, MwSt., zusätzliche Abgaben). Die Energiekarte kennt jetzt auch „Heute“. Der Wetter-Reiter zeigt aktuelle Werte und Heizgrenzen; System & Diagnose zeigt Version, Entitäten und offene Hinweise.
- **Auswertung mit Vorhersage:** Der Verlauf summiert jetzt auch die vom Wärmemodell erwartete Temperatur und die Abweichung zum Ist-Wert. In CSV stehen `vorhersage_mittel_C` und `vorhersage_fehler_K`; so fallen offene Fenster oder zu schwache Heizkörper als unerwartet große Abweichung auf.
- **Räume direkt verwalten:** Räume lassen sich jetzt in der Einstellungs-Karte anlegen und löschen – ohne den Weg über HA-Einstellungen → Geräte & Integrationen.
- **Einrichtungsassistent:** Ein geführter Assistent fragt Wohnung, Heizung, PV, Energie, Anwesenheit, Komfort, Lüften, Verschattung und Fußboden ab – mit Ja/Nein-Zweigen und Zusammenfassung. Er legt Wohnung/Einstellungen und den Raum direkt an.
- **Handverstellung beenden:** Nach einer manuellen Temperaturänderung erscheint auf der großen Raumkarte ein Knopf. Mit Zeitplan heißt er „Zeitplan fortsetzen“, ohne Zeitplan „Wunschtemperatur fortsetzen“. Ein Klick beendet die Handverstellung sofort – auch dann, wenn gar kein Zeitplan angelegt ist.
- **Günstigere Wärmequelle:** Ist eine Klimaanlage als Wärmequelle konfiguriert, vergleicht Raumklima COP und Gaspreis. Nur wenn die Klimaanlage günstiger ist, übernimmt sie das Heizen; sonst bleibt der Heizkörper die Quelle. Die Werte stehen in `settings_summary()` unter `ac_heat_active`/`ac_heat_cheaper`.
- **SMTP über Home Assistant:** Der PDF-Bericht kann jetzt über eine Home-Assistant-SMTP-Entität (`smtp.send_message`) mit Anhang versendet werden. Die Mail-Zugangsdaten müssen dann nicht mehr in Raumklima liegen; der eigene Mail-Client bleibt als Fallback.
- **Testabdeckung:** Der Validierungs-Workflow misst jetzt die Python-Abdeckung und zeigt fehlende Zeilen im Lauf an.
- **Demo-Modus:** Die Dashboard-Strategie kann mit `demo: true` eine Demo-Ansicht mit drei simulierten Räumen aufbauen – ohne Hardware und ohne persönliche Daten. Die Demo-Karte erlaubt Temperatur ändern und Fenster umschalten; die Ansicht ist für Screenshots und zum Ausprobieren gedacht.

### Tests
- Backend 636/636 auf HA 2026.2.3; HA 2026.10.4: 635/636 (bekannter `test_health_meldet_automatik_modus`). Frontend 100/100, Build und Check grün.

## 1.0.0b1 – 2026-11-14

Gerüst-Release der Einstellungen 2.0: Bereiche, Raum-Unterseiten, Vererbung, Suche, Deep-Links, Raum-Vorlagen, Schnell-Override, Selbsttest, Wärmebilanz, Kühlen, Energie/Tarife/PV, Präsenzstatus und Assist/Boost.

### Neu
- **Raum-Unterseiten:** Die Raumseite ist in Übersicht, Regelung, Zeitplan, Fenster & Lüften, Präsenz, Heizquellen, Schimmel, Geräte & Sensoren, Meldungen sowie Lernen & Verlauf gegliedert. Die Leiste bleibt auf Mobil horizontal scrollbar.
- **Raum-Übersicht:** Status, Ist/Soll, Zeitfenster, Heizquellen, offene Fenster, Abweichungen und Schnellzugriffe auf einer Seite.
- **Raumliste:** Status, Warnungen und die Anzahl vom Standard abweichender Einstellungen sind direkt sichtbar.
- Ungespeicherte Werte überleben den Wechsel zwischen Unterseiten.
- **Herkunft je Einstellung:** Die Karte zeigt „Standard“, „Raum“ oder „Gerät“; das Backend liefert dafür `sources` in `settings_summary()`.
- **Für alle Räume übernehmen:** Sichere Werte (Temperaturen, Fensterzeiten, Vorheizen, Schimmel, Präsenz, Technik) lassen sich nach Rückfrage auf die anderen Räume derselben Wohnung kopieren; Entitäten und Zeitpläne bleiben unberührt.
- **Reset vollständig:** „Auf Standard zurücksetzen“ setzt jetzt auch Werte außerhalb von `DEFAULTS` zurück (`mold_cap`, `wall`, `co2_limit`, `notify_cap`, `trv_interval`); Struktur und Geräte bleiben erhalten.
- **Globale Suche:** Einstellungen aus allen Bereichen und dem aktuellen Raum werden durchsucht, auch in zugeklappten Abschnitten; Raum-Begriffe finden alle Räume und springen in die passende Unterseite. Treffer bleiben beim Tippen im Feld.
- **Deep-Links:** Checkliste, „Warum?“ und Raum-Meldungen springen direkt in den passenden Bereich oder die Raum-Unterseite; Meldungen sind per Tastatur erreichbar.
- **Fokus & ARIA:** sichtbare Fokus-Ringe und ein `aria-label` für die Suche.
- **Raum kopieren:** Ein Raum kann als Vorlage auf einen anderen Raum derselben Wohnung kopiert werden – nur sichere Werte, ohne Entitäten, Zeitpläne oder Raumzuordnung.
- **Raum-Vorlagen:** Benannte Vorlagen aus sicheren Raumwerten speichern, auf andere Räume anwenden und löschen (pro Wohnung gespeichert).
- **Schnell-Override:** 2/4/8 Stunden, Party und Pause in der Raum-Übersicht; „Pause“ beendet den Boost, die Restzeit wird angezeigt.
- **Selbsttest:** prüft Wohnung, Räume, Thermostate, Temperaturfühler, erreichbare Entitäten und Zeitfenster – rein lesend, Ergebnis als Dialog. Das Support-Paket bleibt der Diagnose-Export.
- **Wärmebilanz:** Die Raum-Übersicht zeigt Ist/Soll, Ventilstellung, Aufheizrate, prognostizierte Aufheizzeit für +2 K und Außentemperatur – read-only, keine neue Regel.
- **Assist/Boost:** Das Sprachwerkzeug `raumklima_boost_room` setzt einen Boost für 5–480 Minuten; `0` beendet ihn.
- **Kühlen/Klima 2.0:** Optionaler Kühlmodus pro Raum: oberhalb der Kühlgrenze schaltet Raumklima die Heizthermostate aus und die AC-Quelle in den Kühlmodus; ohne AC-Quelle inaktiv.
- **Energie, Tarife, PV:** Zähler, Tarif, PV-Ertrag, Grundpreis und Arbeitspreis im Bereich „Heizung & Energie“ auswählbar. Neu: Gas (m³ → kWh), Wärmepumpe (Stromzähler, optionaler Wärmezähler/JAZ), Fernwärme, Tarif-Sensoren in ct/kWh, €/kWh oder €/m³ sowie optionaler PV-Eigenverbrauch. Die Euro-Schätzung im PDF-Bericht nutzt jetzt den Zähler; die Jahresabrechnung hat Vorrang und bleibt der einfache Weg für Mietwohnungen.
- **Präsenz 2.0:** Die Raum-Übersicht zeigt den Präsenzstatus (belegt/leer/abgesenkt/unbekannt) aus Meldern und Lampen. Die Kopfzeile zeigt außerdem jede Person einzeln mit ihrem aktuellen Ort (Zuhause, Zone oder „unterwegs“).

## 0.62.50b3 – 2026-11-14

### Behoben
- **Handverstellung: Wunschtemperatur aus den Einstellungen:** „Wunschtemperatur fortsetzen“ stellt jetzt den in den Einstellungen hinterlegten Wunsch wieder her, nicht den vorherigen Ist-Zielwert (z. B. einen Absenkungswert).

## 0.62.50b2 – 2026-11-14

### Behoben
- **Handverstellung stellt den vorherigen Wunsch wieder her:** „Wunschtemperatur fortsetzen“ setzt jetzt den Zielwert vor der Handänderung zurück, nicht nur den Override. Damit landet ein Raum nach dem Test wieder bei 18 °C statt bei 19,5 °C.

## 0.62.50b1 – 2026-11-14

### Behoben
- **Handverstellung ohne Zeitplan:** Der Knopf „Wunschtemperatur fortsetzen“ erscheint jetzt auch in Räumen ohne Zeitplan. Zuvor wurde der Override nur bei aktivem Zeitfenster oder Abwesenheit gesetzt; `override_until` blieb sonst leer.

## 0.62.49b1 – 2026-11-14

### Neu
- **Handverstellung beenden:** Nach einer manuellen Temperaturänderung erscheint auf der großen Raumkarte ein Knopf. Mit Zeitplan heißt er „Zeitplan fortsetzen“, ohne Zeitplan „Wunschtemperatur fortsetzen“. Ein Klick beendet die Handverstellung sofort – auch ohne Zeitplan.

## 0.62.48b1 – 2026-11-13

### Behoben
- **„Quelle hinzufügen“ reagierte nicht:** Die Auswahl wird jetzt direkt neben dem Knopf gesucht (nicht über eine ID im Schatten-DOM) und der Fokus wird gelöst, damit die Karte sofort neu zeichnet. Gilt auch für **Melder, Lampe und Signal hinzufügen**; ohne Auswahl erscheint ein Hinweis.
- **Zeitfenster klappten beim Bearbeiten zu:** Der Aufklappzustand der Zeitfenster bleibt jetzt über das Neuzeichnen erhalten.
- **Alte Karte nach dem Update:** Alle vorhandenen Lovelace-Ressourcen werden auf die aktuelle Karten-URL aktualisiert. Eine stehen gebliebene alte URL konnte dazu führen, dass der Browser weiterhin die alte Karte lud.

## 0.62.47 – 2026-11-13

Stabile Version (Ausnahme: direkt nach der Beta 0.62.47b1, ohne Release Candidate).

### Behoben
- **„Quelle hinzufügen“ reagierte nicht:** Der Knopf suchte das Auswahlfeld mit `document.getElementById` außerhalb des Karten-Schatten-DOMs. Jetzt wird es über `this.shadowRoot` gefunden und die Quelle angelegt.

## 0.62.47b1 – 2026-11-13

### Behoben
- **„Quelle hinzufügen“ reagierte nicht:** Der Knopf suchte das Auswahlfeld mit `document.getElementById` außerhalb des Karten-Schatten-DOMs. Jetzt wird es über `this.shadowRoot` gefunden und die Quelle angelegt.

## 0.62.46 – 2026-11-13

Stabile Version. Fasst die Beta-Reihe seit 0.62.31 und die Release Candidates 0.62.46rc1–rc10 zusammen.

### Neu (Auswahl)
- **Heizquellen je Raum** (Thermostat/Klimaanlage), Auswahl je Zeitfenster, Boost-Ziel, bis zu 30 Zeitfenster
- **Anwesenheits-Temperatur** mit Wartezeit, Nachtabsenkung, Nachtruhe über Entität, Homeoffice über Kalender/Entität
- **Kalender:** aktuelle und kommende Termine in Übersicht und Einstellungen; Homeoffice erkennt überlappende/ganztägige Termine
- **Einstellungen aufgeräumt**, Zeitplan einklappbar, 15-Minuten-Auswahl
- **Warum-Seite**, gelernte Belegung, Lampen als Anwesenheit, Batterie-Prognose

Details: Einträge 0.62.31–0.62.46rc10.

## 0.62.46rc10 – 2026-11-13

### Neu
- **Kalender in der Karte:** In der Übersicht erscheint eine Zeile mit dem aktuellen und dem nächsten Termin; in *Einstellungen → Anwesenheit & Absenkung* die Liste „Kalender – jetzt“ und „Kalender – als Nächstes“ (die nächsten 5 Termine) inkl. Markierung Homeoffice/Urlaub/kein Einfluss.
- Backend: `calendar.get_events` jetzt 7 Tage; `calendar.upcoming` in Diagnose und WebSocket.

## 0.62.46rc9 – 2026-11-13

### Behoben
- **Homeoffice bei überlappenden Terminen:** Raumklima fragt jetzt per `calendar.get_events` alle laufenden Termine im Zeitfenster ab und prüft jeden Text – nicht mehr nur die eine `message` der Kalender-Entität. Damit zählt „Büro“ auch, wenn gleichzeitig „Test HA“ läuft oder der Termin ganztägig ist.
- **Diagnose:** Der Kalenderblock zeigt die erkannten laufenden Termine (`events`) und den Abrufzeitpunkt (`fetched`).
- Kalenderänderungen verwerfen den 60-Sekunden-Cache und lesen sofort neu.

## 0.62.46rc8 – 2026-11-12

### Verbessert
- **Zeitplan einklappen:** Ab 4 Zeitfenstern werden die Fenster in einem aufklappbaren Block „Zeitfenster (N)“ zusammengefasst – die Einstellungen darunter sind wieder ohne Endlos-Scrollen erreichbar.
- **Homeoffice-Fenster in 15-Minuten-Schritten:** Von/Bis lassen sich jetzt in 15-Minuten-Schritten wählen (00:00–23:45) statt nur in vollen Stunden.

## 0.62.46rc7 – 2026-11-12

### Behoben
- **Homeoffice-Termin in einem anderen Kalender / freier Termin:** Raumklima prüft jetzt neben dem eingestellten Kalender auch die übrigen Kalender auf einen laufenden Termin mit den Homeoffice-/Urlaubswörtern. Ein freier/ganztägiger Termin im eingestellten Kalender zählt ebenfalls, auch wenn Home Assistant ihn als `off` meldet.
- **Diagnose:** Der Kalenderblock zeigt jetzt Rohzustand (`state`, `message`), die Quelle (`source`) und den eingestellten Kalender – damit ist sichtbar, welcher Kalender den Termin liefert.

## 0.62.46rc6 – 2026-11-12

### Neu
- **Homeoffice auf der Übersicht:** Oben in der Karte erscheint ein Chip „Homeoffice“, sobald der Modus aktiv ist (Schalter oder Kalender). Tippen öffnet den Schalter.

## 0.62.46rc5 – 2026-11-12

### Behoben
- **Tado: Wochenplan des Geräts wurde zur Wunschtemperatur.** Tado führt eine von Raumklima gesetzte
  Temperatur als „manuelle Einstellung“; läuft sie ab (z. B. „bis zum nächsten Zeitblock“), springt Tado
  auf HVAC „auto“ und den Wert aus seinem eigenen Plan. Raumklima hielt das für „Am Thermostat gedreht“
  und übernahm z. B. 17,1 °C als neuen Wunsch. Jetzt: Steht ein Thermostat mit „heat“-Modus auf „auto“
  (eigener Wochenplan), wird nichts übernommen, sondern zurückgestellt – Protokoll: „Thermostat folgt
  seinem eigenen Zeitplan (…) – zurückgestellt“. Wer am Tado dreht, bleibt ein Handeingriff.
- **„Thermostat arbeitet nach eigenem Zeitplan“ bei Tado falsch gemeldet:** Die Tado-Presets
  „home/away/auto“ sind die Anwesenheitssteuerung, kein Zeitplan. Gemeldet wird bei Tado nur noch HVAC „auto“.

## 0.62.46rc4 – 2026-11-12

### Verbessert
- **Zeitfenster: Uhrzeit per Zeitwähler.** Antippen von „von“/„bis“ (Zeitplan und Lüftfenster) öffnet das
  Stunden- und Viertelstunden-Rad wie bei den übrigen Uhrzeiten; Zahlen im Rad lassen sich auch antippen.
  Genaue Minuten (z. B. 06:50) unten im Feld eintippen.

### Behoben
- **Zeitwähler-Räder:** ließen sich nur bis 21 Uhr bzw. :15 drehen (Polster zählte zur Höhe). Eine von Hand
  eingetippte Uhrzeit wie 22:50 wurde beim Nachführen der Räder auf 22:45 gerundet.

## 0.62.46rc3 – 2026-11-12

### Behoben
- **Zeitplan: das 7. Zeitfenster verschwand wieder.** Die Karte lässt seit 0.62.44b1 mehr als 6 Fenster zu,
  die Integration nahm beim Sichern aber weiter nur 6 an – das 7. wurde abgelehnt und beim Neuladen
  verworfen. Jetzt bis zu 30 Fenster je Raum; ein Test prüft, dass Karte und Integration zusammenpassen.

## 0.62.46rc2 – 2026-11-12

Zweiter Release Candidate: drei neue Funktionen rund um Anwesenheit und Diagnose, dazu ein großer
Umbau im Inneren (gleiches Verhalten, kleinere Dateien).

### Neu
- **„Warum heizt der Raum (nicht)?“** – neuer erster Reiter unter *Raum → Lernen*. Oben das Ergebnis,
  darunter alle Voraussetzungen mit ✓/! (Heizsaison, Thermostat an, Fenster, erreichbar, Befehle bestätigt,
  Raumfühler, Ventil) und jede Regel in ihrer Rangfolge: bestimmt das Ziel / würde greifen, aber nachrangig /
  greift nicht. Fragt nur ab, ändert nichts.
- **Vorwärmen nach gelernten Belegungszeiten:** War ein Raum an 3 der letzten 4 gleichen Wochentage zur
  selben Zeit belegt, wärmt Raumklima vorher auf die Anwesenheits-Temperatur – so früh wie die gelernte
  Aufheizzeit es braucht. Kommt 30 min nach dem üblichen Beginn niemand, gilt wieder der Wert von vorher.
  Schalter *Belegungszeiten lernen* (Standard an) zeigt, was gelernt ist. Gewohnheiten älter als 4 Wochen
  fallen heraus.
- **Lampen als Anwesenheit:** Unter *Anwesenheit → Weitere Einstellungen* Lampen eintragen – eingeschaltet
  heißt „jemand im Raum“ (2 min Nachlauf). Für Räume ohne mmWave-Melder; zählt nie für „jemand zu Hause“.
- **Batterie-Prognose:** Unter *Geräte* je Batterie „hält noch ~N Tage“, geschätzt aus dem Verlauf (ab
  7 Tagen). Gesundheitscheck meldet unter 30 Tagen. Dazu Funkbefehle pro Tag und eine Warnung ab 150/Tag.

### Intern
- `controller.py` von 2277 auf 1129 Zeilen: Regelkette (`room_plan.py`), Schimmelschutz
  (`room_mold.py`), Senden ans Gerät (`room_apply.py`, `_apply` in drei Schritte geteilt), Einstellungen
  (`room_settings.py`), Speichern/Laden (`room_store.py`, symmetrisch mit Test), Funk/Batterie
  (`room_radio.py`); Konstanten und `PLAN_RULES` in `room_const.py`. Ventilsuche als Tabelle in
  `valve_finder.py`.
- `websocket_api.py` aufgeteilt in `ws_hub.py`, `ws_room.py`, `ws_report.py`, `ws_common.py`.
  Zahl-Grenzen nur noch in `fields.py`; `frontend/src/fields.js` wird daraus erzeugt (Test prüft es).
- PDF-Bericht: jede Seite eine eigene Funktion.
- Einstellungen-Karte: `settings.js` in `settings/*.js` geteilt, CSS in `styles.js`; alle Klicks über einen
  zentralen Verteiler statt hunderter einzelner Listener.

## 0.62.46rc1 – 2026-11-12

Release Candidate: fasst die Beta-Reihe seit 0.62.31 zusammen (Heizquellen, Einstellungen aufgeräumt,
Regelkette, siehe die Einträge darunter). Wenn hier nichts mehr auftaucht, wird daraus die stabile Version.

### Anwesenheits-Temperatur überarbeitet
- **So wie man es erwartet:** Melder im Raum, *Bei Anwesenheit* z. B. 21 °C. Ist der Raum **5 min belegt**
  („… wenn belegt seit“, 0–30 min), wird auf 21 °C geheizt; nach **5 min ohne Belegung** („… zurück nach“,
  neu) gilt wieder die Temperatur von vorher – Wunsch, Zeitplan oder Absenkung. Kurz rausgehen unterbricht
  nicht, und die Wartezeit beginnt danach nicht von vorn. Vorher hing das Ende an der festen Nachlaufzeit
  für „Raum leer“ (3 min mmWave, 20 min PIR).
- **Nur mmWave-Melder zählen** – ein Bewegungsmelder (PIR) sieht auch Haustiere. Einschaltbar unter
  *Weitere Einstellungen → … auch Bewegungsmelder*.
- **„Leeren Raum absenken → Automatisch“ ist mit Anwesenheits-Temperatur aus.** Vorher senkte es nach dem
  Verlassen zusätzlich 1,5 °C unter den Wunsch – statt zum Wert von vorher zurückzukehren. *Ja* geht weiter.
- **Einstellungen:** *Einschalten*-Knopf (Wunsch + 2 °C) statt eines Steppers ab 0 °C, *aus*-Knopf daneben.
  Oben steht, was gerade gilt („jemand da seit 3 min – ab 5 min 21 °C“, „heizt auf 21 °C“). Warnung, wenn
  der Wert nicht über dem Wunsch liegt (dann ändert sich nichts) oder nur PIR-Melder eingetragen sind.
- Wartezeit-Standard ist jetzt **5 min** (vorher 0) für Räume, in denen sie nie eingestellt wurde.

### Behoben
- **„Heizt“, obwohl das Ventil auf 0 % steht** (Bosch über die SHC-Zentrale, Issue #34): Meldet das Gerät
  Heizen, die Ventilstellung aber unter 5 %, gilt der Raum jetzt als „im Leerlauf“.
- **Protokoll:** Für Anwesenheit, Zeitplan, Vorheizen, Boost, Homeoffice, Überwachung und Gerät-Auto stand
  als Grund nur das interne Wort (z. B. „presence“). Jetzt ein lesbarer Satz; ein Test prüft, dass jeder
  Grund einen hat.

### Intern
- Release-Ablauf: Versionen mit **rcN** erscheinen als Vorabversion **mit** Handbuch-PDFs (Betas ohne).
  Vorher wäre ein RC als stabile Version veröffentlicht worden.

## 0.62.45b1 – 2026-11-12

### Einstellungen aufgeräumt
- **Selten Gebrauchtes ist eingeklappt.** Jede Gruppe zeigt die Zeilen für den Alltag; der Rest steckt unter
  **„Weitere Einstellungen“** (mit Anzahl). Der Aufklapper öffnet sich von selbst, sobald darin ein Wert vom
  Standard abweicht (ein Punkt markiert ihn) – nichts Geändertes bleibt versteckt. Die **Suche** klappt Treffer
  auf, und **„Profi-Ansicht“** oben rechts zeigt dauerhaft alles (je Browser gemerkt).
- **Neu sortiert:** eigene Gruppen **Nacht & Ruhezeit** (Ruhezeit, Nachtlüften, Schlafenszeiten – vorher auf
  „Benachrichtigungen“ und „Anwesenheit“ verteilt), **Berichte** (PDF, E-Mail, Heizkosten) und je Raum
  **Schimmelschutz** (Stufe, Deckel, Bauart – lag unter „Fenster“ und „Temperatur“). Bauart und Wetterquelle
  stehen bei der Wohnung, die CO₂-Grenze bei „Lüften & Feuchte“, Heizquellen bei „Heizung“. Die Leiste hat
  dafür die Punkte **Nacht** und **Berichte**; „Erweitert“ als Sammelbecken entfällt.
- Im Zeitplan stehen die Zeitfenster oben, darunter der Boost.

### Behoben
- **„Höchstens anheben um“ (Schimmelschutz-Deckel) sprang bei jedem Tipp auf 0,5 K** – Schrittweite, Minimum
  und Maximum waren vertauscht.
- **„Vorheizen“ steckte im Kleingedruckten der Zeile „Aufheizen“** (seit 0.62.31); der Hinweis zur gelernten
  Aufheizrate fehlte ganz.
- **Vorheizen mit „Zeitplan von“:** Räume, die den Zeitplan eines anderen Raums nutzen, wurden nicht
  vorgeheizt – das Vorheizen sah nur in den eigenen (leeren) Zeitplan.
- **Schimmelschutz-Stundenbudget:** Messlücken bei offenem Fenster wurden auf die übrigen Werte verteilt; nach
  einer Nacht mit offenem Fenster zählte jede feuchte Stunde etwa 1,5-fach.
- **„Bei Anwesenheit“** zeigte halbe Grade gerundet an (21,5 °C als 22 °C).
- Schreibfehler „Nachtabsendung“ → **„Nachtabsenkung“** überall.
- Die Anzeige (Status, Heizt/Aus, Diagnose) verändert keinen Zustand mehr – ein abgelaufener Boost wird nur
  noch von der Regelung selbst aufgeräumt.

### Intern
- **Regelkette zerlegt:** statt einer Funktion mit 36 Verzweigungen 16 benannte Regeln; die Rangfolge steht als
  Liste `PLAN_RULES` im Code. Verhalten unverändert.
- **Zahl-Einstellungen an einer Stelle** (`frontend/src/fields.js`): Einheit, Schrittweite und Grenzen; ein
  Test prüft sie gegen die Grenzen des Backends.

## 0.62.44b1 – 2026-11-12

- **Heizquellen je Raum**: Thermostate und Klimaanlagen als Quellen mit Name, Typ, festem Offset, Auslöser-Entität und „unangetastet“. Die Auswahl steht unter *Raum → Heizquellen*.
- **Quellen je Zeitfenster**: Im Zeitplan lässt sich pro Fenster wählen, welche Quellen laufen; nicht gewählte werden ausgeschaltet. „Unangetastet“ bleibt ganz in Ruhe.
- **Boost-Ziel**: „Boost für“ = im Zeitplan gewählt / alle Quellen / nur die priorisierte.
- **Klimaanlagen**: an/aus + Sollwert (Kühlen folgt später).
- **Zeitplan**: mehr als 6 Zeitfenster pro Raum möglich.

## 0.62.43b1 – 2026-11-12

- **Anwesenheits-Temperatur in die Anwesenheits-Gruppe verschoben**: „Bei Anwesenheit“ und „… erst nach“ stehen jetzt unter *Raum → Präsenzmelder* statt unter *Temperatur*. Keine Verhaltensänderung.

## 0.62.42b1 – 2026-11-12

- **Anwesenheits-Temperatur mit Wartezeit**: In *Einstellungen → Raum → Temperatur* gibt es neben „Bei Anwesenheit“ jetzt „… erst nach“ (0–120 min). Der Melder muss so lange jemanden sehen, bevor die Anwesenheits-Temperatur gilt; 0 = sofort. Fällt der Melder länger als der Nachlauf aus, beginnt die Zeit neu.

## 0.62.41b1 – 2026-11-12

- **Telegram in der Ruhezeit**: Meldungen kamen nachts nur aufs iPhone, nicht nach Telegram (Issue #45). Ursache: Telegram ist seit HA 2026.11 eine notify-Entität; der Aufruf `send_message` darf dort kein `data` enthalten. Raumklima schickt `data` (Push-Optionen) jetzt nur noch an Dienste (Companion App), nicht mehr an Entitäten.
- Sende-Fehler erscheinen zusätzlich im Raumklima-Protokoll statt nur im HA-Log.

## 0.62.40b1 – 2026-11-12

- Internes Übergabedokument wieder aus dem Repository entfernt — es gehört nicht in die Öffentlichkeit. Keine Verhaltensänderung an der Integration.

## 0.62.39b1 – 2026-11-12

- **Übergabedokument** `docs/HANDOFF.md`: Projektaufbau, Zugänge (Repo, Produktiv-HA per REST/WebSocket, HA-Gast, Test-Container, Vault), Arbeitsweise, Versionsschema und die wiederkehrenden Fallen — damit auch ein anderer Agent ohne Vorwissen weiterarbeiten kann. Keine Verhaltensänderung.

## 0.62.38b1 – 2026-11-12

- **Arbeitsplätze als Zonen** (Einstellungen → Anwesenheit): Zonen eintragen, in denen gearbeitet wird — wer dort länger als X Minuten ist (Standard 5), gilt **sofort** als weg: keine 30-Minuten-Wartezeit, kein Vorheizen. Gedacht für kurze Arbeitswege (2 km), bei denen die Ortung sonst „kommt gleich zurück“ annimmt.
- **Warnung im Einrichtungsdialog**: Nur Geräte zuordnen, die das Haus wirklich verlassen. Ein Mac mini, iPad oder Fernseher, der zu Hause steht, meldet dauerhaft „home“ — die Person gilt dann nie als abwesend.
- **Neuer Befund „Bewohner ohne Entität“**: Ist eine eingetragene Person umbenannt oder gelöscht, meldet die Integration das jetzt (statt still die Anwesenheit zu verlieren).
- **Schlaf-Erkennung** protokolliert dieselbe Nacht nicht mehr jede Minute neu: Im Zwischenfenster zwischen Bett- und Aufsteh-Zeit (03:30–04:30) wurde „Schlafenszeit erkannt“ bei jedem Tick wiederholt.

## 0.62.37b1 – 2026-11-11

- **Dritter Modus „Automatik“** an der Raum-Entität: Heat / Auto / Aus. „Auto“ heißt: Raumklima pausiert für diesen Raum und das Thermostat fährt sein eigenes Wochenprogramm (Preset `auto`/`schedule` wird gesetzt) — es wird kein Sollwert mehr geschrieben. Zurück auf „Heat“ übernimmt Raumklima wieder, ohne Neustart.
- Die Warnung „Thermostat arbeitet nach eigenem Zeitplan“ und „Sollwert nicht bestätigt“ entfallen, solange die Automatik bewusst gewählt ist.
- Der Zustand bleibt über einen Neustart erhalten; im Protokoll steht „Automatik am Gerät“ bzw. „Automatik beendet“.

## 0.62.36b1 – 2026-11-11

- **Homeoffice-Wort frei wählbar**: Der Kalender braucht nicht „Homeoffice“ — die Wortliste in den Einstellungen („… Homeoffice / zu Hause“) ist frei editierbar, Komma-getrennt. Bisher hieß die Zeile nur „jemand bleibt zu Hause“, was nicht verriet, dass sie das Homeoffice steuert.

## 0.62.35b1 – 2026-11-11

- **Namen raus**: Changelog, Handbuch und Beispiele arbeiten ohne Personennamen — „Person A/B“, „Haus A“, „Wohnung A/B“. Auch Tests und Kommentare im Code sind neutral. Keine Verhaltensänderung.

## 0.62.34b1 – 2026-11-11

- **Nachtruhe über Entität**: Ein vorhandener HA-Schalter (`input_boolean`, `switch`, `binary_sensor`) schaltet die Nachtruhe mit — an = Absenkung gilt, aus = normaler Zeitplan. Der eingebaute Schalter bleibt zusätzlich nutzbar, es ist keine Automation mehr nötig.
- **Homeoffice über Entität**: derselbe Weg für Homeoffice. Gilt wie der eingebaute Schalter, also ohne Anwesenheitsprüfung — gedacht für Wandtaster oder eine Dashboard-Kachel.
- **Bei Anwesenheit** (je Raum): Temperatur, auf die der Raum geht, solange ein Präsenzmelder jemanden im Raum sieht — z. B. Arbeitszimmer 19 °C, sobald jemand im Raum ist 21 °C. 0 °C = aus; danach gilt wieder Zeitplan bzw. Absenkung. Verschwindet die Meldung, läuft nach der normalen Haltezeit wieder der Plan.

## 0.62.33b1 – 2026-11-11

- **Homeoffice aus dem Kalender nur bei Anwesenheit**: Ein Termin allein schaltet nicht mehr, wenn niemand zu Hause ist — man kann im Büro sitzen und den Termin trotzdem im Kalender haben. Geprüft wird Ortung (Bewohner) und Präsenzmelder.
- **Abschaltbar**: „Homeoffice nur wenn jemand da“ in den Einstellungen. Aus = der Kalender entscheidet allein.
- **Der Schalter bleibt ohne Prüfung**: Wer „Homeoffice“ drückt, sitzt davor — spontan einschalten funktioniert weiterhin sofort.

## 0.62.32b1 – 2026-11-11

- **Homeoffice** (Issue #10): Schalter plus Zeitfenster. Im Fenster (Standard 08:00–17:00) heizen die gewählten Räume auf Wunschtemperatur, der Zeitplan ist so lange ausgesetzt — danach läuft er unverändert weiter. Ein Kalendertermin mit „Homeoffice“ schaltet dasselbe automatisch, ohne dass jemand drückt.
- **Raumauswahl**: ohne Auswahl gilt Homeoffice für alle Räume mit Thermostat, sonst nur für die gewählten (analog „Gäste gelten für“).
- **Vorheizen** ist nicht mehr nötig, solange Homeoffice läuft — der Raum ist ja schon warm; der Plan greift erst nach dem Fenster wieder.

## 0.62.31 – 2026-11-10

Sammel-Release der Beta-Reihe 0.62.23b1–0.62.30b1.

### Regelung und Geräte

- **Bosch** (BTH-RM/RA): `operating_mode` wird beim ersten Zustandsupdate auf `manual` gesetzt, damit das Gerät externe Sollwerte nicht ignoriert.
- **Livisi**: `verify_delay` auf 60 s — die Geräte bestätigen Sollwerte verzögert, Aufträge hingen sonst als „nicht bestätigt".
- **Handeingriff erst nach Standzeit**: Ein am Thermostat verstellter Sollwert gilt erst nach 45 s unveränderter Meldung. Tuya-Geräte zählen zum Tageswechsel ihre Sollwerte durch (drei Werte in vier Sekunden) — das löste bisher jede Nacht drei Funkbefehle je Raum aus.
- **Überwachungsräume** melden keine „Heizung pausiert/läuft weiter" mehr, wenn sie kein Thermostat haben.

### Bedienung

- **Nachtabsendung je Raum**: Automatisch (Schlafzimmer und selten genutzte Räume), Immer oder Nie.
- **Schalter „Nachtruhe"** und **Auswahl des Absenkwerts** (kurz weg / länger weg / Frostschutz) — für wechselnde Schlafenszeiten, unabhängig von der Uhrzeit.
- **Boost-Fenster**: Der Boost-Knopf öffnet einen Zeitstrahl mit 15/30/60/120 Minuten, „bis zum nächsten Zeitfenster" oder „ohne Limit"; auf der Karte steht „bis HH:MM" bzw. „∞".
- **Vorheizen steuerbar**: Automatisch, Frühestens ab Uhrzeit, Höchstens X Minuten vor dem Zeitfenster oder Erst zum Zeitplan (dann ist der Raum zum Start noch kalt).
- **Problem-Indikator** trägt den Befund im Namen („Problem: Batterie schwach", bei mehreren „… +1").
- Raum-Dialog: rohe Schlüssel (`wall`, `co2_limit`, …) durch Klartext ersetzt.

### Anwesenheit

- **Urlaub automatisch erkennen**: alle Bewohner weiter als X km (0 = aus) und länger als Y Stunden unterwegs → Frostschutz. Ein Tagesausflug löst nicht aus; ein zu Hause vergessenes Handy verhindert die Erkennung bewusst.
- **Raum gilt für Personen**: Ist keine der zugeordneten Personen zu Hause, wird der Raum abgesenkt — für Kinder- und Gästezimmer.

## 0.62.30b1 – 2026-11-10

- **Handeingriff erst nach Standzeit:** Ein am Thermostat verstellter Sollwert wird erst übernommen, wenn er 45 s unverändert steht. Tuya-Geräte zählen zum Tageswechsel (kurz nach 00:05) ihre Sollwerte durch — Wunsch −0,5 → Wunsch +0,5 → Wunsch in vier Sekunden. Bisher wurden alle drei als „Am Thermostat gedreht" übernommen, mit drei Funkbefehlen je Raum und Nacht; jetzt bleibt das Ziel unberührt.
- Solange ein Kandidat wartet, schreibt die Regelung nichts ans Gerät, damit der Handeingriff nicht vom alten Ziel überschrieben wird.

## 0.62.29b1 – 2026-11-10

- **Problem-Indikator trägt den Befund** (Issue #42): Der Sensor heißt jetzt wie der wichtigste offene Befund, z. B. „Problem: Batterie schwach" (bei mehreren „… +1"). In der Geräteliste ist damit sofort sichtbar, was anliegt; die vollständige Liste bleibt als Attribut.
- **Raum-Dialog beschriftet**: Im Optionsdialog eines Raums standen rohe Schlüssel (`wall`, `co2_limit`, `notify_cap`, `trv_interval`). Jetzt mit Klartext und Kurzerklärung in allen drei Sprachen.

## 0.62.28b1 – 2026-11-10

- **Boost-Fenster statt Ein-Klick-Zeit:** Der vorhandene Boost-Knopf öffnet jetzt ein Fenster mit Zeitstrahl und Auswahl — 15/30/60/120 Minuten, **bis zum nächsten Zeitfenster** oder **ohne Limit** (läuft bis „Beenden"). Auf der Karte steht bei aktivem Boost die Uhrzeit bzw. „∞".
- **Urlaub automatisch erkennen:** Sind alle Bewohner weiter als die eingestellte Entfernung entfernt (Standard 0 = aus) und das länger als die eingestellte Dauer (Standard 12 h), gilt Urlaub — Frostschutz statt Heizbetrieb. Ein Tagesausflug löst nicht aus, ein zu Hause vergessenes Handy verhindert die Erkennung bewusst.
- **Raum gilt für Personen:** Je Raum lassen sich Personen auswählen. Ist keine von ihnen zu Hause, wird der Raum abgesenkt, auch wenn andere Bewohner da sind — gedacht für Kinder- und Gästezimmer.

## 0.62.27b1 – 2026-11-10

- **Nachtabsendung je Raum** (Issue #43): neue Raum-Option „Nachtabsendung" mit *Automatisch* (wie bisher nur Schlafzimmer und selten genutzte Räume), *Immer* (auch Wohnräume) und *Nie*. Damit lässt sich jeder Raum einzeln in die Ruhezeit-Absenkung aufnehmen oder davon ausnehmen.
- **Schalter „Nachtruhe"** für die Zentrale: senkt die Heizung unabhängig von der Uhrzeit ab — für wechselnde Schlafenszeiten aus einer Automation oder von der Karte aus. Der Schalter schaltet bewusst keine Benachrichtigungen stumm.
- **Absenkwert wählbar**: neue Auswahl-Entität „Nachtabsendung" (kurz weg / länger weg / Frostschutz), gilt für Ruhezeit und Nachtruhe-Schalter.

## 0.62.26b1 – 2026-11-09

- **Überwachungsraum meldet keine Heizpause mehr.** Räume ohne Thermostat (z. B. Küche) protokollierten bei offenem Fenster „Heizung pausiert“ / „Heizung läuft weiter“, obwohl es nichts zu regeln gibt. Fenster auf/zu bleibt im Protokoll.
- **Handeingriff-Schutz verengt:** Im Nachlauf eines eigenen Schreibbefehls werden nur reine Sollwert-Meldungen ignoriert. Aus- und Preset-Wechsel am Gerät gelten weiterhin als Handeingriff (behebt drei Testfehler aus 0.62.23b1).

## 0.62.25b1 – 2026-11-09

- **Livisi: verify_delay auf 60 s angehoben.** Livisi-Thermostate bestätigen Sollwert-Schreibbefehle verzögert; mit dem bisherigen 20-s-Intervall blieben Sync-Jobs als „pending" hängen, obwohl das Gerät den Wert übernommen hatte. Erkennung über Entity-Registry-Platform ("livisi").

## 0.62.24b1 – 2026-11-09

- **Bosch (und kompatible): internes Zeitprogramm deaktivieren.** TRVs, die ein `operating_mode`-Attribut ausweisen (z. B. Bosch BTH-RM/BTH-RA), werden beim ersten Zustandsupdate auf `manual` gestellt, damit externe Setpoints nicht vom Geraete-eigenen Zeitplan ueberschrieben werden. Quelle: Better Thermostat 1.8.0+ (nur Konzept, Code eigenstaendig).

## 0.62.23b1 – 2026-11-08

- **Manuelle Änderungen nach eigenem Schreibbefehl** (Issue #37-Nachtrag): Geräte (Tuya/Zigbee) melden in den 90 s bis zwei Meldetakten nach einem eigenen Schreibbefehl abweichende Zwischenwerte (z. B. 19,0 → 20,0 → 19,5 in einer Minute, mehrere Räume gleichzeitig). Diese wurden fälschlich als „Am Thermostat gedreht“ gewertet und überschrieben den Wunsch. In diesem Fenster wird die Meldung jetzt ignoriert.

# Changelog

## 0.62.22 – 2026-11-08

Diese Version fasst die Beta-Reihe seit 0.60.1 zusammen. Der Code ist identisch mit 0.62.22b1,
die letzte Beta wird damit zum stabilen Release.

### Regelung und Geräte

- **Mehrere Thermostate in einem Raum** werden einzeln angesteuert und geprüft: jedes bekommt
  seinen eigenen Sollwert, seine eigene Bestätigung und seine eigene Warnung, wenn es nicht folgt.
- **Geräte mit ganzen Grad** (z. B. Moes BRT-100) werden richtig bedient: Schrittweite,
  Aufrunden halber Stufen und Bestätigungstoleranz kommen vom Gerät, nicht aus dem Code.
- **Kein Ringkampf mehr beim Aufheizen:** liegt der Raum deutlich unter dem Ziel, bremst der
  Abgleich nicht mehr gegen die Heizung. Zugleich ist die Korrektur auf ±2 K begrenzt – aus Ziel
  18 °C kann kein Sollwert von 26 °C mehr werden.
- **Feuchte aus dem Thermostat:** meldet das Gerät selbst Luftfeuchte, nutzt Raumklima sie, wenn
  kein eigener Fühler gesetzt ist – Schimmelschutz und Lüfthinweise laufen damit auch dort.
- **Ventilöffnung wird je Gerät gezählt.** Geräte ohne Positionsmeldung bekommen keine erfundene
  Zahl mehr; der Bericht fällt sauber auf Gradstunden oder Heizstunden zurück.
- **Bosch Smart Home** ist in der Geräteliste geführt, samt seiner Eigenheiten (keine Presets,
  Ausschalten nur über den Modus).

### Hinweise und Meldungen

- **Tagesdeckel je Raum** für wiederkehrende Hinweise und **eigene CO₂-Grenze je Raum** – in einem
  Wohnzimmer mit mehreren Personen waren 1000 ppm dauerhaft zu streng.
- **Lüfthinweise nur zwischen 08:00 und 21:00 Uhr**, der Deckel erneuert sich nach echtem Lüften
  (ab fünf Minuten offen), kurzes Auf- und Zumachen zählt nicht.
- **Fehlalarme beseitigt:** „Thermostat übernimmt den Sollwert nicht" schlug bei langsam
  meldenden Geräten und beim Aufheizen zu früh an, „Thermostat nicht erreichbar" bei Geräten mit
  sehr kurzem Meldetakt und beim Start. Die Wartezeiten richten sich jetzt nach dem Gerät.
- **Eine Fensterpause ist kein Gerätefehler mehr**, und „Fenster schließen" widerspricht nicht
  länger „Luft ausgetauscht".
- **Nach einem Neustart** kommt dieselbe Erinnerung nicht sofort wieder, und ein offenes Fenster
  gilt nicht als neu geöffnet.

### Karte und Einstellungen

- **Drei Optiken:** `classic` (bisher), **`modern` (neuer Standard)** und `glass`. Der dunkle
  Look lässt sich je Wohnung und je Karte schalten (*Einstellungen → Darstellung*).
- **Kalibrierart direkt in der Karte** umstellen statt nur ablesen.
- **Ein Raum ohne Thermostat zeigt nur, was er kann:** keine Zeitplan- oder Heizpausen-Zeilen,
  keine Kalibrierung, kein Geräteblock – und im Änderungsdialog nur Raumtyp, Bauart, CO₂-Grenze
  und Hinweis-Deckel.

### Diagnose und Stabilität

- **Die Diagnose-Datei enthält Verläufe:** je Raum 24 Stunden Temperatur, Ziel, Sollwert am
  Gerät, Ventil und Heiz-Zustand, dazu jeden Sollwertwechsel mit Herkunft (Raumklima, Gerät oder
  Zeitplan). Damit ist „heizt, obwohl zu warm" ohne Rückfrage entscheidbar.
- **Blockierende Aufrufe im Event-Loop beseitigt** (#36), ebenso der Aus-Zustand nach dem
  Abschalten (#37) und der Fehlalarm nach einem Neustart (#38).

## 0.62.22b1 – 2026-11-08

### Geändert

- **Ein Raum ohne Thermostat zeigt nur noch, was er wirklich kann.** In den Einstellungen fallen
  bei einem Überwachungsraum die Zeitplan-Gruppe sowie alles aus „Fenster“, was eine Heizpause
  braucht (Pausieren-Schalter, Pause-/Weiter-Zeit, Schimmelschutz samt Zuschlag, Erkennung per
  Temperatursturz). Aus „Thermostat & Fühler“ wird „Fühler & Sensoren“ mit Temperatur-, Feuchte-,
  CO₂- und Feinstaubfühler; Thermostat, Zusatzgeräte, schnellere Abfrage, Antwortzeit, Kalibrierung,
  Ein-/Ausschaltart, „Drehen übernehmen“ und Übertragung entfallen. Lüftung, Feuchte, CO₂-Grenze,
  Schimmelrisiko, Kontakte, Nachtlüften und der Hinweis-Deckel bleiben.
- **Der Änderungsdialog fragt ohne Gerät keine Heizwerte mehr ab.** Statt Wunschtemperatur,
  Absenkung, Geräteantwortzeit und Kalibrierart stehen dort nur Raumtyp, Bauart, CO₂-Grenze und
  Hinweis-Deckel; der Technik-Schritt entfällt. Der Raumtyp zieht seine Standardwerte weiterhin
  nach (er bestimmt Feuchte- und Lüftwerte).

## 0.62.21b1 – 2026-11-08

### Neu

- **Die Diagnose-Datei enthält jetzt Verläufe statt nur einer Momentaufnahme.** Je Raum liegen
  die letzten ~24 Stunden als Kurve bei: Raumtemperatur, Ziel, Sollwert am Gerät, Ventilstellung
  und Heiz-Zustand – im 4-Minuten-Raster und zusätzlich bei jeder größeren Änderung. Die Kurve
  übersteht einen Neustart, weil sie im Raumzustand gespeichert wird. Damit lässt sich eine
  Meldung wie „heizt, obwohl der Raum zu warm ist“ in einer Zeile entscheiden: Ventil über
  längere Zeit offen bei Ist über Ziel (Gerät arbeitet dagegen) oder Ventil durchgehend zu
  (der Raum kühlt nur langsam).
- **Sollwertwechsel mit Quelle.** Neuer Block `events`: jeder Wechsel der letzten Tage mit
  Zeitpunkt, Raum und Herkunft (`raumklima` = unser bestätigter Schreibbefehl, `geraet` = am
  Thermostat gedreht, `plan` = Zeitplan/Anwesenheit). Das trennt „das Gerät ignoriert uns“ von
  „wir haben den Wert selbst geändert“.

### Behoben

- **Der Debug-Block war nach wenigen Minuten voll.** Bei aktivem DEBUG füllten 500 Zeilen den
  Puffer in unter zehn Minuten, Warnungen und Fehler wurden dabei herausgedreht. Warnungen und
  Fehler haben jetzt einen eigenen Platz, und ältere Zeilen als sechs Stunden fallen aus der
  Datei – der Block zeigt damit das, wofür er gedacht ist.

## 0.62.20b1 – 2026-11-08

### Behoben

- **Ein offenes Fenster gilt nach einem Neustart nicht mehr als neu geöffnet.** War der
  Fensterkontakt beim Start funklos (``unavailable``/``unknown``), stand der Raum intern auf
  „Fenster zu“, obwohl der Öffnungszeitpunkt im Speicher lag. Der Regler startete die Heizung,
  und die erste Meldung des Kontakts wurde als neue Öffnung gewertet: Protokollzeile
  „Fenster auf“, erneute Pause und ein kurzer Ventilhub – bei mehreren Starts am Tag mehrfach.
  Jetzt genügt der gespeicherte Öffnungszeitpunkt, damit die Pause stehen bleibt; das Schließen
  wird weiterhin sofort erkannt.

## 0.62.19b1 – 2026-11-08

### Behoben

- **Nach einem Neustart kommt dieselbe Erinnerung nicht mehr sofort wieder.** Der Zeitpunkt der
  letzten Meldung lag nur im Arbeitsspeicher – nach jedem Start des Cores stand die
  Wiederholungssperre offen, und „bitte lüften“ bzw. „Fenster schließen“ ging erneut raus, obwohl
  dieselbe Meldung Minuten vorher schon verschickt worden war.
  Bei mehreren Starts am Tag ergab das genau die Häufung, die der Tagesdeckel verhindern soll.
  Zusammen mit den Zeitpunkten wird auch der Zähler für die laute Phase („Raum kühlt aus“)
  wiederhergestellt, damit die Meldung nach einem Neustart nicht wieder laut beginnt.

## 0.62.18b1 – 2026-11-08

### Behoben

- **Ausgeschalteter Raum bleibt nach dem Abschalten nicht mehr im Heizmodus des Geräts stehen.**
  Manche Thermostate (TRVZB, Bosch) wechseln beim Setzen der Minimaltemperatur selbst auf „heizen".
  Das wurde seit 0.62.15b1 korrekt als eigenes Schreiben erkannt und ignoriert – der Raum blieb aus,
  das Gerät stand aber bis zum nächsten Abgleich (bei 5-Minuten-Takt bis zu zehn Minuten) auf
  „heizen" mit geschlossenem Ventil. Jetzt wird der Aus-Zustand sofort nachgezogen, und zwar nur,
  wenn das Gerät tatsächlich nicht aus ist: eingeschaltet entsteht kein zusätzlicher Befehl.

## 0.62.17b1 – 2026-11-08

### Neu

- **Feuchte aus dem Thermostat.** Meldet das Gerät selbst Luftfeuchte – als eigener Sensor oder nur
  als Attribut an der Klima-Entität – nutzt Raumklima sie, wenn kein eigener Feuchtefühler gesetzt ist.
  Lüftungshinweise, Taupunkt und Schimmelschutz laufen damit auch bei Livisi, Bosch und anderen
  Geräten, bei denen der Wert bisher ungenutzt blieb. Fällt ein gesetzter Fühler aus, springt der
  Gerätewert ein. Ein eigener Raumfühler hat weiter Vorrang: er sitzt in der Raummitte statt am
  Heizkörper.

## 0.62.16b1 – 2026-11-08

### Behoben

- **Der Blocking-Call beim Start blieb (Issue #36, Nachtrag).** Die Version wurde zwar nur noch
  einmal gelesen – aber `websocket_api` wird erst in `async_setup` importiert, und das läuft im
  Event-Loop. Damit fiel der Lesevorgang weiterhin dorthin. Die Version steht jetzt in `const` und
  wird beim Import des Pakets gelesen (der läuft im Executor); weder das Setup noch
  `raumklima/config` öffnen noch eine Datei.

## 0.62.15b1 – 2026-11-08

### Behoben

- **Ausgeschaltete Räume heizten nach einem Neustart (Issue #37).** Beim Schreiben der
  Minimaltemperatur schaltet ein Zigbee-TRV selbst von „off" auf „heat" und meldet das zurück.
  War der Schreibauftrag in dem Moment schon bestätigt, galt die Meldung als Handeingriff – mit
  „Drehen am Thermostat übernehmen" wurde der Raum eingeschaltet und heizte, bis der periodische
  Abgleich lief. Eigene Schreibvorgänge werden jetzt erkannt (Frist skaliert mit dem Meldetakt)
  und nur dann ignoriert, wenn der Raum aus sein soll. Ein echter Handeingriff bei heizendem
  Raum zählt weiterhin – dafür gibt es eine Gegenprobe im Test.
- **Blocking call beim Dashboard-Laden (Issue #36).** Die laufende Version wurde bei jedem
  `raumklima/config`-Aufruf aus der `manifest.json` gelesen, und der Befehl läuft im Event-Loop.
  Sie wird jetzt einmal beim Import gelesen.

### Geändert

- Die Auswahl der Kalibrierart heißt in der Karte jetzt **„Ohne Abgleich"** statt „Keine"
  (Issue #38 – die Beschriftung war mehrdeutig).

## 0.62.14b1 – 2026-11-08

### Neu

- **Kalibrierart direkt in der Karte umstellbar.** Bisher war „Kalibrierung" unter
  *Einstellungen → Raum* nur eine Anzeige; ändern ließ sie sich nur im Optionen-Dialog der
  Integration, und zwei Melder suchten vergeblich danach. Jetzt steht dort ein Schalter:
  **Sollwert-Ausgleich** oder **Ohne Abgleich** (bei Geräten mit eigener Offset-Entität
  zusätzlich **Offset am Thermostat**). Die Karte schickt die Auswahl über
  `raumklima/room/update`; der Raum lädt danach einmal neu.

## 0.62.13b1 – 2026-11-08

### Behoben

- **„Minimaltemperatur 5,0 °C nach 5 Versuchen nicht bestätigt" bei jedem Neustart.** War ein
  Thermostat beim Start kurz `unknown`, schrieb die Integration den Rückfallwert 5,0 °C als
  Abschalt-Ziel, zählte dabei Runden ohne echten Sendebefehl als Fehlversuche und meldete nach
  fünf davon „Thermostat reagiert nicht" – dringend, also auch nachts. Jetzt wird die
  Gerätegrenze erst beim Senden gelesen, Runden ohne Sendung kosten kein Versuchsbudget, und
  wenn nie ein Befehl rausging, kommt eine ruhige Gesundheitsmeldung statt eines Gerätefehlers.
- **Blocking call beim Start:** Der Inhalts-Hash der Karte wird im Executor berechnet, nicht mehr
  im Event-Loop (`Detected blocking call to read_bytes`).
- **Unsinnige Sollwerte bei Zusatz-Thermostaten.** Sitzt der Fühler am Heizkörper und liest 5 K
  zu warm, ergab Ziel 21 °C einen Sollwert von 26,5 °C. Der Abgleich ist jetzt auf ±2 K begrenzt,
  und das Protokoll nennt einmal die Abweichung samt beiden Temperaturen, damit die Ursache
  sichtbar ist.

## 0.62.12b1 – 2026-11-07

### Behoben

- **Fehlalarm „Thermostat übernimmt den Sollwert nicht" beim Aufheizen.** Der erwartete Sollwert
  wurde mit dem vollen Abgleich gerechnet, der Schreibpfad setzt ihn aber aus, solange der Raum
  unter dem Ziel liegt. Folge: Das Gerät stand auf 21,0 °C (so geschrieben), erwartet wurden
  20,5 °C – nach 20 Minuten kam die Meldung, obwohl das Gerät genau den befohlenen Wert hatte.
  Erwartung und Schreibbefehl benutzen jetzt dieselbe Rechnung; die Meldung erscheint nur noch,
  wenn das Gerät wirklich einen anderen Wert hält.
- **Doppelte Einheit im Protokoll:** „neuer Sollwert 21,0 °C °C aus den Einstellungen".

## 0.62.11b1 – 2026-11-07

### Neu

- **Lüfthinweise nur zu bestimmten Zeiten.** Unter *Einstellungen → Allgemein → Benachrichtigung*
  stehen jetzt „Lüfthinweise von … bis …" (Standard 08:00–21:00). „Bitte lüften", „Fenster
  schließen" und „Luft ausgetauscht" halten sich daran; „Raum kühlt aus", Frost und Gerätefehler
  melden sich weiterhin jederzeit.

### Behoben

- **Tagesdeckel erneuert sich nach dem Lüften.** Bisher zählte der Deckel nur je Kalendertag –
  wer dreimal erinnert wurde und dann gelüftet hat, blieb den Rest des Tages still. Jetzt ist der
  Deckel nach einem Lüftvorgang ab fünf Minuten wieder frei; kurzes Auf- und Zumachen zählt nicht.

## 0.62.10b1 – 2026-11-07

### Behoben

- Die Diagnose meldete bei der CO₂-Grenze weiter den Standardwert 1000 ppm, auch wenn für den
  Raum eine andere Grenze eingestellt war. Sie zeigt jetzt die geltende Grenze und den
  eingestellten Tagesdeckel.

## 0.62.9b1 – 2026-11-07

### Neu

- **Tagesdeckel je Raum** (*Einstellungen → Benachrichtigungen*): „Bitte lüften" und
  „Fenster bleibt offen" wiederholten sich im 30-Minuten-Takt, solange der Zustand anhielt – in
  einem Raum kamen so 87 Meldungen in zwei Tagen zusammen. Jetzt gilt ein Deckel (Standard 3 je
  Raum und Tag, einstellbar 0/2/3/5/10, 0 = unbegrenzt). „Fenster schließen" und
  „Luft ausgetauscht" hängen an einer echten Fensteröffnung und bleiben ungedeckelt. Der Deckel
  wird gespeichert und übersteht einen Neustart.
- **CO₂-Grenze je Raum** (*Einstellungen → Thermostat & Fühler*): 1000 ppm ist der klassische
  Richtwert, in einem Wohnzimmer mit mehreren Personen liegt man abends dauerhaft darüber.
  Wählbar 800 / 1000 / 1200 / 1500 ppm, Standard bleibt 1000 ppm.

## 0.62.8b1 – 2026-11-07

### Behoben

- **„Thermostat nicht erreichbar" bei Geräten mit sehr kurzem Meldetakt.** Die Ausfallgrenze war
  zwei Funkpausen plus zwei Minuten – bei einem Gerät, das im Betrieb alle paar Sekunden meldet
  (`trv_interval_min` 0,1), ergab das 132 Sekunden. Im Ruhezustand schweigt so ein Gerät aber
  minutenlang, und die Meldung kam zu Unrecht. Die Grenze hat jetzt eine Untergrenze von fünf
  Minuten.

## 0.62.7b1 – 2026-11-07

### Behoben

- **Fensterpause wurde als Gerätefehler gemeldet.** Bei offenem Fenster schaltet die Integration
  das Ventil selbst auf „aus" (Preset `off`). Die Gesundheitsprüfung sah nur das Preset und meldete
  „Thermostat steht auf Dauerbetrieb" – mit Push und rotem Problem-Sensor an der Karte, obwohl
  alles korrekt lief. Die Prüfung läuft jetzt nur, wenn wirklich geregelt wird (kein offenes
  Fenster, keine Abwesenheit, keine Frostpause).
- **„Fenster schließen" widersprach „Luft ausgetauscht".** War die Luft bereits ausgetauscht, kam
  eine Minute später trotzdem „Lüftzeit von X min erreicht – bitte schließen", danach alle fünf
  Minuten erneut. Jetzt mahnt der Zeit-Hinweis im selben Lüftvorgang nicht mehr, sobald
  „du kannst schließen" schon verschickt wurde.

## 0.62.6b1 – 2026-11-07

### Behoben
- **Der Abgleich bremste das Aufheizen (#31).** Liegt der Raum deutlich unter dem Ziel, wurde der
  Sollwert trotzdem um den gelernten Abschlag gesenkt — im gemeldeten Fall zwei Stunden lang 0,5 bis
  1,5 K **unter** dem Wunschwert, weil der Gerätefühler kälter maß als der Raumfühler. Ein Abschlag
  verhindert Überhitzung; beim Aufheizen verzögert er nur. Jetzt gilt: solange der Raum mehr als
  0,2 K unter dem Ziel liegt, wird kein negativer Abgleich angewendet (`logic.compensated_shift`) —
  für das Haupt- und jedes Zusatz-Thermostat. Aufschläge bleiben unberührt, am Ziel gilt der
  Abschlag wie bisher.
## 0.62.5b1 – 2026-11-07

### Behoben
- **„Thermostat übernimmt den Sollwert nicht" schlug bei Funk-Thermostaten zu früh an (#35).** Die
  Wartezeit war fest auf 15 Minuten gesetzt; ein FRITZ!DECT meldet aber nur alle ~15 Minuten und
  konnte in dieser Zeit gar nicht gefolgt sein — der Melder bekam eine Warnung, während der Sollwert
  noch unterwegs war. Die Wartezeit folgt jetzt dem Meldetakt des Geräts: **2 × Meldepause**, mindestens
  15 Minuten (AVM also 30, Zigbee 15). Dieselbe Regel wie bei der Ausfallmeldung (#33).
## 0.62.4b1 – 2026-11-07

### Behoben
- **Geräte mit ganzen Graden wurden falsch angesteuert.** Ein Moes BRT-100 meldet
  `target_temp_step: 1.0` — Raumklima schrieb trotzdem in 0,5-Schritten. Das Gerät macht aus 21,5
  ein 22,0 (gemessen), der Sollwert ließ sich damit nie bestätigen und der Auftrag blieb dauerhaft
  „sendet …". Jetzt wird die Schrittweite **je Gerät** gelesen (`target_temp_step`, Standard 0,5) und
  beim Runden benutzt; alle anderen Geräte bleiben bei 0,5 K.
- **Bestätigung folgt der Schrittweite:** die Toleranz ist nie enger als die halbe Schrittweite
  (`max(0,25 K, step/2)`). Vorher galt ein Gerät mit 1,0-K-Raster bei jeder Bestätigung als
  „nicht bestätigt", weil 0,5 K Abweichung unvermeidbar sind.
- **Geräte runden halbe Stufen aufwärts** (`round_device`): das BRT-100 macht 18,5 zu 19,0, Pythons
  `round` hätte 18,0 geschrieben — wieder ein Wert, den das Gerät sofort ändert.
## 0.62.3b1 – 2026-11-07

### Behoben
- **Ventilöffnung wurde doppelt gezählt.** Sitzt der Raum-Ventilsensor auf demselben Gerät wie ein
  Zusatz-Thermostat (z. B. `sensor.…_position` und `climate.…` eines Moes BRT-100-TRV), zählten beide
  Einträge getrennt: `valve_sources: 2` und ein Mittelwert, obwohl nur **ein** Gerät messte. Jetzt wird
  je Gerät einmal gezählt (Entdopplung über `device_id`).
- **Keine erfundene Zahl für Geräte ohne Öffnung.** Ein Livisi/RWE-VRCC meldet keine Ventilstellung —
  die Kachel zeigt dort künftig gar nichts mehr statt „Ventil –", und die Gerätezeile nennt nur
  Geräte, die wirklich melden. Neues Attribut `valve_own` (Öffnung des Hauptgeräts, `null` wenn es
  keine liefert). In den Einstellungen steht beim Thermostat „meldet keine Ventilöffnung".

### Doku
- **Moes BRT-100-TRV (Zigbee2MQTT)** in die Liste geprüfter Thermostate aufgenommen (de/en/fr):
  meldet die Ventilstellung über ein eigenes Positions-Sensor, Presets `none/programming/manual/
  temporary_manual/holiday`, Bereich 0–35 °C (wird auf 6–30 °C begrenzt).
## 0.62.2b1 – 2026-11-07

### Geändert
- **„Dunkler Look" sitzt jetzt unter *Einstellungen → Darstellung***, nicht mehr unter *Allgemein*.
  Es ist eine Anzeige-Einstellung und steht damit bei Reihenfolge, Größe und Farbe der Räume.
## 0.62.1b1 – 2026-11-07

### Hinzugefügt
- **Mehrere Thermostate im Raum sichtbar.** Unter den Messwerten steht bei mehr als einem Gerät eine
  Zeile mit jedem Thermostat einzeln — Name, Öffnung in Prozent, Warnfarbe wenn ein Gerät nicht
  erreichbar ist oder die Übertragung hängt, und im Tooltip der erwartete Sollwert. Bisher zeigte die
  Karte nur den Durchschnitt (`Ventil Ø`) und einen Sollwert, ohne zu sagen, welches Gerät wo steht.
- **Erwarteter Sollwert je Zusatzgerät** (`setpoint_expected` in `settings.extra_trvs`). Jedes Gerät
  rechnet mit **seinem eigenen** Abgleich (`room_extra_trvs.setpoint_for`) — bei zwei Modellen stehen
  deshalb bewusst verschiedene Werte am Gerät. Die Einstellungen zeigen den erwarteten Wert jetzt im
  Tooltip des Geräte-Chips.
- **Sollwert-Prüfung je Gerät:** „Thermostat übernimmt den Sollwert nicht" läuft jetzt auch für
  Zusatz-Thermostate und nennt das Gerät im Titel („Flur - Thermostat Tür: Thermostat übernimmt den
  Sollwert nicht"). Vorher wurde nur das Hauptgerät geprüft; bei zwei Geräten blieb die Hälfte blind.
## 0.62.0b1 – 2026-11-07

### Geändert
- **„Modern" ist jetzt der Standard-Look.** Ohne Angabe in der Kartenkonfiguration sehen Übersicht und
  Raumkarte aus wie unter `look: modern` (Verlauf, Kontur, größere Ziffern). `look: classic` holt den
  alten Stand zurück, `look: glass` bleibt zum Ausprobieren.

### Hinzugefügt
- **Dunkler Look, schaltbar:** neue Wohnungs-Einstellung *Einstellungen → Allgemein → Dunkler Look*
  mit `Automatisch` (folgt dem Theme des Nutzers), `Immer dunkel`, `Immer hell`. Im Dunkelmodus werden
  die Flächen kräftiger gemischt, sonst verschluckt der Grund die Tönung.
  Die Karten lesen den Wert aus ihren eigenen Attributen (`settings.look_dark`) — kein zusätzlicher
  Serveraufruf, keine Verzögerung beim Laden. Einzelne Karten dürfen mit `dark: on|off` übersteuern.
- Welche Quelle gilt, ist festgelegt und getestet: Karte → Wohnung → Theme (`hass.themes.darkMode`).
## 0.61.2b1 – 2026-11-07

### Hinzugefügt
- **Dritter Look `look: glass`** – Glas-Optik nach iOS: halbtransparente Flächen mit
  `backdrop-filter`, feine helle Kanten, Verlauf von der Kachelfarbe. Braucht einen Hintergrund
  zum Durchscheinen (im Theme `lovelace-background`), sonst wirkt es nur flau. Wieder reines CSS auf
  demselben Markup; `look: modern` bleibt unverändert.
- **`rkLook`/`rkLookStyles`** in `shared.js` bündeln die Auswahl: `classic` (Standard), `modern`,
  `glass`. Eine Stelle für alle Karten, damit sie nicht auseinanderlaufen – der Test prüft alle drei
  Werte und dass jeder Stil-Block die Struktur unangetastet lässt.
## 0.61.1b1 – 2026-11-07

### Behoben
- **Einrichtungsdialog zeigte zwei Sprachen gemischt.** Im Auswahlfeld „Raumtyp" fehlten vier
  Übersetzungen (`office`, `guest`, `hallway`, `gym`) — Home Assistant zeigt dann den rohen Schlüssel.
  Deshalb stand da „Wohnraum, Küche … office, guest, hallway, gym". Ergänzt in de/en/fr, auch in
  `strings.json`. „Flur" und „Sportzimmer" heißen jetzt, wie sie heißen.

### Hinzugefügt
- **Optik-Schalter `look: modern`** an beiden Karten (`raumklima-card`, `raumklima-overview-card`).
  Ohne Angabe bleibt alles wie bisher. Mit `look: modern`: Verlauf pro Kachel statt Vollton, feine
  Kontur, größere Ziffern, ein Panel hinter dem Raster, eigene Prozentsätze für den Dunkelmodus.
  Aufteilung, Markup, Status und Logik sind unverändert — es ist ein reiner CSS-Block
  (`MODERN_STYLES` in `shared.js`), den die Karten einhängen. So lassen sich beide Stile parallel
  auf zwei Dashboards vergleichen, und ein Rückweg ist eine Zeile statt einer Version.
## 0.61.0b1 – 2026-11-07

### Behoben
- **„In 15 min erinnern" wirkte bei „Raum kühlt aus" nicht.** Die Prüfung in `vent_manager` nahm
  `too_cold` ausdrücklich aus, obwohl der Knopf bei jeder Meldung angeboten wird. Jetzt gilt die
  Pause für alles, was den Knopf zeigt; die harte Nachtwarnung („sehr kalt") geht weiter ihren
  eigenen Weg und schweigt nicht.
- **Die Pause überlebte keinen Neustart.** `_on_notify_action` speicherte nicht — in der
  Zustandsdatei stand weiterhin `snoozed_until: null`. Jetzt wird nach jeder Knopfaktion gespeichert.

### Hinzugefügt
- **Die Pause ist sichtbar:** neues Attribut `notify_paused_until` an der Klima-Entität und ein Chip
  an der Raumkarte („Pause bis 14:53"). Bisher war nach einem Druck nirgends zu sehen, bis wann Ruhe
  ist.
- **Import-Wächter deckt jetzt alle Exporte aus `shared.js` ab** statt nur `RK_*`/`rk*`. Anlass:
  `loc` fehlte in der Raumkarte — derselbe Fehler wie zuvor bei `RK_VERSION` und `rkLayout`, nur
  diesmal beim Schreiben des neuen Chips aufgefallen. Der Test liest die Exportliste aus
  `shared.js`, prüft nur Kartendateien und hat Zähne (Gegenprobe: `loc` entfernt → rot).
## 0.60.1 – 2026-11-07

### Behoben
- **CI-Lint:** eine Import-Zeile im neuen Test war unsortiert (`I001`), dadurch war die
  „Validate"-Prüfung auf 0.60.0 rot. Keine Auswirkung auf die Integration, nur auf den Testcode.
## 0.60.0 – 2026-11-07

Erste stabile Version seit 0.59.11. Alles hier war vorher als Beta draußen — wer eine Beta
installiert hatte, hat es schon; für alle anderen ist es die Zusammenfassung.

### Regelung
- **Jedes Thermostat lernt seine eigene Antwortzeit.** Die Grenze für „nicht erreichbar" ist nicht mehr
  fest (60 s), sondern folgt dem Gerät: 2 × Meldeabstand + 60 s Reserve, aus den vergangenen
  Funkpausen gelernt und über einen Neustart hinweg gespeichert. FRITZ!DECT (~15 min) meldet damit
  keine Fehlalarme mehr, Zigbee-Geräte weiterhin schnell. Neue Raumeinstellung
  *Thermostat & Fühler → Antwortzeit des Geräts* (automatisch oder fester Wert).
- **Gegenprobe für den Sollwert:** neues Attribut `trv_target_expected` zeigt, was am Gerät stehen
  müsste (Ziel + gelernter Abgleich). Steht das Gerät länger als 15 Minuten daneben, warnt
  *Gesundheit der Heizung* unter „Thermostat übernimmt den Sollwert nicht" — vorher fiel so etwas
  nirgends auf, weil `sync: ok` nur „Befehl abgeschickt" bedeutet.
- **Fenster schlägt Schimmelschutz.** Ein offenes Fenster hat Vorrang vor jeder Feuchte-Absenkung;
  die Meldung dazu war falsch und ist behoben.
- **Bauart je Raum** (Außenecke / Außenwand / innenliegend / wie die Wohnung) bestimmt den fRsi-Wert
  für den Schimmelschutz, statt einer Pauschale für die ganze Wohnung.
- **Startwert statt 20,0 °C:** nach einem Neustart steht der Sollwert nicht mehr kurz auf 20 °C,
  sondern auf der eingestellten Komforttemperatur — keine Zacken mehr im Verlauf.
- **Fremder Sensor aus der Nachbarwohnung** wird nicht mehr als eigenes Ventil übernommen.
- **Feuchtequelle erkennen:** steigt die Feuchte über Stunden trotz Heizung, sagt Raumklima, dass es
  nicht am Heizen liegt.

### Bericht
- **Kennzahl folgt dem Gerät, nicht dem Wunsch:** Ventilstellung → Gradstunden unter Ziel (nur bei
  echtem Mangel) → Heizstunden. Räume ohne Ventilpositions-Meldung (Livisi, Bosch, schlafende
  TRVs) haben damit endlich einen lesbaren Bericht. Wohnungsweit wählbar unter
  *Einstellungen → Bericht → Wärmemenge*.
- **Keine Behauptung „gekippt" mehr.** Ein Fensterkontakt kennt nur auf und zu; der Bericht nennt
  jetzt nur das Gemessene („11,1 h offen bei 16× Lüften") und die Empfehlung, ohne den Zustand zu
  erfinden.
- **CSV enthält den Schattenmodus** (`ventil_berechnet_h` gegen `ventil_voll_offen_h`),
  Gradstunden und das mittlere Tagesziel — damit lässt sich die Regelung auswerten, ohne neue
  Oberfläche.
- **Ventilkachel färbt nach Heizzustand**, nicht nach Prozentwert: 2–6 % im Leerlauf sind
  Ventilschutz und sehen nicht mehr aus wie „heizt noch".
- Gelöschte Räume erscheinen nicht mehr als Geisterzeilen.

### Karte und Dashboard
- **Alle fünf Seiten gleich breit**, und die gepflegte Raum-Reihenfolge gilt überall — auch in
  Verlauf, Protokoll und Bericht (#30, #32).
- **Die Karte kommt über eine eigene View** mit `no-store` und Inhalts-Hash in der URL: nach einem
  Update wird kein alter Stand mehr aus dem Cache gezeigt.
- **Die Karte kann nicht mehr stumm leer bleiben:** Fehler beim Zeichnen stehen als Text in der
  Karte und werden an die Debug-Spur gemeldet. Ein fehlender Import hatte die Berichtskarte
  vollständig leer gelassen, ohne jede Meldung.
- **Debug-Spur und zwei Wächter:** die Karte meldet geladene Version und jeden Klick an den Server;
  Tests prüfen, dass kein Befehl ohne passendes Schema aufgerufen wird und keine benutzte Funktion
  unimportiert bleibt.

### Sichern, Diagnose, Fehler melden
- **Datei vom Server statt Download aus dem Browser:** „Sichern" und „Diagnose" liefern eine
  kurzlebige Adresse (`/api/raumklima/export/<Schlüssel>`, 15 Minuten, einmalig). Das funktioniert
  auf iPad-Safari und in der HA-App, wo Blob-Downloads und Teilen bisher scheiterten.
- **Dialog mit echten Knöpfen** (Teilen, Speichern, Kopieren) und Statuszeile im Dialog; solange er
  offen ist, wird die Karte nicht neu gezeichnet.

## 0.59.43b1 – 2026-11-07

### Behoben
- **Sollwert-Prüfung schweigt, wenn nicht geregelt wird.** Bei ausgeschalteter Heizung (Heizpause,
  Frost, Überwachungsmodus) und bei offenem Fenster steht am Gerät absichtlich ein anderer Wert als
  das Ziel — ohne diese Bedingung hätte die neue Meldung in jedem ausgeschalteten Raum gestanden.
## 0.59.42b1 – 2026-11-07

### Hinzugefügt
- **Sollwert-Gegenprobe:** neues Attribut `trv_target_expected` — der Wert, der am Thermostat stehen
  **müsste** (Ziel + gelernter Abgleich). Damit lässt sich `trv_target` endlich deuten: 18,5 bei Ziel
  21 ist bei einem Abgleich von −2,3 K richtig, ohne Abgleich nicht.
- **Meldung „Thermostat übernimmt den Sollwert nicht":** steht das Gerät länger als 15 Minuten um
  mindestens 0,5 K neben dem erwarteten Wert, erscheint das in *Gesundheit der Heizung* und im
  Protokoll. Vorher meldete `sync: ok` nur „Befehl abgeschickt" — ein Gerät, das den Wert still
  verwirft (eigener Zeitplan, Boost, Automation), fiel nirgends auf. Im Überwachungsmodus, bei
  Heizpause und bei Geräten, die über `comfort_temperature` regeln, wird nicht geprüft.
## 0.59.41b1 – 2026-11-07

### Geändert
- **Ventilkachel färbt nach Heizzustand, nicht nach Prozentwert.** Viele Geräte lassen das Ventil im
  Leerlauf 2–6 % offen (Ventilschutz: Bosch SHc, Livisi VRCC, Homematic). Bei „Temperatur erreicht"
  sah die orange Kachel dadurch aus wie „heizt noch". Die Farbe folgt jetzt `hvac_action`
  (`heating` = orange, sonst neutral); die Zahl bleibt unverändert sichtbar. Ohne `hvac_action`
  bleibt es beim alten Verhalten.
## 0.59.40b1 – 2026-11-07

### Hinzugefügt
- **CSV: mittleres Tagesziel** (`ziel_mittel_C`). Ohne das Ziel lässt sich nicht prüfen, ob die
  berechnete Ventilöffnung zum Raumverhalten passt — die Rechnung hängt direkt an (Ziel − Ist).
  Zusätzlich zu `ventil_voll_offen_h`, `ventil_berechnet_h` und `gradstunden_unter_ziel_Kh`.
## 0.59.39b1 – 2026-11-07

### Hinzugefügt
- **CSV enthält den Schattenmodus:** zwei neue Spalten `ventil_berechnet_h` (was Raumklima aus
  Ziel/Ist rechnen würde) und `gradstunden_unter_ziel_Kh` — neben `ventil_voll_offen_h` (Gerät).
  Damit lässt sich der Schattenmodus je Tag und Raum auswerten, ohne neue Oberfläche: *Bericht → CSV*.
  Einzelwerte live stehen weiter in der Diagnose unter `values.valve_shadow`.
## 0.59.38b1 – 2026-11-07

### Geändert
- **Keine Behauptung „gekippt" mehr.** Ein Fensterkontakt kennt nur auf und zu – ob gekippt, weit offen
  oder Tür einen Spalt, ist nicht messbar. Der Bericht sagt jetzt, was gemessen ist („Fenster 11,1 h
  offen bei 16× Lüften") und gibt nur noch die Empfehlung, ohne den Zustand zu behaupten.
  Betrifft die Befunde im PDF (`report_extra`), den Berichtstext und die Doku in allen drei Sprachen.
- **Notiert für später:** Sensoren, die *geschlossen / gekippt / offen* unterscheiden (z. B. Homematic IP
  oder Bosch Fenstergriffe), könnten den Zustand wirklich liefern — steht in der ROADMAP.
## 0.59.37b1 – 2026-11-07

### Behoben
- **Bündel nachgezogen:** 0.59.36b1 wurde veröffentlicht, bevor die Karte gebaut war (Banner zeigte
  die Vorgängerversion). Diese Version enthält das korrekt gebaute Bündel mit dem Import-Fix.
## 0.59.36b1 – 2026-11-07

### Behoben
- **Berichtskarte blieb komplett leer (in einer Wohnung ohne Ventilstellung).** In `cards/report.js` wurden `rkLayout` und
  `rkRoomsOrdered` benutzt, aber nicht importiert – der `hass`-Setter warf beim ersten Zeichnen eine
  `ReferenceError`, die Karte zeigte nichts, ohne Meldung. Import ergänzt.
- **Die Karte kann nicht mehr stumm leer bleiben:** Zeichnen ist jetzt in `try/catch`, ein Fehler
  steht als Text in der Karte und geht zusätzlich an die Debug-Spur (`report:error`, bei Erfolg
  `report:ok` mit Kennzahl und Raumzahl).

### Geändert
- **Import-Wächter deckt jetzt auch `rk*`-Helfer ab** (`frontend/test/imports.test.mjs`), nicht nur
  `RK_*`-Konstanten — genau diese Lücke hat den leeren Bericht durchgelassen.
## 0.59.35b1 – 2026-11-07

### Behoben
- **Bericht wechselt auf Heizstunden, solange eine Kennzahl kaum Werte hat.** Gradstunden gibt es erst
  seit dem Update – in einem 14-Tage-Fenster wären das ein oder zwei Balken. Liegt für weniger als
  30 % der Tage ein Wert vor, zeichnet die Karte Heizstunden und sagt es im Hinweis.
## 0.59.34b1 – 2026-11-07

### Behoben
- **Karte neu gebaut:** In 0.59.33b1 trug das Bündel noch den Banner der Vorgängerversion (Versionssprung
  ohne `npm run build`) – die Übersicht hätte die falsche Version gezeigt.
## 0.59.33b1 – 2026-11-07

### Behoben
- **Leerer Bericht ohne Ventilstellung:** Der Rückfall auf Gradstunden war gut gemeint, aber in einem
  gut eingestellten Haus sind sie **immer 0 K·h** – die Balken blieben leer. Jetzt gilt:
  Ventilstellung, wenn alle Geräte sie melden → Gradstunden nur, wenn es echten Wärmemangel gab
  (≥ 0,5 K·h im Zeitraum) → sonst **Heizstunden**. Zusätzlich prüft die Karte selbst nach: hat die
  gewählte Kennzahl über den ganzen Zeitraum keinen Wert, zeichnet sie Heizstunden und sagt es im
  Hinweis.
## 0.59.32b1 – 2026-11-06

### Hinzugefügt
- **Jedes Thermostat lernt seine eigene Antwortzeit (#33).** Die Ausfallgrenze kommt nicht mehr aus
  einer festen Zahl, sondern aus den beobachteten Funkpausen (80 %-Perzentil, mindestens drei
  Proben) – FRITZ!DECT braucht ~15 Minuten, Tuya meldet im Sekundentakt. Bis genug Proben da sind,
  gilt der übliche Takt der Gerätefamilie (`fritzbox` 15, `tado` 5, `netatmo` 1, `homematic` 10,
  Zigbee/MQTT 5 Minuten). Während der Lernphase wird nur informiert, nicht gewarnt.
- **Neue Raumeinstellung „Antwortzeit des Geräts"** (*Raum → Thermostat & Fühler*): automatisch
  lernen oder fest 1 / 5 / 15 / 30 Minuten – für Geräte hinter einem Repeater oder mit Sonderfunk.
- **Gelernte Werte überleben den Neustart:** sie liegen im Raum-Speicher (`outage_durations`), nicht
  nur im Arbeitsspeicher. In der Diagnose stehen `trv_interval_min`, `outage_min`,
  `outage_learned` und `outage_samples`.

### Geändert
- **Meldetakt wird nicht mehr aus Wertänderungen geschätzt.** Ein Raum, in dem sich stundenlang
  nichts ändert, sah dadurch „tot" aus. Maßgeblich ist jetzt, wie lange ein Gerät real braucht, bis
  es zurückkommt.
## 0.59.31b1 – 2026-11-06

### Behoben
- **Meldetakt robuster bestimmt:** Geräte melden oft in Schüben (mehrere Attribute innerhalb von
  Sekunden). Der Median lag dadurch bei 0,2 Minuten und die Ausfallgrenze wäre zu scharf geblieben.
  Jetzt zählt das **80 %-Perzentil** der Abstände – der typische Abstand zwischen zwei Schüben.
## 0.59.30b1 – 2026-11-06

### Behoben
- **Meldetakt und Ausfallgrenze stehen jetzt in der Diagnose** (`trv_interval_min`, `outage_min`).
  Ohne die beiden Werte war von außen nicht prüfbar, warum eine Ausfallmeldung kam oder ausblieb.
## 0.59.29b1 – 2026-11-06

### Behoben
- **„Thermostat nicht erreichbar" bei Funk-Thermostaten (#33):** Die Ausfallgrenze war fest auf
  60 Sekunden gesetzt. Geräte, die nur selten melden (FRITZ!DECT etwa alle 15 Minuten), galten
  dadurch dauerhaft als weg. Jetzt gilt **gemessener Meldeabstand × 2 + 1 Minute** (60 s … 60 min),
  vor dem ersten Messwert der übliche Takt der Gerätefamilie. Dieselbe Zahl steht im Protokoll
  („seit 31 min keine Verbindung – das Gerät meldet sich sonst etwa alle 15 min") und in der
  Diagnose (`trv_interval_min`, `outage_min`).
- **Raum-Reihenfolge fehlte in Verlauf, Protokoll und Bericht (#32):** Diese drei Karten holten die
  Räume alphabetisch und luden die gepflegte Reihenfolge gar nicht. Jetzt wie in der Übersicht
  (`rkRoomsOrdered` + `rkLayout`).

### Tests
- `tests/ha/test_trv_outage.py` (3 Fälle): gemessener Takt, Startwert ohne Messung, Reserve bei
  schnellen Geräten.
- `frontend/test/order-cards.test.mjs`: die drei Karten müssen sortieren und das Layout laden.

## 0.59.28b1 – 2026-11-06

### Behoben
- **Kartenbreite: die pauschale 1120-px-Grenze aus 0.59.27b1 ist wieder raus.** Sie traf auch die
  Übersichtskarte, die volle Breite haben soll. Richtig ist die Aufteilung der Ansicht: die
  Kachelreihe oben spannt alle drei Spalten, jeder Raum eine Spalte – so wie die automatisch
  erzeugte Ansicht es ohnehin macht. In bereits gespeicherten Dashboards werden die Abschnitte
  entsprechend gesetzt (Übersicht 3, Räume 1).

## 0.59.27b1 – 2026-11-06

### Geändert
- **Karten laufen nicht mehr über die ganze Seitenbreite:** Auf breiten Bildschirmen war eine
  Raumkarte in der 3-Spalten-Ansicht rund 1500 px breit, der Inhalt stand verloren in der Mitte.
  Alle Karten sind jetzt auf 1120 px begrenzt und zentriert (`--rk-maxw`), auf schmalen Geräten
  unverändert 100 %.

## 0.59.26b1 – 2026-11-06

### Geändert
- **Änderungsprotokoll und Doku ohne Beispiel-Wohnungsnamen:** Beispiele heißen jetzt neutral
  (Wohnung A/B, Ferienwohnung), damit Einträge ohne privaten Zusammenhang verständlich bleiben.

## 0.59.25b1 – 2026-11-06

### Behoben
- **Falsche Warnung „Thermostat rechnet mit eigenem Abschlag" bei FRITZ!DECT (#31).** Die
  AVM-Integration leitet `preset_mode` aus dem Sollwert ab: entspricht er der Komforttemperatur,
  meldet sie „comfort". Raumklima sah darin einen Geräteabschlag, obwohl nichts überstimmt wird.
  Bei Geräten mit abgeleitetem Preset (`fritzbox`) entfällt dieser Zweig; „aus" und „Ventil
  dauerhaft offen" werden weiter geprüft.

## 0.59.24b1 – 2026-11-06

### Behoben
- **Falscher Wechsel auf Gradstunden in einer Wohnung mit Ventilstellung:** Das neue Feld für „Gerät meldet
  eine Ventilstellung" naturgemäß noch keine Historie hatte. Ein gemessener Öffnungswert in der
  Vergangenheit zählt jetzt als Nachweis.
- **Bericht zeigte gelöschte Räume** („Test Überwachung", alte Raumnamen) als Geisterzeilen mit.
  Er enthält nur noch Räume, die aktuell zur Wohnung gehören.

## 0.59.23b1 – 2026-11-06

### Behoben
- **Fremde Wohnung als Ventilsensor** (`room_health.py`): Ein Sensor ohne Bereich aus einer
  anderen Wohnung wurde dem gleichnamigen Raum einer Wohnung zugeordnet, weil unbekannter
  Bereich als „vielleicht passend" galt. Namens-Heuristik verlangt jetzt einen
  **bekannten, gleichen** Bereich.
- **20,0 °C um Mitternacht der Sollwerte:** `target_temp` startete mit 20,0 °C und stand nach
  jedem Neustart/Videogerät-Aussetzer eine Sekunde im Sollwert (Zacken in Bericht und Karte).
  Startwert kommt jetzt aus der Wunschtemperatur des Raums.

### Hinzugefügt
- **Bericht ohne Ventilstellung** (Livisi VRCC, Homematic ohne Positionssensor): Statt leerer
  Balken zeigt der Bericht **Gradstunden unter Ziel** (K·h, gemessen) oder auf Wunsch
  Heizstunden. Auswahl unter *Einstellungen → Wärmemenge im Bericht* (Standard: automatisch).
  PDF und Rangliste („sparsamster Raum", Vergleich je Heizgradtag) benutzen dieselbe Kennzahl.
- **Gesundheit: „Fensterkontakt meldet sehr oft"** – ab 20 Zustandswechseln in 24 h, weil jeder
  Wechsel die Heizung pausiert (im Betrieb gemessen: 194 Wechsel in 3 Tagen bei einem defekten Kontakt).
- **Im Bericht je Raum „x h nicht erreichbar"**, wenn das Thermostat zeitweise weg war.

## 0.59.22b1 – 2026-11-06

### Geändert
- **Alle fünf Dashboard-Seiten gleich breit.** Verlauf, Bericht und Protokoll nutzten im
  Sections-Layout zwei Spalten, Räume und Einstellungen drei – daher der sichtbare Unterschied.
  Jetzt überall drei Spalten (`cards/strategy.js`).
- **Gepflegte Raum-Reihenfolge gilt auch in den Einstellungen** (#30). Bisher sortierte die
  Integration dort alphabetisch (`rkRooms()`, `shared.js:538`), während Dashboard und Übersicht
  die Reihenfolge aus *Darstellung → Reihenfolge* nutzten. Neu: `rkRoomsOrdered()` wendet die
  Reihenfolge an, ohne Räume auszublenden – ein auf „aus" gestellter Raum muss in den
  Einstellungen anklickbar bleiben. Betrifft Raum-Tabs, die Kacheln „Alle Räume auf einen Blick"
  und die Chips „Gäste gelten für".

### Tests
- `frontend/test/room-order.test.mjs` (4 Fälle): Reihenfolge, alte Layouts mit Raumnamen,
  Ausblenden nur im Dashboard, Verhalten ohne Layout.

## 0.59.21b1 – 2026-11-06

### Behoben
- **„Sichern" scheiterte an „extra keys not allowed".** Die Karte schickt bei jedem Aufruf die
  Wohnungs-Kennung `home` mit; `raumklima/backup/export` und `raumklima/backup/import` hatten
  dafür kein Feld im Schema. Home Assistant wies die Nachricht deshalb ab, bevor der Befehl
  lief – auf iPad, iPhone und PC gleichermaßen. Beide Schemata nehmen `home` jetzt an.
- **Regressionstest `tests/test_ws_schemas.py`:** vergleicht, welche Befehle die Karte mit
  `home` aufruft, mit den Schemata im Backend. Ohne den Fix ist der Test rot (geprüft).

## 0.59.20b1 – 2026-11-06

### Behoben
- **`RK_VERSION` war in `cards/settings.js` nicht importiert.** Folge: `ReferenceError` beim
  Fehlerbericht, und alle Aufrufe der Debug-Spur starben still – deshalb war „Sichern" ohne
  jede Rückmeldung. Import ergänzt.
- **Wächter-Test `frontend/test/imports.test.mjs`:** prüft für jede Datei, dass benutzte
  `RK_*`-Konstanten auch importiert sind. Genau dieser Fehler wäre damit sofort aufgefallen.

## 0.59.19b1 – 2026-11-06

### Hinzugefügt
- **Die Karte kommt jetzt von einer eigenen View** statt als statische Datei: jede Anfrage
  steht mit Browser-Kennung, URL und Cache-Header in der Debug-Spur, und die Antwort trägt
  `Cache-Control: no-store`. Damit ist nachweisbar, welche Fassung Tablet und Rechner laden.

## 0.59.18b1 – 2026-11-06

### Hinzugefügt
- **Debug-Spur der Karte:** Die Karte meldet per WebSocket, was sie tut – geladene Version,
  Klick auf „Sichern"/„Diagnose"/„Fehler melden", Antworten, Fehler. Abrufbar über
  `raumklima/trace/list` und sichtbar im Entscheidungsprotokoll („Debug: …"). Nötig, weil auf
  dem iPad keine Browser-Konsole erreichbar ist.
- **Karten-URL mit Inhalts-Hash** (`?v=0.59.18b1-<hash>`): Safari hielt die alte Karte trotz
  Versionswechsel; mit geändertem Hash ist es für den Browser eine andere Datei.

## 0.59.17b1 – 2026-11-06

### Behoben
- **`raumklima/export/link` warf einen Fehler**, weil das Protokoll über `hub.log.add(...)`
  geschrieben wird, nicht über `hub.log(...)`. Der Befehl antwortete mit `unknown_error`, die
  Karte bekam keinen Link. Jetzt kommt die Antwort mit Link, Datei und Protokollzeile.

## 0.59.16b1 – 2026-11-06

### Behoben
- **Der neue Befehl `raumklima/export/link` war nicht registriert** – die Karte fragte ihn an,
  Home Assistant antwortete `unknown_command`, deshalb blieb „Sichern" ohne Wirkung. Jetzt ist er
  in `async_register_websocket` eingetragen (0.59.15b1 war unvollständig).

## 0.59.15b1 – 2026-11-06

### Behoben
- **Sichern und Diagnose auf iPad und in der HA-App: jetzt als Datei vom Server.** Statt eines
  Downloads aus dem Browser (den iOS und WKWebView verwerfen) erzeugt die Integration die Datei
  selbst und gibt einen echten Link aus: `/api/raumklima/export/<Zufallsschlüssel>`, 15 Minuten
  gültig, mit `Content-Disposition: attachment`. Der Dialog hat damit „Datei laden" als ersten
  Knopf; ein Tipp darauf speichert überall.
- **Statuszeile im Dialog** statt Toast hinter dem abdunkelnden Hintergrund.
- **Kein Neuzeichnen, solange der Dialog offen ist** – ein Tipp auf „Teilen"/„Kopieren" ging
  vorher verloren, wenn parallel ein Sensorwert eintraf.
- **Kopieren mit Rückfall:** wenn `navigator.clipboard` blockt, wird das Textfeld markiert und
  `execCommand("copy")` versucht; erst danach die ehrliche Meldung.
- **Protokollspur:** „Sicherung bereitgestellt" im Entscheidungsprotokoll – daran ist ablesbar,
  ob die Karte im Browser den neuen Stand geladen hat.

## 0.59.14b1 – 2026-11-06

### Behoben
- **„Sichern", „Diagnose" und „Fehler melden" gingen auf iPad und in der HA-App nicht.**
  Ursache: Der Download startete erst nach einem `await`, und ein Tab wurde per `link.click()`
  geöffnet – beides verwerfen iPad-Safari und die HA-App (WKWebView) ohne Rückmeldung.
  Jetzt öffnet sich ein Dialog mit echten Knöpfen: **Teilen** (iPhone/iPad: „In Dateien sichern"),
  **Speichern** (Rechner), **Kopieren** und bei Fehlermeldungen ein echter **GitHub-Link** samt
  Textfeld zum Prüfen. „Kopieren" meldet ehrlich, wenn der Browser es blockt, statt es zu behaupten.

## 0.59.13b1 – 2026-11-06

### Behoben
- **Schimmelschutz heizte gegen jede Vernunft.** Mit 24-h-Mittel und kaltem Wetter forderte die
  Rechnung nachts 24–25 °C (Küche und Bad standen live bei 24,5 °C, Ventile 94–100 %, ohne das Ziel
  zu erreichen) und löste dadurch Fehlalarme „Raum wird nicht warm" aus. Jetzt gelten drei Bremsen:
  - **Offenes Fenster hat Vorrang** – kein Feuchte-Boden, und die Lüftzeit zählt nicht ins Mittel.
  - **Stundenbudget** – angehoben wird erst ab 2 h kritischer Wandfeuchte in 24 h; eine Stunde
    nach dem Duschen ist kein Schimmelrisiko.
  - **Deckel** – höchstens Wunsch + 2,5 K, nachts +1,5 K; je Raum einstellbar (0–6 K, 0 = aus).
    Greift der Deckel, rät die Karte zum Lüften statt zu heizen.
- „Raum wird nicht warm" wird bei gedeckeltem Feuchte-Boden nicht mehr gemeldet (kein Gerätefehler).

### Hinzugefügt
- Attribute `mold_capped` und `mold_risk_hours` (Stunden kritischer Wandfeuchte in 24 h).
- Einstellung „Höchstens anheben um" beim Schimmelschutz.
Sammelstelle für den nächsten Release. Hier landen Änderungen, bis sie zu einer Version
zusammengefasst werden – nicht jede Korrektur braucht sofort ein Release.

### Behoben
- **Ventilstellung nach dem Start schneller da** (#15): Der Sensor wurde bisher erst beim nächsten
  Abgleich (bis 10 Minuten) nachgetragen. Jetzt wird in den ersten 20 Minuten alle 30 Sekunden
  nachgesehen und der Nachlauf beendet sich selbst, sobald der Sensor gefunden ist.

## 0.59.12b1 – 2026-11-05

### Hinzugefügt
- **Feuchtequelle erkennen:** steigt die Feuchte über Stunden trotz laufender Heizung, meldet Raumklima
  das – und unterscheidet „lüften statt heizen" (Außenluft trockener) von „Feuchtequelle im Raum"
  (Außenluft feuchter: Wäsche, Duschen, viele Personen). Neue Meldeart „Feuchtequelle" zum Abwählen.
- **Bauart je Raum:** Außenecke / Außenwand / innenliegend / wie die Wohnung. Bestimmt den fRsi-Wert und
  damit, wie viel Schimmelschutz ein Raum wirklich braucht.
- **Anzeige des Zuschlags:** „Schimmelschutz +2,0 °C auf 22,5 °C · 63 % Feuchte im Tagesmittel" am Raum.
- **Funkbefehle je Thermostat gezählt** (gesamt und Wiederholungen), im Wochenbericht in der
  Zuverlässigkeitstabelle – macht Batterie- und Funkprobleme sichtbar.
- **Benutzername im Protokoll:** Änderungen von Hand nennen den Home-Assistant-Benutzer.
- Neue Attribute `mold_min`, `mold_rh`, `rf_sent`, `rf_retries`.

### Hinweis
- Vorabversion: erscheint in HACS nur mit „Beta-Versionen anzeigen".

### Hinzugefügt
- **Beta-Kanal:** Versionen mit `b` am Ende (`0.60.0b1`) erscheinen als Vorabversion ohne PDFs;
  stabile Releases bleiben unverändert und weiterhin „latest". In HACS über **Neu herunterladen →
  Beta-Versionen anzeigen** wählbar (Doku in allen drei Sprachen).
- Version auf Seite 1 der deutschen und französischen Doku-Startseite (fehlte dort ganz; ein Test
  verhindert jetzt, dass die vier Startseiten auseinanderlaufen).

### Hinzugefügt
- Übersicht nennt den Grund, wenn eine Regel das Ziel setzt: „Schimmel 22,5° · Wunsch 19,0°"
  statt „Ziel 22,5° · Wunsch 19,0°" (auch Zeitplan, Boost, Ruhezeit, Abwesenheit, Vorheizen,
  Sonne, Frost, Ventilpflege, Heizpause) – mit EN/FR-Texten.

## 0.59.11 – 2026-11-05

### Behoben
- **Schimmelschutz heizte zu stark und zappelte.** Seit 0.59.5 gilt der Feuchte-Boden überall – gerechnet
  wurde aber mit der *momentanen* Feuchte. Eine Nacht im Schlafzimmer oder Kochen in der Küche hob das Ziel
  um mehrere Grad (im Test: Schlafzimmer mit Wunsch 14,5 °C auf 21,7 °C, Küche auf 22,9 °C), und alle 10
  Minuten ging ein neuer Zehntelgrad-Sollwert ans Thermostat (Funk, Batterie). Jetzt zählt das **Mittel des
  Wasserdampfs der letzten 24 Stunden** – DIN 4108-2 und Schimmelwachstum hängen an anhaltender Feuchte, nicht
  an Spitzen. Der Boden liegt in 0,5-°C-Schritten, steigt sofort und sinkt erst mit 0,7 °C Abstand. Der
  Verlauf übersteht Neustarts. Mit echten Daten der Testwohnung: Schlafzimmer 21,5 → 17,0 °C, Küche 22,3 →
  21,5 °C; dauerhaft feuchte Räume bleiben geschützt.

## 0.59.10 – 2026-11-05

### Behoben
- **Raumtyp ließ sich nicht wirksam ändern.** Bisher blieben die alten Absenkwerte stehen, weil sie beim
  Speichern der Einstellungen als feste Werte abgelegt worden waren – der neue Typ änderte nur die
  Wunschtemperatur, wenn sie leer war. Jetzt gilt beim Typwechsel: Werte, die noch dem Standard des alten
  Typs entsprechen, werden auf den neuen Standard umgestellt; selbst eingetragene Werte bleiben erhalten.
  Gilt für die Karte und für den Optionen-Dialog der Integration.

## 0.59.9 – 2026-11-05

### Neu
- **Vier neue Raumtypen** (Auswahl beim Raum): **Arbeitszimmer**, **Gästezimmer**, **Flur**, **Sportzimmer**.
  Jeder bringt eigene Standardwerte für Wunschtemperatur, Absenkung, Mindesttemperatur beim Lüften und
  Feuchte-Grenze mit – Tabelle in der Referenz (de/en/fr), Quellen Umweltbundesamt und co2online/DIN 4108-2.
  Arbeitszimmer, Gästezimmer, Flur und Sportzimmer senken außerdem automatisch ab, wenn sie leer sind
  (mit mmWave-Melder), weil man dort nicht dauerhaft sitzt.

## 0.59.8 – 2026-11-05

### Neu
- **Außerhalb der Zeitfenster (Issue #10):** Wer nur Heizphasen einträgt, konnte bisher nicht sagen, was
  dazwischen gilt – es war immer die Wunschtemperatur. Jetzt wählbar je Raum: *Wunschtemperatur*
  (Standard, wie bisher), *kurz weg*, *länger weg* oder *Sicherung* (Frostschutz). Vorheizen vor einem
  Fenster bleibt bestehen, der Schimmelschutz bleibt Boden darüber.

## 0.59.7 – 2026-11-05

### Behoben
- **„Bitte lüften – Luftfeuchte 39 %“ bei trockener Luft:** Auslöser war Feinstaub (PM2,5), im Text stand aber
  die Feuchte-Vorlage – es gab schlicht keine Feinstaub-Meldung. Jetzt heißt es „🫧 Wohnzimmer: Luft belastet –
  Feinstaub 46 µg/m³ …“.
- **Feinstaub löst nicht mehr sofort aus:** Wie bei der Feuchte gilt eine **Verzögerung von 15 Minuten** über
  35 µg/m³. Eine Kerze, ein Toaster oder Staubsaugen reicht damit nicht mehr für einen Push; echter Rauch schon.

## 0.59.6 – 2026-11-05

### Neu
- **Mindestdauer Lüften einstellbar:** Standard bleibt die Automatik (60 % der empfohlenen Dauer,
  mindestens 4 Minuten), jetzt aber je Raum fest wählbar (0–30 min) – *Einstellungen → Raum → Lüften*.
- **Schimmelschutz in drei Stufen:** *Streng nach DIN* (Standard, darf über den Wunsch anheben),
  *Nur bis Wunsch* (hebt höchstens bis zur Wunschtemperatur) und *Aus* (kein Feuchte-Boden).
  Jede Stufe erklärt sich in der Einstellung selbst; die Doku (de/en/fr) beschreibt sie.

## 0.59.5 – 2026-11-05

### Behoben
- **Lüften war zu schnell „fertig":** Bisher galt die Luft nach zwei Minuten als ausgetauscht, sobald
  der Fühler unter der Feuchtegrenze lag – im Bad reichte ein kurzes Kippen. Jetzt gilt zusätzlich eine
  **Mindestdauer von 60 % der empfohlenen Lüftdauer (mindestens 4 Minuten)**, die sich nach der
  Außentemperatur richtet: bei 10 min Empfehlung sind es 6 min. Der Kälteschutz bricht weiterhin
  früher ab, wenn der Raum auskühlt.

## 0.59.4 – 2026-11-05

### Intern (Auswertung)
- **Schattenmodus Ventilöffnung:** Raumklima berechnet jetzt zusätzlich einen Soll-Öffnungsgrad
  (P-Regelung auf die Regelabweichung, Totzone 0,15 K, Mindesthub 8 %). Der Wert wird **nie
  geschrieben** – er steht nur in der Diagnose (`valve_shadow`) und als Tagesmittel in den
  Raumstatistiken (`valve_calc_pct_s`), damit sich berechnete und gemeldete Stellung vergleichen
  lassen. Keine Einstellung, keine Anzeige in der Karte. Grundlage für die Entscheidung, ob eine
  eigene Ventilregelung trägt (Roadmap: direkte/stufenlose Ventilsteuerung).

## 0.59.3 – 2026-11-05

### Dokumentation
- **Eigene Anleitung „Sprachsteuerung"** (de/en/fr, auch im Handbuch-PDF): welche Pipeline nötig ist,
  wie man einen KI-Agenten anbindet, wie „Raumklima" in der KI-Integration freigeschaltet wird, was man
  fragen kann – und warum Alexa, Siri und Google-Home-Lautsprecher diesen Weg nicht nutzen können.
  *(0.59.2 und 0.59.3 sind zusammen veröffentlicht – die Dokumentation steckt mit in 0.59.3.)*

### Behoben
- **Anwesenheit (#29):** Meldet keines der eingetragenen Handys einen Standort, steht das jetzt im
  Protokoll („Keine Ortung verfügbar – Standortfreigabe, VPN oder Zonenradius prüfen"), statt still
  abzusenken. Außerdem zählt ein direkt eingetragener Gerätetracker als Bewohner.

## 0.59.1 – 2026-11-05

### Behoben
- **Sprachsteuerung blieb auf Home Assistant 2026.10 stumm:** Werkzeug-Parameter werden dort mit
  ``probatio`` statt ``voluptuous`` beschrieben – die Werkzeuge wurden dadurch nicht nutzbar. Jetzt
  laufen beide Varianten, geprüft gegen 2026.2 und 2026.10.

## 0.59.0 – 2026-11-05

### Neu
- **Sprachsteuerung:** Mit einem KI-Agenten im Assistenten (ChatGPT, Google, Anthropic, Ollama) kennt
  Raumklima jetzt Werkzeuge für Räume und Werte – „Wie warm ist es im Bad?", „Muss ich im Wohnzimmer
  lüften?", „Stell das Schlafzimmer auf 18 Grad". Die Werkzeuge erscheinen automatisch in jeder
  Pipeline mit KI-Agent, ohne Einstellung. Anleitung in der Bedienung (de/en/fr).

### Sicherheit
- **Kein E-Mail-Login ohne Verschlüsselung:** Bisher wurde auch bei „ohne Verschlüsselung“ angemeldet –
  Benutzername, Passwort und der PDF-Bericht gingen dann im Klartext über die Leitung. Jetzt wird die
  Anmeldung in diesem Fall verweigert (mit Hinweis auf STARTTLS/SSL); der Prüfdialog meldet es ebenso.
  Zustandslose Relays im eigenen Netz (ohne Anmeldung) bleiben möglich.
- **Link-Schlüssel für PDF-Berichte laufen ab:** Ein geteilter Link gilt 30 Tage. Danach liefert er
  „nicht gefunden“; beim nächsten Teilen wird ein neuer Schlüssel erzeugt. Der Schlüssel verschwindet
  weiterhin mit dem Bericht selbst.

### Pflege
- **Dependabot** für Actions, Testumgebung und Karten-Abhängigkeiten (`.github/dependabot.yml`).
- **Wöchentlicher Test gegen die neueste Home-Assistant-Version** (`HA neueste Version`) – Brüche und
  Abkündigungen fallen vor dem Release auf, nicht danach.
- Alle Actions sind jetzt auf feste Commits gepinnt (vorher gemischt: Tags und Commits).
- Entwicklungsreste entfernt: `apply_fe.py` und `scripts/preview_deploy.sh` (enthielt interne Adressen).

### Behoben
- **Kopfzeile der Raumkarte bleibt an ihrem Platz:** Ein langer Raumname schob bisher das
  Fenstersymbol, den Status und den Boost-Knopf aus der Zeile (im Betrieb mit einem langen Raumnamen und
  zweizeiligem Status aufgetreten). Jetzt kürzt der Name mit „…“ (vollständiger Name als Tooltip), Fenstersymbol
  und Boost bleiben rechts daneben, und der Status steht in einer eigenen Zeile darunter – lange Texte
  brechen im Chip um, statt zu verrutschen.
- **Ventilstellung aus einer anderen Wohnung:** Bei mehreren Wohnungen in einer Installation konnte ein
  Raum die Ventilstellung eines gleichnamigen Geräts der anderen Wohnung anzeigen (ein Raum zeigte den
  Sensor des gleichnamigen Raums der anderen Wohnung). Jetzt muss der Sensor im selben Bereich liegen; passt keiner,
  bleibt die Anzeige leer – so wie bei Thermostaten, die keine Stellung melden (z. B. RWE VRCC).
- **Schimmelschutz gilt jetzt überall:** Zeitplan und Ruhezeit konnten einen feuchten Raum unter die
  Feuchte-Mindesttemperatur drücken, obwohl die Doku zusagt, dass der Schimmelschutz vorrangig bleibt.
  Jetzt greift er als Boden für jeden Zweig (außer Boost, Ventilpflege und Heizpause) und erscheint im
  Protokoll als Grund „Schimmelschutz – mindestens … nötig“. Auch in der Karte sichtbar.
- **Anzeigen verändern die Regelung nicht mehr:** `effective_target` und andere Anzeigen lesen den Plan
  nur noch (kein Boost-Ablauf mit Speichern, keine Frost-/Sonnen-Hysterese beim Anzeigen).
- **Wunschtemperatur aus der Karte wirkte nicht (#22):** Der neue Wert landete nur in den Einstellungen,
  der laufende Regler behielt seinen alten Sollwert – der Raum heizte weiter auf die alte Temperatur, bis
  er neu geladen wurde. Jetzt übernimmt der Raum den Wert sofort (auch wenn der Raumtyp den Standardwert
  mitbringt). Nebenbei: das Protokoll zeigte bei Änderungen „22,0 → 22,0", weil es den alten Wert erst
  nach dem Speichern las – jetzt steht dort der echte alte Wert.

## 0.58.0 – 2026-11-05

### Behoben
- **„Sichern" hat keine Datei erzeugt:** Der Download lief als Blob-Link, den manche Browser und die
  Home-Assistant-App stillschweigend verwerfen. Jetzt öffnet sich zuerst ein echter Speichern-Dialog
  (Chrome/Edge), sonst der klassische Download – und die Sicherung landet zusätzlich in der
  Zwischenablage. Jeder Schritt meldet sich in der Karte.
- **„Fehler melden" tat nichts:** Der Knopf rief `window.open` auf, was die Home-Assistant-App (Webview)
  verwirft – es passierte scheinbar nichts. Jetzt wird ein echter Link geöffnet und die Issue-Vorlage
  zusätzlich in die Zwischenablage gelegt, mit kurzer Rückmeldung in der Karte.
- **Reihenfolge im Dashboard ging verloren:** Ältere Layouts haben Raumnamen statt Entitäts-IDs gespeichert –
  die gepflegte Reihenfolge wurde dadurch ignoriert und es blieb alphabetisch. Beide Formen werden jetzt
  erkannt, damit „Schlafzimmer nach oben" auch ankommt.
- **Protokoll nennt Einstellungen beim Namen:** Statt `comfort_temperature: 22,0 → 20,5` steht dort jetzt
  „Wunschtemperatur: 22,0 → 20,5" (gleiches für Absenkung, Zeitplan, Präsenzmelder und weitere).
- **Wohnung hielt sich nach einem Neustart 30 Minuten für bewohnt:** Präsenzmelder, die beim Start noch
  „an" standen (wiederhergestellter Zustand), zählten als „gerade jemand gesehen" – der Nachlauf lief an,
  obwohl niemand da war. Jetzt zählt der Nachlauf nur, wenn ein Melder seit dem Start tatsächlich „an"
  gemeldet hat. Handy-Ortung ist davon unberührt.

## 0.57.0 – 2026-11-05

### Neu
- **Eigene Wetterstation als Außentemperatur-Quelle (#21):** In *Einstellungen → Heizsaison & Heizgrenze*
  lässt sich unter „Außentemperatur von" ein eigener Fühler wählen; die Vorhersage kommt weiterhin vom
  Wetterdienst. Fällt der Fühler aus oder ist er nicht verfügbar, gilt automatisch wieder der Wetterdienst.

### Behoben
- **Karte zeigte „Konfigurationsfehler" (#19):** Der neue Knopf „Wiederherstellen" hat das Datei-Feld über
  eine Elementliste statt über das Element selbst gesucht – dadurch brach das Zeichnen der
  Einstellungen-Karte ab, sobald 0.56.0 installiert war. Behoben, dazu ein Rauchtest, der die
  Einstellungen-Karte ohne Browser zeichnet (`frontend/test/settings-smoke.test.mjs`).

## 0.56.0 – 2026-11-05

### Neu
- **Einrichtungs-Checkliste:** Einstellungen → Erste Schritte zeigt, welche Angaben noch fehlen
  (Bewohner, Empfänger, Wetterquelle, Raum mit Thermostat, Fensterkontakt, Zeitplan) und wo man sie
  einträgt; zwei optionale Punkte (Präsenzmelder, Sturmschwelle) sind als optional markiert.
- **Einstellungen sichern und wiederherstellen:** Kopfzeile der Einstellungen → Sichern schreibt alle
  Einstellungen als JSON-Datei (ohne Zugangsdaten), Wiederherstellen spielt sie zurück. Räume werden über
  ihren Namen zugeordnet, unbekannte Räume und fremde Felder werden gemeldet bzw. ignoriert.

### Behoben
- **Falsche Meldung „Empfänger fehlt“ (#19):** Die Gesundheitsprüfung hat Empfänger nur als Dienst
  gesucht – notify-Entitäten (Alexa Devices) galten dadurch als verschwunden, obwohl sie vorhanden
  waren. Jetzt zählen Dienste **und** Entitäten; gemeldet wird nur, was wirklich fehlt oder nicht
  verfügbar ist. Die Warnstufe heißt außerdem „Warnung“ statt „Prüfen“ – das Label sah aus wie ein
  Knopf, auf den man tippen kann.

### Geprüft
- **Home Assistant 2026.11.0:** Integration startet, Entitäten werden angelegt, WebSocket-Befehle und
  Karte funktionieren, keine Fehler im Log. Die neuen Abkündigungen (step_id in Flow-Ergebnissen,
  DeviceInfo als Dataclass, Config-Entry-Funktionen ohne Rückgabewert) betreffen uns nicht.

## 0.55.0 – 2026-11-04

### Neu
- **Zeitplan von einem anderen Raum übernehmen:** Unter Einstellungen → Zeitplan gibt es je Raum die Zeile
  Zeitplan von. Damit nutzt ein Raum die Zeitfenster eines anderen (z. B. Wohnzimmer und Esszimmer abends
  gleich) – gepflegt wird an einer Stelle, Änderungen gelten überall mit. Geteilt wird nur eine Ebene,
  damit keine Ketten oder Ringe entstehen; ohne Auswahl gilt wie bisher der eigene Zeitplan.
- **Nutzung lernen (Vorschlag):** Räume mit Präsenzmelder zählen je Wochentag und Viertelstunde, wann sie
  belegt sind (vier Wochen, nur ja/nein – kein Personenbezug). Im Reiter Lernen steht daraus ein Vorschlag
  wie Mo–Fr 08:00–11:30. Angewendet wird nichts automatisch: ein Zeitfenster legst du selbst an.

## 0.54.0 – 2026-11-04

### Neu
- **Sturm- und Regenwarnung:** Raumklima liest Böen und Regen aus der Wettervorhersage der Wohnung. Ist für
  die nächsten sechs Stunden Sturm (Standard ab 70 km/h) oder Starkregen (ab 8 mm/h) angekündigt **und**
  steht ein Fenster offen, kommt eine Warnung mit Uhrzeit und den betroffenen Räumen – einmal pro Ereignis
  und auch in der Ruhezeit, weil sie dringend ist. Schwellen und Schalter: Einstellungen → Allgemein →
  Benachrichtigung.
- **Bettzeit aus dem Präsenzmelder:** Ist ein Raum vom Typ Schlafzimmer mit eigenem Präsenzmelder 20 Minuten
  belegt, gilt die Bettzeit als erkannt (Ruhezeit, gelernte Schlafenszeit) – zusätzlich zu Lichtsignalen und
  Nachtlüften. Der Melder entscheidet also, ob die Funktion genutzt wird.

## 0.53.0 – 2026-11-04

### Neu
- **Sprachsteuerung (Assist) findet die Räume:** Beim Start werden die Raum-Entität und alle Sensoren und
  Schalter des Raums dem Home-Assistant-Bereich zugeordnet (Thermostat → Fensterkontakt → Fühler →
  Bereich mit gleichem Namen). Damit funktionieren „Wohnzimmer auf 22 Grad" und „Wie warm ist es im Bad?"
  ohne Zusatzarbeit. Eine selbst gesetzte Zuordnung wird **nie** überschrieben.

## 0.52.0 – 2026-11-04

### Neu
- **Knopf „Fehler melden"** in den Einstellungen: öffnet ein neues GitHub-Issue mit Raumklima-Version,
  Home-Assistant-Version, Anzahl der Räume und den Thermostat-Modellen. Bewusst **ohne** Raumnamen,
  Entitäts-IDs oder Zugangsdaten; im Text steht, wie die Diagnose-Datei angehängt wird.
- **Issue-Vorlagen** im Repository: „Fehler melden", „Idee oder Wunsch" und „Mein Thermostat läuft /
  läuft nicht" (Erfahrungsbericht für die Geräteliste).
- **Probleme in den HA-Reparaturen:** schwache Batterie, nicht erreichbarer Fühler und nicht erreichbares
  Thermostat erscheinen zusätzlich unter *Einstellungen → Reparaturen* – je Raum eine Meldung, die
  verschwindet, sobald die Ursache behoben ist.

## 0.51.4 – 2026-11-04

### Geändert
- **Kachel heißt „Ventil" statt „Ventil Ø"**, wenn nur ein Gerät eine Ventilstellung liefert. Das „Ø"
  erscheint erst, wenn wirklich mehrere Ventile gemittelt werden – sonst wirkte der Wert wie ein
  Durchschnitt, obwohl er der Einzelwert ist (Issue #11).

## 0.51.3 – 2026-11-04

### Behoben
- **Falsches „Ventil": Rollladen-Position wurde als Ventilstellung angezeigt** (Issue #11). Die
  automatische Suche akzeptierte jedes Prozent-Signal mit „position" im Namen und erwischte deshalb
  den Positionsgeber eines Rollladenaktors im selben Raum. Jetzt zählt „position" nur noch bei einem
  Gerät, das auch ein Thermostat ist; zuerst werden die Heizkörper-Thermostate des Raums durchsucht.
  Lieber keine Ventilanzeige als eine fremde.

## 0.51.2 – 2026-11-04

### Behoben
- **„Fertig gelüftet" nannte nach CO₂-Lüften wieder die Luftfeuchte:** Der Grund wurde nur im
  Arbeitsspeicher gemerkt. Lag zwischen „bitte lüften" und dem Öffnen des Fensters ein Neustart, war
  er weg. Jetzt wird der Grund beim Öffnen aus den Messwerten bestimmt (Feinstaub vor CO₂ vor Feuchte)
  und im Raum gespeichert; der Text passt auch nach einem Neustart.
- **Unlesbare Einstellungen bei Themes mit transparentem Kartenhintergrund** (z. B. Frosted Glass):
  An drei Stellen wurden Vorder- und Hintergrundfarbe getauscht – bei `card-background-color:
  transparent` wurde die Schrift dadurch unsichtbar (aktiver Reiter, Knopf „Geräte & Technik ändern",
  Speicher-Meldung). Diese Elemente nutzen jetzt eigene, immer lesbare Farben.

## 0.51.1 – 2026-11-04

### Neu
- **notify-Entitäten als Empfänger** (Issue #19): Die offizielle Alexa-Devices-Integration stellt keine
  `notify.<dienst>`-Dienste bereit, sondern `notify.<name>`-**Entitäten** (z. B. „…_durchsagen",
  „…_sprechen"). Beide Formen stehen jetzt in der Empfänger-Auswahl; Entitäten werden über
  `notify.send_message` angesprochen, echte Dienste wie bisher. Damit sind Alexa Devices und Sonos
  ohne Zusatzintegration nutzbar.

## 0.51.0 – 2026-11-04

### Behoben
- **„Gäste gelten für" zeigte leere Chips:** Die Raumliste kam aus dem falschen Datenbestand
  (Konfigurationsliste statt Räume der Wohnung) und enthielt weder Name noch Kennung – dadurch
  blieben alle elf Chips leer und ließen sich keinem Raum zuordnen. Jetzt erscheinen die Räume
  der aktuellen Wohnung mit Namen; gespeichert wird die Raum-Kennung, die die Zentrale erwartet.

## 0.50.1 – 2026-11-04

### Geändert
- Der Filter greift nur für **Lüft-Hinweise** (bitte lüften / schließen / fertig). Berichte,
  Heizsaison- und Ausfallmeldungen kommen weiterhin auch bei Abwesenheit an.

## 0.50.0 – 2026-11-04

### Neu
- **Hinweise nur an anwesende Personen** (Allgemein → Benachrichtigung, Standard an): „Bitte lüften",
  „Fenster schließen" und „fertig gelüftet" gehen nur noch an Empfänger, deren Person laut Ortung
  zu Hause ist. Wer 80 km entfernt ist, wird nicht mehr gefragt, ob er lüften kann.
  Dringende Meldungen (Fenster offen bei Abwesenheit, Frost, Thermostat-Ausfall) gehen weiter an alle.
  Nicht zuordenbare Empfänger (Gruppen, E-Mail, Fremddienste) bleiben unberührt.
  Ist niemand der Empfänger zu Hause, wird der Hinweis übersprungen und im Protokoll vermerkt.

## 0.49.5 – 2026-11-04

### Geändert
- Die Option *Nur wenn jemand im Raum war* erscheint nur noch bei Räumen, denen ein Präsenzmelder
  zugeordnet ist. Ohne Melder war sie wirkungslos und damit nur verwirrend.

## 0.49.4 – 2026-11-04

### Behoben
- **„Fertig gelüftet" nannte den falschen Grund:** Wurde wegen CO₂ gelüftet, kam hinterher
  „Luftfeuchte wieder …". Jetzt richtet sich der Text nach dem Grund (CO₂, Feinstaub, Feuchte).
- **Keine „bitte lüften"-Hinweise in leeren Räumen:** Neue Option *Lüften ohne Erinnerung → Nur wenn
  jemand im Raum war* (Standard an). Hat der Raum einen Präsenzmelder und ist nachweislich leer,
  entfällt der Hinweis — unabhängig davon, was die Wohnungs-Anwesenheit sagt.

## 0.49.3 – 2026-11-04

### Behoben
- **Zwei Raumkarten verschwanden komplett** (zwei Räume mit Batteriesensor): Der Batterie-Hinweis
  aus 0.49.0 nutzte `esc`, das in dieser Datei nicht importiert war. Nur Räume **mit** einem
  Batteriesensor liefen in den Fehler – deshalb fehlten genau diese beiden Karten, auf allen Geräten.
- **Eine Karte kann nicht mehr still verschwinden:** Schlägt das Zeichnen fehl, zeigt die Karte jetzt
  eine sichtbare Fehlermeldung mit Ursache, statt leer zu bleiben.

### Tests
- Neuer Rauchtest für die Raumkarte (Batterie, Überwachungsraum, offenes Fenster) – hätte diesen
  Fehler gefunden.

## 0.49.2 – 2026-11-04

### Behoben
- **Lange Statuszeilen liefen aus der Karte heraus** (iPad und Handy). Der Zusatz „Thermostat 17,0°
  (Abgleich -0,9°)" saß im Status-Chip und schob ihn über den Rand. Er steht jetzt in einer eigenen,
  gekürzten Zeile darunter (mit Tooltip), die Kopfzeile darf umbrechen, und der Chip wird bei sehr
  schmalen Karten beschnitten statt herauszuragen.

## 0.49.1 – 2026-11-04

### Behoben
- **Klick auf die Messwert-Kacheln öffnet den Verlauf.** Bisher führte „Feuchte" auf den
  Benachrichtigungs-Schalter (deshalb die An/Aus-Karte), CO₂, Feinstaub, Ventil, Außen und
  Heizkörper reagierten gar nicht. Jetzt öffnet jede Kachel die zugehörige Sensor-Entität mit
  Verlauf – bei fehlendem Sensor bleibt die Kachel ohne Klick.

## 0.49.0 – 2026-11-04

### Neu
- **Zeitplan überschreiben (Wunsch aus der Community):** Stellst du die Temperatur von Hand – in der
  Karte, in Home Assistant oder über Alexa –, pausiert ein laufender Zeitplan für eine einstellbare
  Zeit (Standard 120 Minuten), danach gilt wieder der Plan. Einstellung je Raum unter *Zeitplan →
  Zeitplan überschreiben*, 0 schaltet es aus. Damit braucht es keine simulierte Anwesenheit mehr.
- **Batteriestand auf der Raumkarte:** Ist eine Batterie im Raum unter 20 %, zeigt die Karte ein
  Warnsymbol mit Prozentwert (schwächstes Gerät). Die Meldung nennt zusätzlich das Gerät.

## 0.48.2 – 2026-11-04

### Behoben
- **Räume, deren Wunsch schon auf dem Absenkwert liegt, melden jetzt „abgesenkt".** Bisher stand dort
  „erreicht", weil es rechnerisch nichts zu senken gab – bei Abwesenheit war das missverständlich
  (z. B. Sportzimmer 18,0 °C Wunsch = 18,0 °C Absenkung). Zeitplanfenster haben weiter Vorrang.

## 0.48.1 – 2026-11-04

### Behoben
- **Diagnose unterscheidet Dienste und Entitäten:** `notify.*`-Empfänger stehen nicht in `hass.states`
  und wurden deshalb als „fehlt" gelistet, obwohl der Dienst einwandfrei funktioniert. Jetzt gibt es
  einen eigenen Block `services` mit `exists`-Prüfung; „nicht verfügbar" meint nur noch echte
  Entitäten. Zusätzlich getrennt: `unknown` (unbenutzte Knöpfe, Kalibrier-Entitäten).

## 0.48.0 – 2026-11-04

### Neu
- **„Gäste da" gilt nur für ausgewählte Räume** (#17): In den Einstellungen der Wohnung stehen unter
  dem Schalter alle Räume als Chips – ausgewählt werden nur die, die bei Besuch nicht abgesenkt
  werden. Ohne Auswahl gilt sie wie bisher für die ganze Wohnung. Die Liste kommt dynamisch aus den
  angelegten Räumen.
- **Schnellere Abfrage je Raum** (#11): Option für träge Geräte wie Homematic – Raumklima fragt das
  Thermostat dann alle zwei Minuten aktiv ab, statt auf die nächste Meldung zu warten. Kostet Funk
  und Batterie, deshalb standardmäßig aus.

### Behoben
- **Fehlender Empfänger wird erkannt:** Zeigt die Empfängerliste auf einen `notify`-Dienst, den es
  nicht mehr gibt, erscheint ein Hinweis „Empfänger fehlt" – vorher liefen Meldungen still ins Leere.

## 0.47.0 – 2026-11-03

### Neu
- **Lüften ohne Erinnerung** – drei Wege, dem alle-fünf-Minuten-„bitte schließen" zu entkommen:
  - **Dauerlüftung ab X Minuten** (Standard 20, 0 = aus): danach keine Pushs mehr, Status wechselt
    auf „Dauerlüftung", die Heizung bleibt aus, bis das Fenster zu ist. Optional eine einzige stille
    Erinnerung nach 90 Minuten.
  - **Lüftfenster je Raum**: frei definierbare Zeiten (mit Wochentagen), in denen nicht erinnert wird –
    z. B. Training morgens von 04:45 bis 06:30.
  - **Gewohntes Lüften lernen**: Öffnungsvorgänge werden mit Wochentag und Viertelstunde gemerkt;
    dreimal im gleichen Raster innerhalb von vier Wochen gilt als gewohnt, dort wird nicht mehr
    erinnert. Sichtbar in den Einstellungen, nie automatisch scharf geschaltet.
- In der Raumkarte steht bei diesen Fällen jetzt „Dauerlüftung", „Gewohntes Lüften" oder
  „Geplantes Lüften" statt „bitte schließen".

### Behoben
- **Snooze und „Stumm" überleben einen Neustart** – vorher kamen die Erinnerungen nach einem
  HA-Neustart sofort wieder.

## 0.46.2 – 2026-11-03

### Behoben
- **Wetterbericht im Verlauf nahm irgendeinen Anbieter.** Die Übersicht folgte ab 0.46.1 der
  Einstellung, der Wetterbericht im Reiter *Verlauf* aber noch der ersten gefundenen Wetter-Entität –
  auf einem System mit mehreren Anbietern war das eine ganz andere Quelle. Jetzt gilt auch dort die
  Wetterquelle der Wohnung.

## 0.46.1 – 2026-11-03

### Behoben
- **Die Übersicht folgt jetzt der Wetterquelle aus den Einstellungen.** Bisher zeigte sie die
  Wetter-Entität, die beim Anlegen des Dashboards hineingeschrieben wurde – eine spätere Änderung
  unter *Einstellungen → Wetterquelle* kam dort nie an. Jetzt gilt die Einstellung der Wohnung,
  die Kopie im Dashboard dient nur noch als Rückfall.
- **Keine falsche Warnung „Thermostat arbeitet nach eigenem Zeitplan“ mehr** bei Geräten, die
  Raumklima selbst über `comfort_temperature` ansteuert (Tuya TRV602Z): Deren Systemmodus heißt
  zwar „auto“, regelt aber auf unsere Zahl. Vorher stand dadurch in jedem Raum „Problem“.

### Dokumentation
- Diagnose-Datei beschrieben (FAQ und Handbuch, de/en/fr).

## 0.46.0 – 2026-11-03

### Neu
- **Diagnose-Datei mit allem, was zur Fehlersuche nötig ist.** Erreichbar über
  *Einstellungen → Geräte → Raumklima → Diagnose herunterladen* und über den neuen Knopf
  **Diagnose** in der Karte. Inhalt: Umgebung (Versionen, Sprache, Zeitzone), Wohnungs-Zustand,
  jeder Raum mit Konfiguration und Live-Werten, die **Rohzustände aller beteiligten Entitäten**
  inklusive Attribute, die letzten 50 Entscheidungen und die letzten 500 Log-Zeilen der
  Integration. Zugangsdaten und Koordinaten werden redigiert – auch im Fließtext.
- **Log-Ringpuffer:** Die Integration hält ihre letzten Log-Zeilen selbst im Speicher (max. 500).
  Damit braucht niemand mehr `logger: debug` in der `configuration.yaml`, um einen Fehler zu melden.

### Behoben
- **Status „erreicht", obwohl geheizt wird**, bei Geräten ohne `hvac_action`, `running_state` und
  Ventilstellung (Aqara E1, Homematic-Wandthermostat): Der Zustand wird jetzt aus der Nachfrage
  abgeleitet (Raumfühler gegen wirksamen Sollwert, 0,3 K). Regelung unverändert. (#18, #11)
- **„Fühler ausgefallen" nach einem Neustart:** Ein gültiger Entitätszustand genügt jetzt; der
  gemerkte Messwert ist nicht mehr Bedingung. (#10)
- **Drehen am Wandthermostat wird übernommen**, auch wenn der Sollwert-Ausgleich läuft – beim
  Zurückrechnen wird der gelernte Versatz herausgerechnet. (#11)

## 0.45.4 – 2026-11-03

### Behoben
- **Einstellungen wieder in voller Breite:** 0.45.3 hatte den Reiter auf ein Raster mit einer Spalte
  gestellt (`max_columns: 1`) – das ist in Home Assistant eine einzige schmale Spalte, nicht die volle
  Breite. Jetzt dasselbe Raster wie die Räume-Ansicht (3 Spalten, Karte über alle).

## 0.45.3 – 2026-11-03

### Behoben
- **Einstellungen sind jetzt genau so breit wie die Übersicht:** Der Reiter war ein Panel-View, alle
  anderen sind Sections-Views – dadurch war die Karte schmaler und anders eingerückt. Jetzt gleicher
  View-Typ und volle Breite.

## 0.45.2 – 2026-11-03

### Geändert
- **Einstellungen so breit wie die Übersicht:** Die Begrenzung auf 1500 px ist entfallen, die
  Innenabstände entsprechen jetzt denen der anderen Karten. Damit stehen alle Karten bündig.

## 0.45.1 – 2026-11-03

### Behoben
- **Abgleich kommt jetzt auch ohne neue Messwerte an:** Bei Kalibrierart „target“ sendet Raumklima den
  Sollwert alle 10 Minuten neu (bisher nur beim Eintreffen einer Messung). Melden die Livisi-/HMIP-Geräte
  lange nichts, blieb der unkompensierte Sollwert sonst stehen.

## 0.45.0 – 2026-11-03

### Behoben
- **Abgleich dauerhaft statt nur im Messmoment (Livisi/HMIP):** Der Versatz zwischen Thermostat- und
  Raumfühler wird jetzt gelernt, geglättet und **gespeichert**; er wirkt bei jedem Schreibvorgang auf den
  Sollwert. Bisher wurde er nur berechnet, wenn gerade ein Messwert eintraf – meldeten die batteriebetriebenen
  Fühler danach lange nicht, blieb der unkompensierte Sollwert stehen und der Raum heizte über das Ziel.
  Beim ersten Wert wird der Versatz direkt übernommen, danach mit 30 % nachgeführt; unplausible Werte
  (über 6 K) werden ignoriert, der Versatz ist auf ±4 K begrenzt.
- Der gelernte Versatz steht als Attribut `offset_auto` am Raum und in der Kachel „Abgleich“.

## 0.44.1 – 2026-11-03

### Geändert
- **Schlafenszeiten ohne Tabelle:** gelernte Bettzeit, Aufstehzeit und Ruhezeit stehen jetzt als Zeilen
  mit Chips (werktags, Wochenende) – damit ist die letzte Tabelle in den Einstellungen entfallen.

## 0.44.0 – 2026-11-03

### Neu
- **Der Lernbereich hat Unterreiter** – je nach Ebene mit passendem Inhalt:

  **Raum:** *Übersicht* (Aufheizrate, Vorheizen, Zuverlässigkeit, aktuelle Entscheidung) ·
  *Entscheidungen* · *So rechnet es*

  **Wohnung:** *Schlafen & Anwesenheit* (gelernte Bett-/Aufstehzeiten, Anwesenheitsprofil, Vorschlag) ·
  *Entscheidungen* · *So rechnet es*

- **Reiter „Entscheidungen“:** Zeitraum (heute / 7 / 14 Tage), Bereich (Heizen, Lüften, Anwesenheit,
  Gesundheit), Kennzahlen (Anzahl, Zieltemperatur geändert, Lüftungen) und ein Verlauf mit Zeit, was
  passiert ist und warum. Eine Zeile antippen zeigt die vollständige Begründung und die mitgelieferten
  Messwerte. Auf Wohnungsebene kommt eine Raumauswahl dazu.

- **„So rechnet es“:** erklärt in Alltagssprache, woher Aufheizrate, Vorheizen, Schlafzeiten und
  Anwesenheitsprofil kommen – und wo die Grenzen liegen.

## 0.43.0 – 2026-11-03

### Neu
- **Feinstaub (PM2,5) als Messgröße:** Ein Raum kann einen PM2,5-Fühler bekommen. Ab **35 µg/m³**
  schlägt Raumklima „Bitte lüften“ vor (Grund `pm25`), als ausgetauscht gilt die Luft unter
  **15 µg/m³**. Der Wert erscheint als eigene Kachel in der Raumkarte und bei Überwachungsräumen.
  Wird beim Anlegen eines Überwachungsraums mit abgefragt.

## 0.42.4 – 2026-11-03

### Geändert
- **Thermostat-Abweichung wird erklärt:** Steht am Gerät ein anderer Sollwert als im Raumziel, zeigt
  der Hinweis jetzt auch den Abgleich – z. B. „Thermostat 16,5° (Abgleich +1,6°)“. Damit ist klar,
  dass 18,0 − 1,6 = 16,4 gewollt ist und nicht zwei Systeme gegeneinander arbeiten.

## 0.42.3 – 2026-11-03

### Behoben
- **Überwachungskarte zeigt keinen Heizkörper mehr:** Die Kachel „Heizkörper –" ist bei Räumen ohne
  Thermostat entfallen.
- **Klick auf eine Überwachungskachel öffnet nichts mehr:** Seit die große Karte im Raster steht, war
  die zusätzliche Detailansicht doppelt (und ohne eigene Gestaltung). Die Kachel ist reine Anzeige.

## 0.42.2 – 2026-11-03

### Behoben
- **„Fehler: rkLayoutChanged is not defined“ beim Speichern der Darstellung:** Die Funktion war
  vorhanden, aber im Einstellungs-Modul nicht importiert. Speichern von Reihenfolge, Größe und Farbe
  funktioniert wieder.

## 0.42.1 – 2026-11-03

### Neu
- **Versionsstand in der Übersicht:** unter der Räume-Zeile steht klein „Raumklima 0.42.1“ – so ist
  ohne Umweg erkennbar, welcher Stand läuft (hilft bei Cache-Fragen und Fehlermeldungen).

## 0.42.0 – 2026-11-03

### Neu
- **Vorschlag aus dem Anwesenheitsprofil:** Sobald eine Woche erfasst ist, zeigt der Lernbereich die
  typische Anwesenheitszeit („17:00 bis 22:30 · Wochenende ab 10:00"). Daraus folgt: Vorheizen beginnt
  30 Minuten vorher, Absenken endet mit der Ankunft – die Heizung läuft nicht ins Leere.

## 0.41.3 – 2026-11-03

### Behoben
- **Überwachungsräume bekommen ihre große Karte:** Das Dashboard hat sie bisher aus dem Kartenraster
  ausgeschlossen, deshalb fehlte die Karte unterhalb der Übersicht. Die Karte zeigt Messwerte,
  Lüfthinweis und Daten – ohne Sollwert, ohne Plus/Minus und ohne Boost.

## 0.41.2 – 2026-11-03

### Neu
- **Überwachungsräume haben eine eigene große Ansicht:** Ein Tipp auf die Kachel öffnet keine
  Thermostatkarte mehr, sondern eine Übersicht mit allen vorhandenen Daten – Temperatur, Feuchte,
  Taupunkt, CO₂, Außenwerte, Fenster und Anwesenheit – samt Begründung („warum lüften?") und
  empfohlener Lüftdauer, mit Zurück-Knopf.

### Geändert
- **Anwesenheitsprofil im Lernbereich** als eigener Abschnitt mit Zweck-Satz: es verbessert die
  Vorschläge für Absenken und Vorheizen.

## 0.41.1 – 2026-11-03

### Neu
- **Anwesenheitsprofil:** Die Zentrale merkt sich im 15-Minuten-Raster (4 Wochen rollierend), wann
  meist jemand zu Hause ist – nur „jemand da oder nicht“, ohne Personenbezug. Angezeigt als Balken
  für werktags und Wochenende, dazu ein Satz wie „meist 17:15–08:00 jemand zu Hause“.
- **Zeitwähler im iOS-Stil:** Zeitfelder öffnen zwei Räder (Stunden, Viertelstunden) zum Durchscrollen
  mit Einrasten; im Feld darunter lässt sich die Zeit weiterhin eintippen.

## 0.41.0 – 2026-11-03

### Neu
- **Gelernte Schlafzeiten im Bereich „Lernen“** (Wohnungsebene): typische Bettzeit und Aufstehzeit
  für werktags und Wochenende, mit Nachtzähler und der daraus abgeleiteten Ruhezeit.

### Geändert
- **Farbe als Abgrenzung:** jede Gruppe trägt ihren Ton an Trennlinie, Symbol und Titel.
- **Heizsaison mit Kalender:** die Datumsfelder öffnen einen Datumswähler (Tag und Monat zählen, das Jahr nicht).
- **Uhrzeiten mit Zeitwähler:** alle Zeitfelder nutzen einen Zeitwähler in 15-Minuten-Schritten.
- **„Alle Räume“ als Kacheln:** Raumname, Raumtyp, große Wunschtemperatur, darunter Absenkung und
  Lüftungsschwelle sowie Symbole für Fensterlogik, Hinweise und Feuchtegrenze.

## 0.40.1 – 2026-11-03

### Geändert
- **„Alle Räume auf einen Blick“ als Zeilen** statt 8-Spalten-Tabelle (in 0.41.0 zu Kacheln weiterentwickelt).
- **Empfänger ohne Sonderkarten:** Personen erscheinen als normale Zeilen mit Kanal-Chips.
- **Mail-Anbieter als Chips** statt Auswahlfeld.

## 0.40.0 – 2026-11-03

### Neu
- **„Lernen & Warum“ in den Einstellungen** (pro Raum): Aufheizrate mit Anzahl der Messungen,
  Vorheizzeit für 2 K, Einschätzung der Zuverlässigkeit (noch unsicher / brauchbar / belastbar),
  die aktuell gültige Entscheidung und darunter die letzten Entscheidungen mit Begründung.

## 0.39.11 – 2026-11-03

### Behoben
- Die Gruppenleiste zeigt nur noch Gruppen, die es wirklich gibt (kein toter „Lernen“-Eintrag).

## 0.39.10 – 2026-11-03

### Behoben
- **Status „heizt" bei Geräten ohne verlässliches `hvac_action`** (Homematic IP): Ist das Ventil zu
  mindestens 5 % offen und liegt der Raum unter dem Sollwert, gilt der Raum als heizend. Bisher zeigte
  die Karte „bereit", obwohl das Ventil geregelt hat.

## 0.39.9 – 2026-11-03

### Neu
- **Wert antippen und direkt eintippen:** Ein Tipp auf die Zahl im Stepper öffnet ein Eingabefeld
  (Enter übernimmt, Escape bricht ab) – statt nur −/+ zu drücken (B).
- **Kurze Schalter paarweise:** Gruppen, die nur aus Schaltern/Segmenten bestehen, zeigen zwei Zeilen
  nebeneinander, sobald die Karte breit genug ist (E).
- **Dezente Zebra-Streifen** in langen Gruppen (D).

## 0.39.8 – 2026-11-03

### Geändert
- **Einstellungen als ein Dokument:** Gruppen sind Abschnitte mit Titel und Trennlinie statt einzelner
  Karten (A + C des Design-Passes).
- **Feste Wertespalte:** Werte und Bedienung sitzen auf einer gemeinsamen rechten Kante, Stepper sind
  gleich breit, Ziffern gleich breit.
- **Zeilen reagieren auf Berührung** (dezente Hervorhebung) – größere Trefferflächen.
- Aufgeräumt: doppelte CSS-Regeln für Zeilen und Gruppen entfernt, dadurch greifen die neuen Regeln
  überhaupt erst.

## 0.39.7 – 2026-11-03

### Geändert
- **Einstellungen in voller Breite:** alle Gruppen untereinander, keine Spalten mehr.
- **Zeilen in Tabellen-Optik:** Beschriftung links, Wert und Bedienung rechts auf einer gemeinsamen
  Kante, gleich breite Ziffern, feine Trennlinien statt Karten pro Zeile. Stepper haben eine feste
  Breite, damit alle −/+ Knöpfe untereinander stehen.

## 0.39.6 – 2026-11-03

### Geändert
- **Durchgehender Satzspiegel in den Einstellungen:** zwei gleich breite Spalten, die sich in der Höhe
  ausgleichen (kein Raster mit halb leeren Reihen mehr). Ist nur eine Gruppe sichtbar, steht sie allein
  und mittig in voller Breite.

## 0.39.5 – 2026-11-03

### Geändert
- **Zwei Spalten nur, wenn mindestens zwei Gruppen sichtbar sind.** Bei einer einzelnen Gruppe
  (z. B. „Raum" → „Temperatur") nutzt sie jetzt die volle Breite statt links zu kleben.

## 0.39.4 – 2026-11-03

### Geändert
- **Baukasten für die Einstellungen (Design-Pass, Stufe 1):** einheitliche Zeilenhöhe (48 px),
  gleiche Abstände, gleiche Schriftgrößen und Höhen für Chips, Knöpfe, Auswahlfelder und Stepper,
  ruhigere Gruppenköpfe. Nur Darstellung – keine Funktion geändert.

## 0.39.3 – 2026-11-03

### Behoben
- **Warnung „Ventil dauerhaft offen"**, wenn ein Thermostat auf Preset `on` steht (Tuya TRV602Z: Ventil
  100 %, heizt über das Ziel hinaus). Im Komfort-Modus (Sollwert über `comfort_temperature`) entfällt sie.
- **Keine voreiligen „Sollwert nicht bestätigt"-Meldungen** mehr bei Geräten, die über die Zahl-Entität
  gesteuert werden: Die Prüfung wartet jetzt 120 s je Versuch statt 20 s (Batteriegeräte melden selten).

## 0.39.2 – 2026-11-03

### Behoben
- **Tuya TRV602Z: `preset "on"` öffnet das Ventil dauerhaft** (im Betrieb gemessen: 100 % bei 21 °C
  Raumtemperatur und 14,5 °C Sollwert). Raumklima schreibt den Sollwert bei diesen Geräten jetzt über
  `preset "comfort"` + `…_comfort_temperature` – der Wert, den das Gerät wirklich regelt. `"on"` gilt
  wieder als „nicht regeln" und wird gemieden; die Warnung „eigener Abschlag" entfällt in diesem Modus.
- Layout-Reihenfolge/Ausblenden wirkt jetzt auch in der Übersichtskarte (Zustandsobjekte ohne `id`).

## 0.38.0 – 2026-11-03

### Behoben
- **Ventilstellung blieb leer, obwohl der Sensor existiert** (#15): Der Sensor wurde nur einmal beim
  Einrichten gesucht. MQTT/Zigbee legen die Entität aber oft erst danach an – danach wurde nie wieder
  gesucht. Jetzt wird bei jedem Abgleich (alle 10 Minuten) nachgesehen, solange keiner gefunden ist.
  Die Raumkarte zeigt die Kachel „Ventil" außerdem nur noch, wenn es überhaupt einen Sensor gibt
  (Livisi-Thermostate liefern keine Ventilstellung).
- **Schrift im Temperaturkreis lief über den Bogen** (iPad/Handy): Text ist jetzt in der Breite
  begrenzt, bricht um und skaliert mit dem Kreis mit.

### Geändert
- Releases werden ab jetzt **gesammelt**: Änderungen stehen unter „Unreleased" und werden in einem Zug
  veröffentlicht, statt nach jeder Korrektur.

## 0.37.1 – 2026-11-03

### Behoben
- **Ventilsensor: gemeinsamer Namensstamm zählt jetzt zuerst** (#15). Thermostat
  `climate.danfoss_ally_buro_mike` und Sensor `sensor.danfoss_ally_buro_mike_valve_opening` gehören
  offensichtlich zusammen – dieser Vergleich fehlte. Er läuft jetzt vor Bereich und Gerätename; bei
  mehreren Treffern gewinnt der längste gemeinsame Namensanfang.

## 0.37.0 – 2026-11-03

### Behoben
- **„Fühler ausgefallen", obwohl der Fühler erreichbar ist** (#11): Das Alter eines Werts zählte als
  Ausfall. Batteriebetriebene Fühler (Homematic, Danfoss) senden aber nur bei Änderung – bei stabiler
  Temperatur bleibt der Wert stundenlang stehen. Jetzt zählt nur noch der Entitätszustand
  (`unavailable`/`unknown`/kein Wert) als Ausfall; das Alter steht als `sensor_age_minutes` für die
  Diagnose bereit.
- **Ventilstellung weiterhin nicht gefunden** (#15): Der Raum-Bereich hängt am *Gerät*, nicht an der
  Entität – die Bereichssuche lief deshalb ins Leere. Sie nutzt jetzt den Gerätebereich, und der
  Namensvergleich akzeptiert zusammengehörige Namen („Danfoss Ally Büro" / „Danfoss Ally Büro Valve").

## 0.36.0 – 2026-11-03

### Behoben
- **Tuya-TRVs (TRV602Z) wurden im falschen Modus betrieben.** Der Modus steckt dort im *Preset*:
  `preset: on` schaltet auf `system_mode: heat` (manuell, Sollwert gilt), `auto` = Geräte-Wochenplan,
  `eco`/`comfort` = Geräte-eigene Temperaturen. Raumklima hat `on` bisher als „Ventil dauerhaft offen“
  eingeschätzt und deshalb jeden manuellen Modus sofort auf `comfort`/`eco` zurückgeschrieben – der
  gesendete Sollwert galt am Gerät nie. `on` zählt jetzt als Heiz-Preset, `manual`/`heat` bleiben
  bevorzugt. Das An-Preset lässt sich zusätzlich je Raum in der Karte setzen (*Einschalten mit*).
- Die Warnung „Thermostat steht auf Dauerbetrieb“ gilt nur noch für `off`/`antifrost`; `on` ist bei
  Tuya der manuelle Heizmodus. Texte, Doku (de/en/fr) und FAQ-Eintrag zum TRV602Z nachgezogen.

## 0.35.0 – 2026-11-03

### Neu
- **Warnung bei Dauer-Presets und Geräte-Abschlägen am Thermostat.** Bisher wurde nur der Modus „Auto“
  erkannt. Tuya-Geräte (TRV602 und Verwandte) drücken ihre Betriebsart aber ins **Preset**: „on“/„off“/
  „antifrost“ überstimmen jeden Sollwert, „eco“/„comfort“/„boost“ rechnen mit einem eigenen Abschlag im
  Gerät. Beides steht jetzt in der Gesundheitsliste – mit dem Hinweis, auf „Heat“ und Preset „none“ zu
  stellen. Meldungen de/en/fr.

## 0.34.1 – 2026-11-03

### Behoben
- **Ventilstellung wurde bei Danfoss Ally nicht gefunden** (#15): Die Integration legt den Sensor auf
  ein *zweites* Gerät, oft ohne Bereich. Gesucht wird jetzt in dieser Reihenfolge: gleiches Gerät,
  gleicher Bereich, gleicher **Gerätename** – und zuletzt der einzige Ventilsensor im System. Ist die
  Zuordnung mehrdeutig, bleibt die Anzeige leer, statt die Ventilstellung eines fremden Raums zu zeigen.

## 0.34.0 – 2026-11-03

### Behoben
- **Räume ohne Funkverbindung tauchten auf fremden Dashboards auf.** Fehlte das Thermostat, zeigte Home
  Assistant die Raum-Entität als „nicht verfügbar" – und verwirft dabei alle Zusatz-Attribute, auch
  `home`. Die Karten konnten den Raum dann keiner Wohnung zuordnen und zeigten ihn überall. Ein Raum
  bleibt jetzt verfügbar; der Zustand steht in `status` („Thermostat nicht erreichbar"). Sichtbar wird
  das als graue Kachel mit Hinweis statt als verschwundener Raum.

## 0.33.1 – 2026-11-03

### Behoben
- **Räume einer anderen Wohnung auf eigenen Dashboards** (Rückmeldung aus dem Betrieb): Eine Karte ohne
  `home:` zeigte **alle** Räume – auch die einer zweiten Wohnung. Die Wohnung lässt sich jetzt auch per
  **Name** setzen (`home: <Name der Wohnung>`), und der Dashboard-Pfad `heizung-<name>` wird ebenfalls erkannt.
  Die Doku sagt jetzt ausdrücklich: ohne `home:` zeigt die Karte alles, und Räume ohne Wohnung erscheinen
  auf jedem Dashboard.
- **Sporadisch roter Test** `test_switch_to_always_via_options`: prüft jetzt die Entscheidung des Raums
  statt eines Zeitrennens gegen die Funkbestätigung.

## 0.33.0 – 2026-11-03

### Behoben
- **„nach Uhrzeit sortieren" stellte Nachtfenster ans Ende** (Issue #10): Ein Fenster 22:00–06:30 begann den
  Tag, landete in der Liste aber hinter den Morgenfenstern. Jetzt stehen Fenster über Mitternacht **vorn**;
  bei gleicher Startzeit zuerst das breitere (mehr Wochentage), danach alphabetisch nach Tagen.
- **Ventilstellung bei eigenem Gerät** (Issue #15): Liegt der Sensor auf einem anderen Gerät als das Thermostat
  (Danfoss Ally), wird jetzt zusätzlich im **selben Bereich** gesucht.

## 0.32.0 – 2026-11-03

### Behoben
- **„Thermostat reagiert nicht" bei langsamen Geräten** (Issue #16): FRITZ!DECT 301/302 melden nur alle
  15 Minuten. Raumklima hat nach 5 Minuten aufgegeben und den Fehler gemeldet, obwohl das Gerät längst
  reagiert hatte. Jetzt wird der **Meldeabstand des Geräts gemessen** (Median der letzten Zustandsmeldungen)
  und die Geduld danach gerichtet — bis zu 30 Minuten. Schnelle Geräte verhalten sich unverändert.
- **„Offset" fehlte in der Raumkarte** (ohne Offset-Entität): Zeigte das Gerät keine Offset-Entität, war die
  Kachel leer, obwohl Raumklima über den Sollwert abgleicht. Jetzt steht dort **„Abgleich ±x°"** (Abweichung
  Fühler ↔ Thermostat), und die Einstellungen erklären den Unterschied.

## 0.31.0 – 2026-11-03

### Neu
- **Dachluke/Dachfenster als Fenster nutzen:** In der Fenster-Auswahl lassen sich jetzt auch `cover`-Geräte
  wählen, nicht nur Kontakte (`binary_sensor`). Eine Kuppel oder Luke gilt als offen, wenn sie `open` oder
  `opening` meldet — oder wenn ihre Position über 0 % liegt (teilweise geöffnet lüftet ebenfalls).
  Alles andere (Lüftungshinweise, „seit wann offen", Heizpause) läuft unverändert.

## 0.30.1 – 2026-11-03

### Geändert
- **Überwachungsräume ohne große Raumkarte:** In der Dashboard-Strategie bekommen Räume ohne Heizung keine
  eigene Raumseite mehr — die wäre ohne Regler leer. Sie erscheinen als Kachel in der Übersicht, mit
  Temperatur, Feuchte, CO₂ und den Lüftungshinweisen; Verlauf, Bericht und Protokoll enthalten sie weiter.

## 0.30.0 – 2026-11-03

### Neu
- **Thermostat nachträglich ergänzen:** In *Geräte & Dienste → Raumklima → Raum → Konfigurieren* ist das
  Thermostat bei einem Überwachungsraum jetzt **optional** — leer lassen heißt „weiter nur messen", ein
  Gerät auswählen macht daraus einen Heizraum (Ziel, Boost, Kalibrierung, Sync kommen mit dem Neuladen).

### Behoben
- **Ventilstellung blieb „unbekannt"** (Issue #15): Gesucht wurde nur nach „position" im Entitätsnamen.
  Danfoss Ally liefert `…_valve_opening`, Homematic `…_valve_position`, Bosch `…_valve_tappet`. Die Erkennung
  prüft jetzt Prozentwert **und** Bezeichnung (position/opening/öffnung/valve/ventil/tappet) am TRV-Gerät.

## 0.29.0 – 2026-11-03

### Neu
- **Räume ohne Heizung – „Nur überwachen":** Ein Raum lässt sich jetzt ohne Thermostat anlegen, etwa im
  Wohnzimmer mit Fußbodenheizung ohne Aktor. Raumklima misst dann nur: Temperatur, Feuchte, CO₂,
  Fensterkontakte, Lüftungshinweise, Schimmelrisiko, Verlauf und Bericht – und schickt **keine** Befehle.
  Kein Ziel, kein Boost, keine Kalibrierung, keine Heizungs-Gesundheitschecks; die Entität bleibt für Karten,
  Verlauf und Bericht bestehen.
  Anlegen: *Geräte & Dienste → Raumklima → Integration hinzufügen → „Nur überwachen (ohne Heizung)"*.

## 0.28.1 – 2026-11-03

### Neu
- **Warnung, wenn das Thermostat nach eigenem Zeitplan läuft** (Issue #13): Steht ein Gerät auf „Auto"
  (oder meldet einen Zeitplan-Preset wie `schedule`/`program`/`timer`), arbeitet es seinen eingebauten
  Wochenplan ab und kann dem widersprechen, was Raumklima vorgibt. Das steht jetzt in der Gesundheitsliste,
  mit dem Hinweis, am Gerät auf „Heat" zu stellen. Betrifft Tuya-, Bosch- und Homematic-Geräte gleichermaßen.

### Behoben
- **Fühler wurde als ausgefallen gemeldet, obwohl er nur unverändert war** (Issue #14): Ein Sensor, der nur
  bei Änderung sendet (z. B. Aqara/Xiaomi), galt nach einer Stunde ohne neuen Wert als „meldet sich nicht".
  Gemeldet wird jetzt nur noch, wenn der Fühler wirklich **nicht erreichbar** ist (`unavailable`/`unknown`);
  ein stabiler Wert bleibt still. Weicht der Fühler dauerhaft vom Thermostatfühler ab, greift weiterhin die
  Plausibilitätsprüfung.

## 0.27.0 – 2026-11-02

### Neu
- **Zeitfenster umsortieren** (Issue #10): Pfeile ▲/▼ an jedem Fenster und ein Knopf **„nach Uhrzeit
  sortieren"**. Die Reihenfolge zählt nur bei überlappenden Fenstern – dann gewinnt das untere; das steht
  jetzt als Hinweis direkt im Editor.

## 0.26.0 – 2026-11-02

### Geändert
- **`climate.<raum>` zeigt das angewendete Ziel** (Issue #12): `temperature` ist jetzt der Wert, auf den
  der Raum gerade regelt — Zeitplan, Boost, Absenkung. Der eingestellte Wunsch steht im neuen Attribut
  `wish` und wird weiterhin mit `climate.set_temperature` gesetzt. Damit sagen Home-Assistant-Kachel und
  Raumklima-Karte dasselbe; die Karte zeigt bei Abweichung „Ziel 19,0° · Wunsch 17,0°".

### Neu
- **„Anwesenheit aus"** (Issue #10): Schalter in *Einstellungen → Allgemein → Anwesenheit & Absenkung*.
  Aus heißt: keine Auswertung von Handys, Zone oder Kalender, keine Absenkung nach Abwesenheit, kein
  Vorheizen, kein Absenken leerer Räume — gedacht für Wohnungen ohne brauchbare Ortung.

## 0.25.1 – 2026-11-02

### Behoben
- **Zeitfelder zeigten AM/PM** (Issue #7): `<input type="time">` wird vom Browser in der Sprache des
  Betriebssystems gezeichnet – die Zeiteinstellung von Home Assistant zählt dabei nicht. Ruhezeit,
  Wochenende, Nachtlüften und die Zeitfenster im Zeitplan sind jetzt eigene HH:MM-Felder; die Eingabe wird
  geprüft und vereinheitlicht („7:5", „0730", „7.05" → „07:05").
- **Fenster-Timer nach Neustart wieder bei null** (Issue #9): Der Öffnungszeitpunkt wurde nur zusammen mit
  anderen Änderungen gespeichert – stand der Raum sonst still, ging er verloren. Beim Öffnen und Schließen
  wird jetzt sofort gesichert.
- **Kachel zeigte bei aktivem Zeitplan den Wunsch statt des Ziels** (Issue #12): Angezeigt wird der Wert,
  auf den der Raum gerade regelt; weicht der Wunsch ab, steht er daneben („Ziel 19,0° · Wunsch 17,0°").
  In Home Assistant bleibt `temperature` weiterhin der Wunsch – dort ist es der Wert, den man einstellt.

## 0.25.0 – 2026-11-02

### Neu
- **Neue Wohnung direkt in der Integration:** *Einstellungen → Geräte & Dienste → Raumklima → Integration
  hinzufügen* fragt jetzt zuerst „Raum in einer bestehenden Wohnung" oder „Neue Wohnung". Bei einer neuen
  Wohnung wird der Raum gleich an sie gehängt (bisher landete jeder neue Raum in der ersten Wohnung).

### Behoben
- **Räume wurden in beiden Wohnungen angezeigt** (Issue #10): Karten ohne `home:` zeigten alle Räume –
  ein selbst gebautes Dashboard einer Wohnung listete also auch Räume der anderen Wohnung.
  Jetzt richtet sich jede Karte nach dem Dashboard, auf dem sie liegt (Pfad `heizung-<name>` → Wohnung),
  ersatzweise nach `home:` in der Karten-Konfiguration. Betrifft Übersicht, Verlauf, Protokoll, Bericht,
  Einstellungen und die Dashboard-Strategie.

## 0.24.4 – 2026-11-02

### Behoben
- **Wohnungs-Umschalter blieb ausgegraut** (Issue #10): Die Karte prüfte vorhandene Dashboards über
  `hass.dashboards` im Browser. Je nach Stand und Benutzer ist diese Liste leer – dann blieb jede andere
  Wohnung gesperrt, obwohl ihr Dashboard existiert. Die Karte fragt die Liste jetzt bei der Zentrale ab
  (neuer Befehl `raumklima/dashboards`), die Einstellungsseite bekommt sie mit der Konfiguration;
  `hass.dashboards` dient nur noch als Ersatz.

## 0.24.3 – 2026-11-02

### Behoben
- **Raum einer Wohnung zuordnen** (Issue #10): Neue Räume landeten immer in der ersten Wohnung – der
  Assistent fragte die Wohnung nie, das Feld `home` blieb leer und der Raum hing an der Standard-Wohnung.
  Bei mehreren Wohnungen kommt jetzt ein Schritt **Wohnung**. Bestehende Räume lassen sich in
  *Einstellungen → Raum → Wohnung* (oder *Konfigurieren* am Raumeintrag) umhängen; der Raum bindet sofort
  an die andere Wohnung um (Bewohner, Zone, Empfänger).

## 0.24.2 – 2026-11-02

### Behoben
- **Dashboard einer Wohnung** (Issue #10): Die Strategie filtert über `home:` – dort steht die **ID der
  Wohnung** (das Attribut `home` der Raum-Entitäten). „Dashboard anlegen“ schreibt genau diesen Wert;
  `home:` akzeptiert zusätzlich den Wohnungsnamen, damit eine handgeschriebene Konfiguration nicht leer
  bleibt.
- **Fehlendes Dashboard ist jetzt sichtbar und nachholbar**: In *Einstellungen → Wohnung → Dashboard* steht
  bei fehlendem Dashboard der Knopf „anlegen“ (legt es mit der Raumklima-Strategie an, gefiltert auf die
  Wohnung). Zusätzlich prüft die Seite das beim Öffnen einmal je Sitzung (nur Admin) und zieht ein
  fehlendes Dashboard nach – das hilft auch, wenn die Wohnung vor 0.24 angelegt wurde.

## 0.24.1 – 2026-11-02

### Neu
- **Sollwert am Thermostat wird angezeigt** (Issue #11): „Heizt“ und „Temperatur erreicht“ kommen vom
  Thermostat selbst (`hvac_action`), nicht aus einem Vergleich Ist/Soll. Weicht der Sollwert **am Gerät**
  von Raumklimas Ziel ab (eigener Zeitplan, Boost oder von Hand gedreht), steht das jetzt dabei:
  „Heizt · Thermostat 24,0°“. Neues Attribut `trv_target` an `climate.<raum>`.

## 0.24.0 – 2026-11-02

### Neu
- **Eine neue Wohnung bekommt ihr Dashboard automatisch**: *Wohnung anlegen* erzeugt jetzt gleich ein
  Dashboard mit dem Pfad `heizung-<name>`, der Raumklima-Strategie und dem Filter auf die neue Wohnung.
  Der Wohnungs-Umschalter funktioniert damit sofort, ohne dass jemand ein Dashboard von Hand anlegen
  muss. Existiert der Pfad schon, bleibt das vorhandene Dashboard unangetastet.
- Die Pfad-Regel steckt jetzt in `hub.dashboard_slug()` (Backend) und wird von `home/create`
  mitgeliefert – Oberfläche und Backend können nicht auseinanderlaufen.

### Hinweise
- Angelegt wird über die Home-Assistant-Schnittstellen `lovelace/dashboards/create` und
  `lovelace/config/save`, also denselben Weg, den die Oberfläche geht. Klappt das nicht (z. B. bei
  YAML-Dashboards), bleibt die Wohnung trotzdem angelegt – dann das Dashboard von Hand erstellen.

## 0.23.8 – 2026-11-02

### Behoben
- **Wohnungs-Umschalter landete auf dem Standard-Dashboard**: Der Umschalter hat auf `/<dashboard>` der
  Zielwohnung verlinkt, ohne zu prüfen, ob dieses Dashboard überhaupt existiert. Bei einer neu angelegten
  Wohnung ist das Feld zwar vorbelegt (z. B. `heizung-remscheid`), das Dashboard gibt es aber noch nicht –
  der Klick führte ins Leere und Home Assistant zeigte das Standard-Dashboard. Jetzt wird nur verlinkt,
  wenn das Ziel existiert; fehlt es, bleibt der Eintrag sichtbar, aber ohne Sprung (mit Hinweis im Tooltip).
- **Gleiches Problem beim Lüft-Countdown**: Die Push-Nachricht enthielt einen Link auf das Dashboard der
  Wohnung. Fehlt es, wird der Link jetzt weggelassen statt ins Leere zu zeigen.

## 0.23.7 – 2026-11-02

### Behoben
- **Eine neue Wohnung erbt nichts mehr**: Beim Anlegen einer zweiten Wohnung wurden Empfänger,
  Sprachausgaben, Ruhezeiten und die **Wetterquelle** der bestehenden Wohnung übernommen. Eine Wohnung in
  einer anderen Stadt hätte damit mit dem Wetter der ersten gerechnet (Heizsaison, Frost, Sonne) und
  doppelte Meldungen geschickt. Jetzt startet eine neue Wohnung leer – Bewohner, Zone, Empfänger und
  Wetter werden bewusst selbst gewählt.
- **Sonnenstand nimmt die Zone der Wohnung**: Ohne eigene Koordinaten gilt jetzt die Zone, die für die
  Wohnung eingestellt ist (`zone.*` mit Koordinaten) – erst danach der Standort von Home Assistant. Für
  den Normalfall „Home Assistant läuft woanders als die Wohnung“ stimmt der Sonnenstand damit ohne
  Handarbeit; die Felder unter *Wohnung → Erweitert: Standort* bleiben für Sonderfälle.

## 0.23.6 – 2026-11-02

### Geändert
- **Doku: Dashboard in vier Schritten** (Issue #10): Ein neues Home-Assistant-Dashboard startet mit der
  Standard-Strategie – die Raumklima-Strategie muss einmal in der rohen Konfiguration eingetragen werden.
  Die Anleitung zeigt jetzt genau diese Schritte (de/en/fr), sagt dass der Name frei wählbar ist, und
  dass ein bereits vorhandenes Dashboard einfach bearbeitet wird.
- **Doku: Zeitplan je Raum** steht jetzt direkt in der Installationsanleitung
  (*Einstellungen → Raum → Zeitplan*).

### Geplant
- **Zeitpläne zwischen Räumen teilen** (Wunsch aus #10) in die ROADMAP aufgenommen.

## 0.23.5 – 2026-11-02

### Behoben
- **Lüftungs-Assistent meldete sich beim Entladen nicht ab (Regression aus 0.23.4)**: Beim Einbau der
  Fenster-Zeit-Speicherung sind die Abmelde-Zeilen aus `async_stop` hinter das `return` der neuen Hilfs-
  methode gerutscht. Folge: beim Neuladen der Integration lief der 30-Sekunden-Takt des alten Assistenten
  weiter – doppelte Prüfungen, doppelte Meldungen, und der Test meldete einen hängenden Timer.
  Wiederhergestellt; **betroffen war nur 0.23.4**.

## 0.23.4 – 2026-11-02

### Behoben
- **Fenster-Timer überlebt einen Neustart (Issue #9)**: „Seit wann ist das Fenster offen?“ wurde nur im
  Arbeitsspeicher gehalten. Nach einem Neustart von Home Assistant begann der Zähler bei 0 – ein den
  ganzen Tag offenes Fenster galt plötzlich als fünf Minuten offen. Der Zeitpunkt wird jetzt mitgespeichert,
  beim Start einmalig übernommen und beim Schließen verworfen. Die Karte nimmt den frühesten bekannten
  Zeitpunkt (eigener Wert oder `last_changed` des Kontakts), neues Attribut `window_open_since`.

### Hinweise
- Grenze: Wird das Fenster während der Ausfallzeit geschlossen und danach wieder geöffnet, kann der
  Zeitpunkt zu früh liegen – der Timer zeigt dann „länger offen“ statt zu kurz. Bewusst in die sichere
  Richtung gewählt.

## 0.23.3 – 2026-11-02

### Neu
- **Standort: „von HA“-Knopf**: Unter *Wohnung → Erweitert: Standort der Wohnung* steht jetzt der
  Home-Assistant-Standort sichtbar unter dem Feld, und ein Knopf **von HA** übernimmt Breite und Länge
  zum Anpassen; das ✕ leert die Felder wieder (dann gilt Home Assistant). Klarstellung im Text: **leer
  lassen ist der Normalfall** – nichts einzutragen, keine Pflicht.

## 0.23.2 – 2026-11-02

### Behoben
- **Zeitfenster im Editor verschwanden (Issue #8)**: Der Einstellungs-Dump enthielt die gespeicherten
  Zeitfenster nicht. Der Editor startete deshalb leer, und der erste Klick schrieb diese leere Liste
  zurück – damit waren alle Einträge weg. Zeitfenster und Boost-Werte stehen jetzt im Dump; zusätzlich
  setzt der Editor bei jedem Ereignis aus der gespeicherten Konfiguration neu auf statt aus einer leeren
  Liste. Das kann auch künftige Wege dieser Art nicht mehr auslöschen.
- **Zeitformat folgt Home Assistant (Issue #7)**: Mit Sprache Englisch und Zeitformat „24 hours“ zeigte
  die Karte trotzdem 12 h mit AM/PM. Log, Verlauf, „bis“-Zeiten und „seit“-Angaben richten sich jetzt
  nach `hass.locale.time_format` – die HA-Einstellung schlägt die Sprache.

### Geändert
- **Neutrale Texte**: Die Beispiele im Standort-Hinweis und die Platzhalter der zweiten Wohnung nennen
  keine Ortsnamen mehr („z. B. Ferienwohnung“) – gedacht für alle Anwender, nicht für einen Fall.

## 0.23.1 – 2026-11-02

### Geändert
- **Klarere Bezeichnung: Fenster statt Fassade.** Es geht um die Richtung, in die die **Fenster** des
  Raums zeigen – „Fassade" war die Bauphysik-Kurzform dafür (ein Wandfenster sitzt in der Außenwand und
  hat damit dieselbe Richtung). Hinweis und Hilfe sagen jetzt „Fensterausrichtung", nennen den Fall
  zweier Fensterseiten (die mit der größeren Glasfläche zählt) und grenzen Dachfenster aus.
  Verhalten unverändert, der interne Schlüssel bleibt `solar_facade`.

## 0.23.0 – 2026-11-02

### Neu
- **Standort je Wohnung**: Unter *Wohnung → **Erweitert: Standort der Wohnung*** lassen sich Breite und
  Länge setzen. Damit rechnet Raumklima den Sonnenstand dort, wo die Wohnung steht – nicht dort, wo Home
  Assistant läuft. Gedacht für zweite Wohnungen, Ferienwohnungen und mitüberwachte Häuser; über rund
  6 Längengrade Unterschied verschiebt sich der Sonnenlauf um etwa 25 Minuten.
- Ohne Angabe gilt weiter der Standort von Home Assistant; `0/0` zählt nicht als Standort.

## 0.22.2 – 2026-11-02

### Geändert
- **Sonneneintrag in den Expertenbereich**: Die Fassade („Sonne kommt aus") steht nicht mehr zwischen
  den Alltagseinstellungen, sondern unter *Raum → **Erweitert: Sonneneintrag*** – zugeklappt, sofern
  nichts gesetzt ist. Es ist eine grobe Angabe für Sonderfälle, keine Pflicht.
- Der Hinweis sagt jetzt klar, was die Angabe leistet und was nicht: **freie Sicht vorausgesetzt**.
  Haus, Baum oder Balkon davor werden nicht gerechnet – dann besser leer lassen. Die **Etage** ist
  bewusst kein Feld: der Sonnenstand ist in jeder Höhe gleich, unterschiedlich ist nur die Abschattung.

## 0.22.1 – 2026-11-02

### Behoben
- **Sonne nach Fassade ohne eingestellten Standort:** Home Assistant meldet ohne Einrichtung `0/0`
  als Standort. Damit hätte der Fassaden-Filter falsche Sonnenstände gerechnet. Jetzt gilt der Standort
  erst als bekannt, wenn er von 0/0 abweicht – sonst bleibt es bei der reinen Vorhersage (wie ohne
  Fassade). Der Standort kommt aus Home Assistant selbst (Einstellungen → System → Allgemein).

## 0.22.0 – 2026-11-02

### Neu
- **Sonne nach Fassade (Azimut)** – Issue #5: Zur Sonnenseite gibt es jetzt die Angabe *Sonne kommt aus*
  (N/NO/O/SO/S/SW/W/NW). Raumklima rechnet den Sonnenstand (Azimut und Höhenwinkel, NOAA-Formel) für jede
  Vorhersagestunde und zählt nur Sonne, die auf **diese** Fassade scheint (±75°, Höhe über 10°). Ein
  Westzimmer reagiert damit erst nachmittags, ein Ostzimmer nur morgens – vorher zählte jede sonnige Stunde.
  Ohne Angabe bleibt alles wie bisher.

### Hinweise
- Der Sonnenstand kommt ohne Zusatzbibliothek aus (`planning.sun_position`, reine Mathematik, ±1°).
  Ohne Standort in Home Assistant greift weiter die einfache Vorhersage.

## 0.21.0 – 2026-11-02

### Neu
- **Schichtdienst**: Bett- und Aufstehzeiten werden jetzt **je Wochentag** gelernt (vorher nur
  Werktag/Wochenende). Reicht ein Wochentag noch nicht, greift automatisch der Tagestyp, dann alle
  Nächte – nichts muss eingestellt werden. Neue Option *Schichtdienst* (Einstellungen → Allgemein →
  Schlafenszeiten): damit wird zusätzlich **Tagschlaf** erkannt – ins Bett bis 09:00, aufstehen bis
  17:00. Bettzeit und Aufstehen eines Tagschlafs gehören dabei zur selben Nacht.
- **Ruhezeit senkt ab** (neue Option, Standard aus): Während der Ruhezeit werden **Schlafzimmer und
  selten genutzte Räume** auf die Absenkung gebracht – auch wenn jemand zu Hause ist. Genau das
  braucht der Schichtdienst: nach der Nachtschicht wird tagsüber geschlafen und die Heizung bleibt
  aus. Neue Plan-Grund `sleep` (in der Karte „Ruhezeit · Ziel X °C“).

### Hinweise
- Vorrang: ein laufendes **Zeitfenster** und der **Regler am Thermostat** (3 h) schlagen die
  Ruhezeit; vorgeheizt wird während der Ruhezeit nicht. Andere Räume als Schlafzimmer/selten genutzt
  bleiben unberührt.
- Beide Optionen sind neu und standardmäßig **aus** – ohne sie ändert sich nichts.

## 0.20.0 – 2026-11-02

### Neu
- **Vorheizen auf ein Zeitfenster**: Der Raum rechnet aus seiner gelernten Aufheizzeit (°C/h), wann er
  loslegen muss, um zum Beginn des nächsten Zeitfensters warm zu sein – plus 10 Minuten Puffer. Im Beispiel
  „Wohnzimmer 19–21 Uhr 22 °C“ heißt das: rechtzeitig vor 19 Uhr wird angefangen, wenn es sonst nicht
  reichen würde. Neuer Plan-Grund `schedule_preheat` (Attribut `plan_reason`), in der Karte als
  „Vorheizen für Zeitplan · Ziel 22,0 °C“ sichtbar.

### Hinweise
- Vorgeheizt wird nur, wenn der Raum seine Aufheizrate schon gelernt hat (mindestens drei Aufheizvorgänge)
  und jemand zu Hause ist. Ohne gelernte Zeit passiert nichts, bei Abwesenheit gewinnt die Absenkung. Die
  Aufheizrate wächst mit jeder Aufheizung von selbst – nichts einzustellen.

## 0.19.0 – 2026-11-02

### Neu
- **Zeitpläne pro Raum** (Issue #2): Bis zu sechs eigene Zeitfenster je Raum – Wochentage, Von/Bis und
  Zieltemperatur, auch über Mitternacht (z. B. „Wohnzimmer täglich 19–21 Uhr 22 °C, sonst 20 °C“). Der
  Zeitplan setzt nur den Sollwert: Fenster-Pause, Frostschutz, Schimmelschutz und Heizpause bleiben
  vorrangig, und wenn niemand da ist, gewinnt die Absenkung. Kein Zwang zu den `schedule.*`-Helfern – der
  Editor steckt in der Einstellungsseite.
- **Boost („Wärmer für kurze Zeit“)**: Knopf „Wärmer“ in der Raumkarte und `button.<raum>_wärmer_boost`.
  Zusatz zur Wunschtemperatur und Dauer sind je Raum einstellbar (Standard 2 K / 30 min, 5–240 min). Der
  Boost schlägt die Abwesenheits-Absenkung, endet von selbst und lässt sich durch erneutes Drücken beenden.
  Die Raumkarte zeigt die Restzeit.
- Neues Attribut `boost_until` an `climate.<raum>`; neue Plan-Gründe `schedule` und `boost` (im Attribut
  `plan_reason`), sichtbar als Hinweis in Karte und Einstellungen.

### Hinweise
- Die Zeitpläne werden in den Raum-Einstellungen gepflegt (Dashboard → Einstellungen → Raum → **Zeitplan**)
  und wirken sofort, ohne Neustart.

## 0.18.0 – 2026-11-02

### Neu
- **Reihenfolge der Räume im Dashboard** (Issue #4): Die Strategie sortiert die Räume jetzt nach
  **Stockwerk → Bereich → Name** statt nur nach Namen. Über `sort:` in der Dashboard-Konfiguration
  umstellbar: `floor` (Standard), `area` (nur Bereich) oder `name` (nur Name). Räume ohne Stockwerk
  stehen am Ende.
- **Erkennbar, warum ein Raum aus ist** (Issue #3): „Aus" und „abgesenkt" sahen gleich aus, obwohl sie
  verschiedenes bedeuten – abgesenkt wird nur, was eingeschaltet ist. Raumkarte und Übersicht
  unterscheiden jetzt **„Aus"** (in Home Assistant abgeschaltet) von **„Aus – am Thermostat
  abgeschaltet"**. Letzteres passiert, wenn das Thermostat sich selbst abschaltet (eigener Zeitplan,
  Boost, Drehrad) und *Erweitert → Drehen am Thermostat übernehmen* an ist. In der Abwesenheit zeigt die
  Übersicht zusätzlich, wie viele Räume ausgeschaltet sind.
- Neues Attribut `off_source` an `climate.<raum>` (`user` = in Home Assistant abgeschaltet,
  `trv` = am Thermostat) und der Statuswert `off_trv` an `sensor.<raum>_status`.

### Verhalten
- Ein ausgeschalteter Raum wird weiterhin **nicht** abgesenkt – er heizt ohnehin nicht. Die Anzeige sagt
  jetzt, warum er aus ist.

## 0.17.0 – 2026-11-02

### Neu
- **Meldungen mehrsprachig** 🇩🇪 🇬🇧 🇫🇷: Push-Nachrichten, Protokoll, Hinweise im Gesundheitscheck,
  Lüft-Countdown auf dem Sperrbildschirm, Knöpfe in der Push („Erledigt“, „In 10 min erinnern“), Lichtsignal-
  Einträge, die E-Mail-Prüfung und Fehlermeldungen der Karte kommen jetzt in der Systemsprache von
  Home Assistant (*Einstellungen → System → Allgemein*): Deutsch, Französisch, sonst Englisch. Eine Änderung
  der Sprache gilt sofort, ohne Neustart. Zahlen mit Dezimalkomma auf Deutsch und Französisch.
- **Doku und Handbuch auch auf Französisch** 🇫🇷: alle Seiten unter `docs/fr/` (Installation, Bedienung,
  Funktionsweise, Benachrichtigungen, Referenz, FAQ, Fehlerbehebung, Entwickeln), das Handbuch als PDF
  (`Raumklima-Manuel.pdf`) und die Sprachumschaltung in den READMEs.
- Ältere Protokolleinträge behalten die Sprache, in der sie geschrieben wurden.
- Für Entwickler: Texte stehen in `msg_catalog.py`; ein Test prüft, dass jeder Text in allen Sprachen
  vorhanden ist und die Platzhalter passen.

## 0.16.0 – 2026-11-02

### Neu
- **Französisch** 🇫🇷: Einrichtungsdialoge, Dashboard-Karten, alle „?“-Erklärungen und die PDF-Berichte
  (inkl. Push-Titel und Dateinamen) – automatisch, wenn Home Assistant auf Französisch steht. Kurze
  französische Dokumentation unter `docs/fr/`. Erste Übersetzung – Korrekturen gern als Issue.
- Andere Sprachen zeigen weiterhin Englisch.

## 0.15.1 – 2026-11-02

### Behoben
- **Nachtlüften:** Beim Schlafen mit offenem Fenster zeigten Raumkarte und Übersicht nach 10 Minuten
  „Lüftzeit erreicht – bitte schließen“ mit abgelaufenem Countdown, und das Ereignis ging an Automationen
  und Geräte-Auslöser. Jetzt zeigen Karte, Lüftungs-Sensor und Ereignisse beim Nachtlüften keinen
  Lüft-Hinweis – die leise Kältewarnung und der Morgengruß bleiben.

## 0.15.0 – 2026-11-01

### Neu
- **Mehrere Heizkörper pro Raum:** unter „Fühler & Fenster“ bzw. *Geräte & Technik ändern* weitere
  Thermostate wählen. Sie bekommen dieselben Befehle wie das Haupt-Thermostat (an/aus, Preset, Sollwert) –
  jedes mit eigener Prüfung und Wiederholung, eigenem Offset bzw. Sollwert-Ausgleich nach seiner eigenen
  Temperatur und eigener Meldung im Gesundheitscheck, wenn es ausfällt. Ventilstellung als Mittelwert;
  Übertragungsstatus über alle Thermostate. In der Einstellungskarte unter „Thermostat & Fühler“ sichtbar.
- Klargestellt: beliebig viele Fensterkontakte pro Raum (Pause, sobald einer offen ist).

## 0.14.7 – 2026-11-01

### Behoben
- **Sicherheit: E-Mail-Passwort im Protokoll.** Beim Einrichten der E-Mail schrieb das Protokoll
  („Einstellungen geändert“) das Passwort im Klartext mit. Jetzt steht dort nur „gesetzt“/„geändert“;
  bereits gespeicherte Einträge werden beim Start bereinigt. **Wer 0.14.0–0.14.6 genutzt hat, sollte das
  Mail-Passwort (App-Passwort) vorsichtshalber neu erzeugen.**
- **„PDF öffnen“ aus der Push-Nachricht** wurde in der Companion App abgelehnt („ungültige Anmeldung“): die
  App hängt `external_auth=1` an den Link, danach passte die Signatur nicht mehr. Berichte haben jetzt einen
  eigenen Schlüssel im Link – funktioniert in der App, im Browser und aus der Berichtskarte.
- Verlaufskarte stürzte ab („undefined is not iterable“), wenn der Verlauf nicht geladen werden konnte
  oder keine Fühler gewählt waren.

## 0.14.6 – 2026-11-01

### Behoben
- **Erste Seite ließ sich nicht scrollen** – sie sprang immer wieder nach oben. Raumkarten und Übersicht
  zeichneten sich bei *jeder* Zustandsänderung in Home Assistant neu (jede Lampe, jeder Sensor –
  mehrmals pro Sekunde). Jetzt nur noch, wenn sich am eigenen Raum etwas ändert (im Test: 180 → 0
  unnötige Neuzeichnungen in 3 Sekunden). Während gescrollt wird, zeichnen die Karten gar nicht neu,
  sondern holen es danach nach.

## 0.14.5 – 2026-11-01

### Geändert
- **E-Mail ohne Auswahlliste:** statt „PDF per E-Mail an“ mit Liste gibt es einen Schalter **„PDF per
  E-Mail“** und direkt darunter „E-Mail einrichten“. Speichern schaltet den Versand ein; ein vorhandener
  Mail-Dienst aus Home Assistant lässt sich – falls es einen gibt – im aufgeklappten Bereich wählen.

## 0.14.4 – 2026-11-01

### Neu
- **„Zugang prüfen“** beim E-Mail-Einrichten: testet Schritt für Schritt Server, Verschlüsselung,
  Anmeldung und Empfänger – ohne eine Mail zu senden – und sagt bei einem Fehler genau, woran es liegt.
- **1&1** in der Anbieterliste (smtp.1und1.de, Port 587, STARTTLS).

## 0.14.3 – 2026-11-01

### Behoben
- Nach einer Auswahl in einem Auswahlfeld der Einstellungskarte passierte scheinbar nichts, bis man
  woanders hinklickte (die Karte wartete auf das Ende der Eingabe). Jetzt wird sofort übernommen.
- „PDF per E-Mail an“ zeigt nur noch echte Mail-Dienste (SMTP, Google Mail, Mailgun, SendGrid) –
  keine Alexa-Geräte, Fernseher oder Handys mehr.

## 0.14.2 – 2026-11-01

### Geändert
- Auswahl „PDF per E-Mail an“ aufgeräumt: „Eigenes E-Mail-Konto (unten einrichten)“ steht oben, Handys
  (`notify.mobile_app_…`) tauchen nicht mehr auf, andere Mail-Dienste stehen in einer eigenen Gruppe.

## 0.14.1 – 2026-11-01

### Geändert
- „E-Mail einrichten“ steht jetzt immer direkt unter „PDF per E-Mail an“ (vorher erst nach Auswahl von
  „Raumklima“ sichtbar). Speichern schaltet den Mail-Versand automatisch ein.

## 0.14.0 – 2026-11-01

### Neu
- **„?“ hinter jeder Einstellung:** antippen klappt eine kurze Erklärung auf (Deutsch/Englisch) – was die
  Einstellung bewirkt und welcher Wert sinnvoll ist.
- **E-Mail direkt in Raumklima einrichten** – ohne YAML: bei „PDF per E-Mail an“ „Raumklima“ wählen, Anbieter
  aussuchen (Gmail, GMX, WEB.DE, Outlook, T-Online, iCloud, Posteo, IONOS füllen Server und Port aus),
  Benutzer, Passwort, Empfänger eintragen, **Speichern & Test-Mail senden**. Verständliche Fehlermeldungen
  (z. B. „App-Passwort verwenden“). Das Passwort wird nie an die Karte geschickt und ist in der
  Diagnose-Datei ausgeblendet. Ein vorhandener `notify`-Mail-Dienst kann weiter gewählt werden.

### Behoben
- **Seite sprang nach oben:** Die Karten zeichneten sich bei jeder Temperaturänderung neu, dabei sprang
  das Dashboard an den Anfang. Jetzt bleiben Höhe und Scrollposition erhalten; während man tippt oder ein
  Auswahlfeld offen hat, wartet die Einstellungskarte mit dem Aktualisieren.

## 0.13.0 – 2026-11-01

### Neu im PDF-Bericht (jetzt 4 Seiten)
- **Raumklima-Note A–F** aus Wohlfühlzeit, Feuchte und Sparen – mit Verlauf der letzten Wochen/Monate.
- **Euro-Schätzung** (optional): Heizkosten pro Jahr laut Abrechnung eintragen (*Allgemein → Gebäude &
  Schimmelschutz*) – Ersparnis in €, „1 °C weniger ≈ … € im Jahr“.
- **Räume mit Verlaufskurven** (Temperatur, Feuchte), **Rangliste** (sparsamster/wärmster Raum, beste
  Wohlfühlzeit, größte Verbesserung), **Werktag gegen Wochenende**.
- **Feuchte-Ampel** je Raum mit Problemraum, **CO₂-Auswertung**, **Lüft-Bilanz** (Anzahl, Dauer, gekippt
  > 30 min, „Bitte lüften“ → „Luft ausgetauscht“).
- **Wärmebild „Wann wird geheizt?“** (Wochentag × Uhrzeit).
- **Anwesenheit** (Vorheizen, warm bei Ankunft, Raumbelegung, Aufheizzeit je Raum) und **Zuverlässigkeit**
  (Ausfälle, Verbindungsunterbrechungen, Batteriestände).
- Saisonbericht mit **Rückblick**: erster/letzter Heiztag, kältester Tag, längste Heizpause, stärkster Monat.
- **Spartipps mit Zahlen**, z. B. Nachtabsenkung, Heizen an milden Tagen, zu warme Räume, Kippfenster.

### Geändert
- Statistik sammelt zusätzlich: Heizen je Stunde, CO₂, Ergebnis der Lüft-Hinweise, lange Lüftungen,
  Thermostat-Ausfälle und Verbindungsunterbrechungen.

## 0.12.0 – 2026-11-01

### Neu
- **PDF-Heizbericht** für Woche (sonntags 18 Uhr), Monat (am 1.) und Heizsaison (Tag nach Saisonende):
  Kennzahlen, Vergleich mit Vorzeitraum und Vorjahr (auch wetterbereinigt), Diagramm, Tabelle je Raum,
  Auffälligkeiten und Tipps. Sprache wie Home Assistant (Deutsch, sonst Englisch). Erzeugt direkt in
  Home Assistant (Bibliothek fpdf2, wird automatisch installiert).
- **Herunterladen direkt in der Berichtskarte** (signierter Link, keine Ordner), Knöpfe für einen Bericht
  „bis heute“. Ablage im Medienordner `raumklima/`.
- **Push mit „PDF öffnen“** an alle mit „Wochenbericht“, optional **E-Mail mit PDF-Anhang** über einen
  Mail-Dienst (SMTP). Einstellungen unter *Allgemein → Benachrichtigungen allgemein*.
- Statistik zählt jetzt Lüftvorgänge (wurden bisher nicht erfasst) sowie Zeiten „Raum leer – abgesenkt“
  und „belegt“ (Präsenzmelder); die Ersparnis berücksichtigt auch leere Räume.

## 0.11.0 – 2026-11-01

### Neu
- **Präsenzmelder pro Raum** (*Einstellungen → Raum → Präsenzmelder*), mmWave und PIR mit
  unterschiedlicher Gewichtung: mmWave gilt 3 min nach der letzten Meldung als leer, PIR erst nach
  20 min (sieht keine Stillsitzenden). Art automatisch aus der Geräteklasse oder fest einstellbar.
- **Jemand zu Hause:** Sieht ein Melder jemanden, wird nicht abgesenkt – auch ohne Handy.
  Standardmäßig zählen nur mmWave-Melder (PIR reagiert auch auf Haustiere), einstellbar unter
  *Allgemein → Anwesenheit*. Im Urlaub zählen Melder nie.
- **Leeren Raum absenken:** nach 30 min leer 1,5 °C weniger (beides einstellbar), nie unter „kurz weg“
  und den Schimmelschutz; sofort zurück, wenn jemand hereinkommt. „Automatisch“: nur Wohnraum, Küche,
  selten genutzt und nur mit mmWave.
- Raumkarte: „Jemand im Raum“ / „Raum leer seit … – abgesenkt“; Übersicht: Personen-Symbol.
- Lichtsignal blinkt nicht in leeren Räumen.

## 0.10.1 – 2026-11-01

### Neu
- **Wie lange ist das Fenster schon offen?** Die Raumkarte zeigt unter dem Namen „Fenster offen seit
  14:32 · 12 min“ (läuft live mit), die Übersicht die Dauer neben dem Fenster-Symbol jeder Kachel.
  Maßgeblich ist der früheste offene Fensterkontakt, ohne Kontakt die von Raumklima erkannte Öffnung.

## 0.10.0 – 2026-11-01

### Neu
- **Lichtsignal pro Raum:** Lampen auswählen (*Einstellungen → Raum → Lichtsignal*), die bei Hinweisen
  dreimal farbig blinken – blau „Bitte lüften“, orange „Bitte schließen“ / „Raum kühlt aus“, optional
  grün „Luft ausgetauscht“ und rot „Problem mit der Heizung“. Danach bekommt jede Lampe ihren alten
  Zustand zurück. Nicht in der Ruhezeit, beim Nachtlüften oder wenn niemand da ist. Knopf **Test**,
  WebSocket `raumklima/room/light_test`, Optionen `signal_lights` und `light_signals`.
- **Lüft-Countdown auf dem Sperrbildschirm:** neue Nachrichtenart „📱 Lüft-Countdown“ für Empfänger
  `notify.mobile_app_…`. Beim Lüften erscheint ein Countdown als Live-Aktivität (iPhone, iOS 17.2+)
  bzw. Live Update (Android); Farbe und Text wechseln bei „Luft ausgetauscht“, „bitte schließen“,
  „kühlt aus“; beim Schließen verschwindet er. Standardmäßig aus.
- Doku, FAQ und Handbuch (PDF) um beides ergänzt.

## 0.9.1 – 2026-11-01

### Neu
- **Handbuch als PDF** für Einsteiger, Deutsch und Englisch getrennt: Einrichtung Schritt für Schritt,
  Alltag, Einstellungen, häufige Fragen und ein kleines Lexikon. Hängt an jedem Release an
  ([Deutsch](https://github.com/Goldi5/Raumklima-2/releases/latest/download/Raumklima-Handbuch.pdf), [English](https://github.com/Goldi5/Raumklima-2/releases/latest/download/Raumklima-Manual.pdf)).
- Link **Handbuch (PDF)** oben in der Einstellungskarte – in der Sprache von Home Assistant.
- Neue Doku-Seite **Häufige Fragen** (`docs/de/faq.md`, `docs/en/faq.md`).


## 0.9.0 – 2026-11-01

### Neu
- **CO₂-Sensor** je Raum (optional, wird aus dem Bereich vorgeschlagen): ab 1000 ppm „Bitte lüften“ –
  auch wenn Lüften wegen feuchter Außenluft nicht trocknet; „Luft ausgetauscht“ erst unter 800 ppm.
  CO₂-Kachel in der Raumkarte.
- **Kalender:** Läuft ein Termin mit „Urlaub“, „Reise“ … wirkt er wie der Urlaubsschalter, mit
  „Homeoffice“, „zu Hause“ … wie „Gäste da“ (kein Absenken). Wörter einstellbar.
- **Wettervorhersage:** Räume als *Sonnenseite* markieren – bei erwarteter Sonne 1 °C weniger heizen.
  In **Frostnächten** (Vorhersage ≤ −5 °C) wird bei Abwesenheit nur halb so tief abgesenkt.
- **Gesundheitscheck:** Hinweis „Heizkörper kommt kaum hinterher“, wenn das Ventil über einen Tag
  meist fast ganz offen ist und das Ziel trotzdem selten erreicht wird (hydraulischer Abgleich,
  Vorlauftemperatur, Heizkörpergröße).
- **Geräte-Auslöser** für Automationen: Bitte lüften, bitte schließen, kühlt aus, Luft ausgetauscht,
  Fenster geöffnet/geschlossen, Heizung pausiert/läuft wieder, Gesundheitsproblem.
  `raumklima_event` hat dafür neue Typen `window`, `heating`, `health`.
- **CSV-Export** des Heizberichts (Knopf in der Berichtskarte, WebSocket `raumklima/report/export`).
- **Karten auf Englisch**, wenn Home Assistant nicht auf Deutsch eingestellt ist; Zahlen und Uhrzeiten
  im passenden Format.
- Doku: englische Seiten vollständig, Hinweise zu Matter/Thread-Thermostaten, Seite „Entwickeln“.

### Geändert
- Einstellungen aus der Einstellungskarte (Wunsch, Absenkung, Fenster-Verzögerung, Nachtlüften …)
  wirken sofort, ohne den Raum neu zu laden – Fensterzustand, Verlauf und Gesundheitsdaten bleiben
  erhalten. Nur beim Raumtyp startet der Raum kurz neu.
- Code aufgeräumt: Raum- und Zentralenlogik in Teilmodule aufgeteilt, Karte als Module mit Build
  (`frontend/`), Integrationstests mit Home Assistant, Lint (ruff) und feste Action-Versionen in der CI.

### Behoben
- Abwesenheits-Push sprach immer vom Namen der ersten Wohnung – jetzt der richtige Wohnungsname (nur bei mehreren).
- Karten: ein Präfix (`strip_prefix`) mit Sonderzeichen wurde als regulärer Ausdruck gedeutet.


## 0.8.6 – 2026-11-01

### Behoben
- Beim Neuladen eines Raums (z. B. nach einer Änderung in der Einstellungskarte) liefen die Timer für
  „Thermostat nicht erreichbar“ und „Fenster vermutlich offen“ weiter und konnten in die entladene
  Instanz schreiben; noch wartende Regeldurchläufe senden nach dem Entladen keine Befehle mehr.
- Gesundheitscheck-Karte: Raumnamen mit Sonderzeichen wie „Bad (OG)“ brachen das Kürzen des
  Wohnungs-Präfixes (regulärer Ausdruck); jetzt einfacher Textvergleich.


## 0.8.5 – 2026-11-01

### Behoben
- **Endlosschleife mit dem Thermostat:** Tuya-TRVs (TRV602Z) springen beim Setzen eines Sollwerts im
  Preset „eco“ selbst auf „comfort“. Die Integration hat jedes Mal „eco“ zurückgestellt – im Bad
  stundenlang alle ~3 s. Jetzt gelten eco/comfort/manual/heat als gleichwertig (beide regeln auf den
  Sollwert); zusätzlich: springt ein Thermostat wiederholt auf ein anderes Preset, wird es übernommen
  bzw. 30 min pausiert, und bei mehr als 40 Befehlen in 10 min bremst die Integration 15 min
  (Hinweis im Gesundheitscheck).
- Protokoll: gleiche Einträge kurz hintereinander werden zu einem Eintrag „×N“ zusammengefasst.
- Protokoll-Karte: „Ältere laden“ berücksichtigt die Filter (lud bisher nur ausgeblendete Einträge).
- Bericht: kein wetterbereinigter Vergleich mehr, wenn ein Zeitraum weniger als 72 Messstunden je Raum
  hat; „Wohlfühlzeit“ zählt einen Raum, der ohne Heizen wärmer als sein Ziel ist, als am Ziel.
- README und Doku aktualisiert; ein Test prüft künftig, dass README, Changelog und Karte zur Version passen.


## 0.8.4 – 2026-10-31

### Behoben
- Protokoll (und vorsorglich Zentrale und Bericht) konnten beim Neustart überschrieben werden, wenn
  Räume schon vor dem Laden etwas eintrugen – Home Assistant liefert dann den ungespeicherten Stand
  statt der Datei. Gespeichert wird jetzt erst nach dem Laden.


## 0.8.3 – 2026-10-31

### Geändert
- Protokoll-Karte: zusätzlich zur Live-Übertragung wird alle 5 s nachgesehen (nur neue Einträge),
  beim Zurückkehren auf den Reiter und nach einem Neustart wird nachgeladen. Anzeige „live · Uhrzeit“
  und Hinweis, wenn neue Einträge durch die Filter ausgeblendet sind („Alle zeigen“).
- WebSocket `raumklima/log` mit Parameter `after`.


## 0.8.2 – 2026-10-31

### Behoben
- „Raumfühler meldet sich nicht“ auch, wenn der Fühler seit dem Start noch keinen Wert geliefert hat.


## 0.8.1 – 2026-10-31

### Behoben
- Kurze Aussetzer der Thermostate (unter 1 min) zählen nicht mehr als Funkausfall. Sind alle
  Thermostate gleichzeitig kurz weg, wird das als Verbindungsproblem (Zigbee2MQTT/MQTT/VPN)
  erkannt: ein Hinweis „Verbindung zu den Thermostaten wackelt“ für die Wohnung und höchstens ein
  Protokolleintrag pro halbe Stunde – statt „Funk wackelt“ für jeden Raum und hunderter Einträge.
- Gesundheitscheck meldet jetzt auch einen ausgefallenen Raumfühler („Raumfühler meldet sich nicht“).
- Protokoll: Einträge vom Start vor dem Laden landen nicht mehr doppelt/an falscher Stelle.


## 0.8.0 – 2026-10-31

### Neu
- **Mehrere Wohnungen:** Einstellungen → Allgemein → Wohnung → „Wohnung anlegen“ erstellt eine
  weitere Zentrale mit eigenen Bewohnern, Zone, Empfängern, Heizsaison, Bericht und Protokoll
  (Empfänger, Ruhezeit und Wetter werden als Startwert übernommen). Räume ordnest du im Raum
  unter „Wohnung“ zu; ohne Zuordnung gehören sie zur ersten Wohnung.
- Umschalter zwischen den Wohnungen oben in der Übersicht und in den Einstellungen; jede Wohnung
  hat ihr eigenes Dashboard (Adresse einstellbar). Alle Karten und die Dashboard-Strategie
  kennen die Option `home`.
- WebSocket: `raumklima/home/create`; alle Befehle akzeptieren `home`.


## 0.7.0 – 2026-10-31

### Neu
- **Aufheizzeit lernen:** Jeder Raum merkt sich, wie schnell er warm wird (°C pro Stunde, abhängig
  von der Außentemperatur, aus den letzten 30 Aufheizvorgängen). Anzeige in den Raum-Einstellungen.
- **Vorheizen nach Ankunftszeit:** Aus der Annäherung wird die Ankunftszeit geschätzt. Braucht die
  Wohnung z. B. 50 min zum Aufheizen und jemand ist in 55 min da, wird jetzt vorgeheizt – auch weit
  vor der km-Grenze (bis 150 km). Begründung steht im Protokoll.
- **Fenster ohne Kontakt erkennen:** Fällt die Temperatur in 6 min um 1 °C (und draußen ist es
  deutlich kälter), pausiert die Heizung, bis es wieder wärmer wird (10–30 min). Pro Raum:
  Automatisch (nur ohne erreichbaren Kontakt) / Ja / Nein.
- **Feiertage je Bundesland:** Die Nacht vor einem Feiertag gilt wie Wochenende (Ruhezeit,
  Lernen). Einstellung unter Allgemein → Schlafenszeiten.

### Geändert
- „Raum kühlt aus“ kommt nur noch 3× laut, danach alle 30 min leise.
- Temperaturen im Protokoll mit Komma („Sollwert 20,5 °C“).


## 0.6.0 – 2026-10-31

### Neu
- **Schlafenszeiten lernen:** Aus dem Nachtlüften (Fenster abends auf / morgens zu) und optional aus
  **Schlaf-Signalen** (z. B. Licht im Wohnzimmer: abends 20 min alles aus = ins Bett, morgens an =
  aufgestanden) lernt die Integration die typischen Zeiten – getrennt nach Werktag und Wochenende,
  Median der letzten 6 Wochen ab 4 Nächten. Ruhezeit und Nachtlüften-Fenster werden damit nur
  **verlängert**, nie verkürzt; Morgengruß und „Bis … Uhr“ richten sich danach.
- Mit Schlaf-Signalen gilt die Ruhezeit live: Licht aus → Ruhe, Licht morgens an → wach.
- Einstellungen → Allgemein → **Schlafenszeiten**: Lernen an/aus, Signale wählen, gelernte und
  wirksame Zeiten. Alles erscheint im Protokoll.


## 0.5.0 – 2026-10-31

### Neu
- **Protokoll:** neuer Reiter (Karte `raumklima-log-card`) zeigt live, was wann warum entschieden
  wurde – Anwesenheit (mit Entfernungen), ignorierte Ortungssprünge (VPN), Heizsaison mit
  Mittelwerten, Zieltemperaturen je Raum mit Grund, Fenster/Nachtlüften, jede Nachricht mit
  Empfängern und Lautstärke, Knöpfe in der Push, Thermostat-Befehle und Aussetzer, Gesundheit,
  Änderungen von Hand und an den Einstellungen. Filter nach Raum, Kategorie und Suchtext;
  14 Tage im eigenen Speicher (belastet die HA-Datenbank nicht), auch im Diagnose-Export.
  WebSocket: `raumklima/log`, `raumklima/log/subscribe`.
- **Ruhezeit am Wochenende:** Sa und So endet die Ruhezeit später (Standard 9:00, einstellbar
  unter Allgemein → Benachrichtigungen). Gilt auch für Nachtlüften-Morgengruß und „Bis morgen früh“.


## 0.4.1 – 2026-10-30

### Neu
- **Nachtlüften:** Geht abends (20–3 Uhr, einstellbar) in einem Schlafraum ein Fenster auf, während
  jemand zu Hause ist, gilt das als Schlafen bei offenem Fenster: Heizung wartet, keine Hinweise
  „Fenster schließen“ oder „Raum kühlt aus“ (die sonst trotz Ruhezeit laut kämen). Nur unter 12 °C
  einmal eine leise Warnung; morgens zum Ende der Ruhezeit „Fenster noch offen – Heizung wartet“
  (danach höchstens alle 30 min). Pro Raum: Automatisch (Schlafzimmer, selten genutzt) / Ja / Nein.
  Eigener Zustand „Nachtlüften“ in Zeitleiste und Bericht.

### Behoben
- „Heute nicht mehr“ in der Push galt abends nur bis Mitternacht – jetzt bis zum Ende der Ruhezeit
  am nächsten Morgen (Knopf heißt dann „Bis morgen früh“).


## 0.4.0 – 2026-10-30

### Neu
- **Heizbericht:** neuer Reiter „Bericht“ (Karte `raumklima-report-card`) mit Woche/Monat:
  Heizstunden, wetterbereinigter Vergleich über Heizgradtage, Absenkstunden und geschätzte
  Ersparnis, Wohlfühlzeit, Heizbedarf pro Tag je Raum, Feuchte- und Schimmelstunden,
  „warm bei Ankunft“. Daten werden minütlich gesammelt und 400 Tage als Tageswerte gespeichert.
- **Wochenbericht** als Push sonntags 18 Uhr (Nachrichtenart „📊 Wochenbericht“).
- **Gesundheitscheck** alle 10 min: Batterien, Raum wird nicht warm, Fühler hängt, Funk,
  Fensterkontakt. Anzeige in Bericht, Einstellungen und Raum-Reiter; Sensor
  „Raumklima Allgemein Gesundheit“; Push „🩺 Gesundheit der Heizung“ (max. 1× pro Tag je Problem).
- Bestehende Push-Empfänger bekommen die beiden neuen Nachrichtenarten automatisch.
- WebSocket-Befehl `raumklima/report`.


## 0.3.1 – 2026-10-30

### Geändert
- Einstellungsseite: „Ø 24 h sammelt noch“, solange noch keine Messwerte vorliegen.
- Einstellungsmenü der Zentrale robuster.
- Dokumentation neu: ausführlich auf Deutsch und Englisch mit Screenshots (`docs/`).

## 0.3.0 – 2026-10-30

### Neu
- **Raumklima Allgemein** (Zentrale, wird automatisch angelegt): Empfänger, Ruhezeit,
  Wetterquelle, Anwesenheit und Heizsaison gelten für alle Räume. Bisherige Einstellungen
  der Räume werden übernommen.
- **Wer bekommt was:** pro Empfänger wählbar, welche Nachrichten er bekommt
  (Lüften, Schließen, Auskühlen, Luft ausgetauscht, Fenster offen bei Abwesenheit,
  Abwesenheit/Vorheizen, Heizsaison, Thermostat-Fehler); Testnachricht.
- **Abwesenheit:** Bewohner + Zone der Wohnung; Stufen „kurz weg“ (nach 30 min) und
  „länger weg“ (ab 24 h oder Urlaub) mit Absenkwerten je Raum; **Schimmelschutz** nach
  DIN 4108-2 (Temperaturfaktor je Bauart) bei längerer Abwesenheit; **Vorheizen**, wenn sich
  jemand nähert (Standard 10 km); robuste Ortung (mehrere Handys je Person, Sprungfilter
  gegen VPN-Ausreißer, Genauigkeitsfilter); Schalter Urlaub/Gäste; Drehen am Regler setzt
  die Absenkung 3 h aus.
- **Heizsaison & Heizgrenze:** Saison (Standard 1.10.–30.4.), Heizgrenze nach Tagesmittel
  aus 24 h Messung + 24 h Vorhersage mit Hysterese, Kälteeinbruch-Regel, Betriebsarten
  Automatisch/Immer/Pause, „Heute heizen“, 16-°C-Sicherung, Sommerpflege der Ventile.
- **Neue Hinweise:** „Fenster offen, niemand da“; keine Lüft-Erinnerungen, wenn niemand da ist.
- **Einstellungsseite** im Dashboard komplett bearbeitbar (Allgemein + je Raum).
- **Neuer Einrichtungsassistent:** 3 kurze Schritte mit Vorschlägen aus dem Bereich,
  Technik unter „Erweitert“, Allgemein nur beim ersten Raum.
- Karten zeigen Anwesenheit, Heizbetrieb und abgesenkte Zieltemperaturen.

## 0.2.7 – 2026-10-30

### Geändert
- Zeitleiste „Heizung & Fenster“ ruhiger: Pro Abschnitt (mind. 2 min, einstellbar über
  `min_segment_seconds`, bei langen Zeiträumen automatisch größer) wird der überwiegende
  Zustand gezeigt – kein Flackern mehr durch kurzes Heizt ↔ Erreicht beim Regeln.
- Strategie „Verlauf“: Luftfeuchte und Zeitleiste über die ganze Breite.

## 0.2.6 – 2026-10-30

### Geändert
- Einstellungskarte größer und luftiger (größere Schrift, Regler, Schalter);
  Reiter „Einstellungen“ der Strategie nutzt die volle Breite.
- Ruhezeiten ohne Sekunden (22:00 statt 22:00:00).
- Strategie „Verlauf“: Wettervorhersage oben über die ganze Breite.

## 0.2.5 – 2026-10-30

### Neu
- **Einstellungskarte** `custom:raumklima-settings-card`: Übersicht „Wer bekommt was“
  (Empfänger je Raum, Hinweise aus = durchgestrichen), „Wann gemeldet wird“ mit den
  aktuellen Grenzwerten, Ruhezeit/Wiederholung/Wetterquelle und Tabelle aller Räume.
  Pro Raum: Regler mit +/−, Schalter, Geräte, Kalibrierung und Übertragungsstatus.
- Das Thermostat liefert die Einstellungen als Attribut `settings` (nicht im Verlauf
  gespeichert).
- Die Dashboard-Strategie nutzt die Karte im Reiter „Einstellungen“.

## 0.2.4 – 2026-10-30

### Neu
- **Verlaufskarte** `custom:raumklima-history-card` im Stil der Raumkarten:
  Raumtemperatur, Luftfeuchte oder Zeitleiste „Heizung & Fenster“; Zeitraum
  6 h / 24 h / 7 Tage umschaltbar, Wohlfühlbereich als Band, Raum-Chips mit
  aktuellem Wert zum Ein-/Ausblenden, Tooltip mit allen Räumen.
- Die Dashboard-Strategie nutzt im Reiter „Verlauf“ jetzt diese Karte statt der
  Standard-Diagramme.

## 0.2.3 – 2026-10-30

### Behoben
- Dashboard-Strategie „Raumklima“ meldete „Timeout waiting for strategy element“:
  Die Karte wird jetzt automatisch als **Dashboard-Ressource** eingetragen (und bei
  Updates mit neuer Version aktualisiert), damit HA sie vor dem Dashboard-Aufbau lädt.

## 0.2.2 – 2026-10-30

### Neu
- **Wunschtemperatur** pro Raum (optional, sonst Standard des Raumtyps). Gilt beim
  ersten Start und beim Einschalten eines Raums, der aus war (statt 5 °C o. Ä.).
- **Dashboard-Strategie „Raumklima“**: im Dialog „Dashboard hinzufügen“ wählbar
  (HA 2026.5+), baut Räume/Verlauf/Einstellungen automatisch auf.

### Geändert
- Raumkarte: Skala 14–26 °C (erweitert sich bei Bedarf), Bogen zeigt Ist-Temperatur,
  Knopf das Ziel, bei „Aus“ kein Ziel-Knopf.
- Übersichtskarte: Kachelraster statt langer Zeilen, Option `strip_prefix`.
- Verlauf: ein Diagramm für alle Raumtemperaturen bzw. Feuchten statt einzelner
  Kurven, Zeitleisten statt Ventil-Strichen.

## 0.2.1 – 2026-10-30

### Behoben
- Regler (Feuchtegrenze, Mindesttemperatur, max. Abkühlung) zeigten nach dem
  Ändern weiter den alten Wert an.
- Wird der Raumtyp geändert, gelten jetzt dessen Standardwerte (z. B. Bad 75 %,
  Schlafzimmer 16 °C) statt der zuvor gespeicherten.

## 0.2.0 – 2026-10-30

### Neu
- **Lüftungsassistent:** Bitte lüften / Fenster schließen / Raum kühlt aus /
  Luft ausgetauscht – mit Außenklima (Wetter-Entität), absoluter Feuchte und
  empfohlener Lüftdauer nach Außentemperatur.
- **Benachrichtigungen** an frei wählbare notify-Dienste, iPhone-Knöpfe
  (Erledigt, In 15 min erinnern, Heute nicht mehr), Ruhezeiten, optionale
  Sprachansagen.
- Neue Entitäten: Lüftung, Taupunkt, absolute Feuchte, empfohlene Lüftdauer,
  Schimmelrisiko, Regler für Feuchtegrenze/Mindesttemperatur/max. Abkühlung,
  Schalter für Benachrichtigungen; Ventilstellung als Attribut.
- **Raumklima-Karte** (`custom:raumklima-card`) und **Übersichtskarte**
  (`custom:raumklima-overview-card`), automatisch geladen.
- Einrichtungsassistent: neuer Schritt „Lüften & Benachrichtigungen“ mit Raumtyp.
- Ereignis `raumklima_event` für eigene Automationen.

## 0.1.3 – 2026-10-30

### Behoben
- Nach einem Preset-Wechsel meldet der TRV602Z den gespeicherten Wert (z. B.
  `eco_temperature`) erst im nächsten Update. Dieser wurde als neue
  Solltemperatur übernommen. Jetzt gilt eine Schonfrist von 60 s, in der
  Sollwert-Änderungen ignoriert und der eigene Sollwert wiederhergestellt wird.

### Geändert
- Raumklima erscheint jetzt unter **Integrationen** statt unter **Helfer**.

## 0.1.2 – 2026-10-30

### Behoben
- Meldet das TRV noch keinen Kalibrier-Offset (Zustand `unknown`, typisch bei
  Tuya-TRVs bis zum ersten Setzen), wurde nie kalibriert. Raumklima sendet jetzt
  einmalig `0` als Startwert und kalibriert danach normal.

## 0.1.1 – 2026-10-30

### Neu
- Option **„Preset zum Heizen (An)“** pro Raum im Kalibrierungs-Schritt
  (Standard: automatisch).

### Geändert
- Die Automatik wählt das An-Preset in der Reihenfolge `manual` → `heat` → `eco`
  → `comfort` und meidet `on`, `auto`, `antifrost` usw.

### Behoben
- **TRV602Z:** Das Preset `on` bedeutet „Ventil dauerhaft offen“. Bisher konnte
  Raumklima es als An-Preset wählen, wodurch der Raum ungeregelt durchheizte.
- Ein Preset-Wechsel am TRV (z. B. auf `eco`, das `eco_temperature` lädt) wurde
  als neue Solltemperatur übernommen. Jetzt stellt Raumklima Preset und Sollwert
  wieder her.

## 0.1.0 – 2026-10-29

Erste Version: virtuelles Thermostat mit externem Fühler (automatischer Offset),
Fensterlogik mit getrennten Verzögerungen, Sync-Prüfung mit Wiederholung bei
Verbindungsabbrüchen, Notbetrieb bei Fühlerausfall, Einrichtung über die
Oberfläche (Deutsch/Englisch).
