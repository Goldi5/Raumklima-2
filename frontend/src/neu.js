/* Raumklima – TEST der neuen Einstellungen. Karte: custom:raumklima-settings-neu-card. Verändert die normale Oberfläche nicht. */
import { setLang } from "./shared.js";
import { RaumklimaSettingsNeuCard } from "./cards/settings_neu.js";

setLang({ language: navigator.language || "de" });
if (!customElements.get("raumklima-settings-neu-card")) customElements.define("raumklima-settings-neu-card", RaumklimaSettingsNeuCard);
window.customCards = window.customCards || [];
if (!window.customCards.find((c) => c.type === "raumklima-settings-neu-card")) {
  window.customCards.push({ type: "raumklima-settings-neu-card", name: "Raumklima – Einstellungen (Test)", description: "Neue Oberfläche zum Ausprobieren", preview: false });
}
