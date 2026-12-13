# Fehlerbehebung

**Der Raum heizt nicht, obwohl es kalt ist.**
Status-Sensor ansehen. *Heizpause*: draußen ist es mild – mit **Heute heizen** oder Betriebsart **Immer heizen** übersteuern. *Abgesenkt*: niemand gilt als zu Hause – Bewohner und Zone prüfen oder hochdrehen (setzt 3 h aus). *Fenster offen*: Kontakt prüfen.

**Das Ventil steht dauerhaft offen (TRV602Z).**
Preset „on“ heißt beim TRV602Z *Ventil offen*. Raumklima nutzt automatisch „eco“. Unter *Geräte & Technik ändern* → Raum → *Erweitert* → *Einschalten mit* sollte „Automatisch“ oder „eco“ stehen.

**Abwesenheit erkennt mich falsch, z. B. durch ein VPN.**
Raumklima ignoriert unmögliche Sprünge und ungenaue Ortungen und zählt jede Person als da, solange **eins** ihrer Handys in der Zone ist. Prüfe im Attribut `persons` von *Anwesenheit*, was ankommt. Für Besuch gibt es den Schalter **Gäste da**.

**„Thermostat reagiert nicht“.**
Das TRV hat einen Befehl nicht bestätigt (Funk, VPN, leere Batterie). Raumklima versucht es weiter, mit wachsenden Pausen von 5 bis 30 Minuten. Bei Zigbee: `NWK_NO_ROUTE` im Zigbee2MQTT-Log heißt, dass kein Weg zum Gerät besteht – oft hat ein Router (Steckdose) keinen Strom. Zigbee-Verbindung und Batterie prüfen.

**Thermostat ist ständig kurz „nicht verfügbar“ (z. B. tado lokal über HomeKit).**
Aussetzer unter 3 Minuten überbrückt Raumklima: Karte, Status und Planung zeigen so lange den letzten gültigen Stand. Befehle gehen erst wieder raus, wenn das Gerät wirklich erreichbar ist, und werden dann sofort nachgeholt. Dauert der Ausfall länger, erscheint wie gewohnt „Thermostat nicht erreichbar“.

**„Bitte Fenster schließen“ kommt, obwohl es noch feucht ist.**
Die Lüftzeit richtet sich nach der Außentemperatur. Ist der Raum noch feucht und die Luft draußen trockener, darf das Fenster bis zu 30 Minuten offen bleiben, bevor Raumklima ans Schließen erinnert. Im Bad gilt die Luft erst unter 60 % als ausgetauscht. Kühlt der Raum zu stark aus, kommt die Warnung trotzdem sofort.

**Die Karten sehen alt aus.**
Seite neu laden. In der App: Einstellungen → Companion App → *Frontend-Cache zurücksetzen*.

**Die Einstellungsseite lässt sich nicht bearbeiten.**
Ändern dürfen nur Administratoren. Andere Benutzer sehen „Nur Ansicht“.

**Diagnose für einen Fehlerbericht.**
Einstellungen → Geräte & Dienste → Raumklima → Raum oder Allgemein → ⋮ → *Diagnose herunterladen*. Dann ein Issue auf GitHub eröffnen.
