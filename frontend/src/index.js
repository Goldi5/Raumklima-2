/*
 * Raumklima-Karten – werden von der Integration automatisch geladen.
 *   type: custom:raumklima-card          (ein Raum)
 *   type: custom:raumklima-overview-card (alle Räume + Außenklima)
 * Quelltext: frontend/src – gebaut mit `npm run build`.
 */
import { RK_VERSION, setLang, t } from "./shared.js";
import { RaumklimaCard, RaumklimaMediumCard } from "./cards/room.js";
import { RaumklimaOverviewCard } from "./cards/overview.js";
import { RaumklimaHistoryCard } from "./cards/history.js";
import { RaumklimaSettingsNeuCard } from "./cards/settings_neu.js";
import { RaumklimaReportCard } from "./cards/report.js";
import { RaumklimaLogCard } from "./cards/log.js";
import { RaumklimaEnergyCard } from "./cards/energy.js";
import { RaumklimaLearningCard } from "./cards/learning.js";
import { RaumklimaDemoCard } from "./cards/demo.js";
import { RaumklimaDashboardStrategy } from "./cards/strategy.js";

if (!customElements.get("raumklima-card")) customElements.define("raumklima-card", RaumklimaCard);
if (!customElements.get("raumklima-medium-card")) customElements.define("raumklima-medium-card", RaumklimaMediumCard);
if (!customElements.get("raumklima-overview-card")) customElements.define("raumklima-overview-card", RaumklimaOverviewCard);
// Sprache für die Kartenauswahl schon vor dem ersten „hass“ (HA speichert sie im Browser)
let storedLang = null;
try { storedLang = JSON.parse(localStorage.getItem("selectedLanguage") || "null"); } catch (e) { storedLang = null; }
setLang({ language: storedLang || navigator.language || "de" });

window.customCards = window.customCards || [];
if (!window.customCards.find((c) => c.type === "raumklima-card")) {
  window.customCards.push(
    { type: "raumklima-card", name: t("Raumklima – Raum"), description: t("Thermostat, Lüften und Klima eines Raums"), preview: true },
    { type: "raumklima-medium-card", name: t("Raumklima – Raum kompakt"), description: t("Kompakte Raumkarte mit Ist, Ziel und schneller Regelung"), preview: true },
    { type: "raumklima-overview-card", name: t("Raumklima – Übersicht"), description: t("Alle Räume und Außenklima auf einen Blick"), preview: true },
    { type: "raumklima-settings-card", name: t("Raumklima – Einstellungen"), description: t("Was eingestellt ist, wer welche Hinweise bekommt – mit Reglern"), preview: false },
    { type: "raumklima-history-card", name: t("Raumklima – Verlauf"), description: t("Temperatur, Luftfeuchte oder Zeitleiste aller Räume"), preview: false },
    { type: "raumklima-log-card", name: t("Raumklima – Protokoll"), description: t("Was wann warum entschieden wurde – live, mit Filtern"), preview: false },
    { type: "raumklima-report-card", name: t("Raumklima – Heizbericht"), description: t("Woche und Monat: Heizstunden, Ersparnis, wetterbereinigter Vergleich, Gesundheit"), preview: false },
    { type: "raumklima-energy-card", name: t("Raumklima – Energie"), description: t("Zähler, Tarif und Kosten im Zeitraum"), preview: false },
    { type: "raumklima-learning-card", name: t("Raumklima – Lernen"), description: t("Was Raumklima aus deinen Daten gelernt hat"), preview: false },
    { type: "raumklima-demo-card", name: t("Raumklima – Demo"), description: t("Simulierte Räume ohne Hardware"), preview: true },
  );
}
if (!customElements.get("raumklima-settings-card")) customElements.define("raumklima-settings-card", RaumklimaSettingsNeuCard);
if (!customElements.get("raumklima-history-card")) customElements.define("raumklima-history-card", RaumklimaHistoryCard);
if (!customElements.get("raumklima-log-card")) customElements.define("raumklima-log-card", RaumklimaLogCard);
if (!customElements.get("raumklima-report-card")) customElements.define("raumklima-report-card", RaumklimaReportCard);
if (!customElements.get("raumklima-energy-card")) customElements.define("raumklima-energy-card", RaumklimaEnergyCard);
if (!customElements.get("raumklima-learning-card")) customElements.define("raumklima-learning-card", RaumklimaLearningCard);
if (!customElements.get("raumklima-demo-card")) customElements.define("raumklima-demo-card", RaumklimaDemoCard);
if (!customElements.get("ll-strategy-dashboard-raumklima")) customElements.define("ll-strategy-dashboard-raumklima", RaumklimaDashboardStrategy);
window.customStrategies = window.customStrategies || [];
if (!window.customStrategies.find((x) => x.type === "raumklima")) {
  window.customStrategies.push({
    type: "raumklima",
    strategyType: "dashboard",
    name: "Raumklima",
    description: t("Heizung, Lüften und Klima aller Raumklima-Räume – baut sich automatisch auf"),
    documentationURL: "https://github.com/Goldi5/Raumklima-2",
  });
}
console.info(`%c RAUMKLIMA-CARD %c ${RK_VERSION} `, "background:#ff7a45;color:#fff;border-radius:4px 0 0 4px;padding:2px 6px", "background:#2ec4a6;color:#fff;border-radius:0 4px 4px 0;padding:2px 6px");
