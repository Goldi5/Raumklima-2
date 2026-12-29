// ⋮-Menüs der Einstellungen: selten gebrauchte Knöpfe hinter einem Symbol statt als lange Reihe.
import { rkManualUrl, t } from "../../shared.js";

const HINT_KEY = "raumklima-settings-menu-seen";

// Kann der Browser nichts speichern (voll, gesperrt), gilt „gesehen“ wenigstens bis zum Neuladen.
const seenNow = new Set();
export const hintSeen = (key) => {
  if (seenNow.has(key)) return true;
  try { return !!localStorage.getItem(key); } catch (e) { return true; }
};
export const markHint = (key) => {
  seenNow.add(key);
  try { localStorage.setItem(key, "1"); } catch (e) { /* nicht speicherbar */ }
};

const item = (attr, icon, label, tip = "", cls = "") =>
  `<button class="${cls}" ${attr}${tip ? ` title="${t(tip)}"` : ""}><ha-icon icon="${icon}"></ha-icon><span>${t(label)}</span></button>`;

const menu = (id, label, face, body) =>
  `<details class="kmenu ${id}"><summary aria-label="${t(label)}" title="${t(label)}">${face}<ha-icon icon="mdi:dots-vertical"></ha-icon></summary><div class="kpop">${body}</div></details>`;

/** Kopfzeile: Hilfe, Prüfen und Sichern, Darstellung. */
export function mainMenuHtml(card) {
  const head = (label) => `<div class="khead">${t(label)}</div>`;
  return menu("kmain", "Mehr", "", `${head("Hilfe")}
    <a href="${rkManualUrl()}" target="_blank" rel="noopener" title="${t("Anleitung, Funktionen und häufige Fragen")}"><ha-icon icon="mdi:book-open-variant"></ha-icon><span>${t("Handbuch (PDF)")}</span></a>
    ${item("data-onboard", "mdi:rocket-launch-outline", "Einrichtungsassistent", "Führt Schritt für Schritt durch die Einrichtung")}
    ${item("data-bug", "mdi:bug-outline", "Fehler melden", "Öffnet ein neues GitHub-Issue mit Version, Home-Assistant-Version und Thermostat-Modell – ohne Raumnamen oder Entitäten")}
    ${head("Prüfen und sichern")}
    ${item("data-selftest", "mdi:clipboard-check-outline", "Selbsttest", "Prüft Wohnung, Räume, Thermostate, Fühler und Erreichbarkeit")}
    ${item("data-diag", "mdi:file-download-outline", "Diagnose", "Alle Werte, Entitäten und die letzten Log-Zeilen als Datei")}
    ${item("data-backup", "mdi:content-save-outline", "Sichern", "Alle Einstellungen als Datei sichern – ohne Passwörter")}
    ${card._admin ? item("data-restore", "mdi:file-restore-outline", "Wiederherstellen", "Sicherung einspielen – Räume werden über ihren Namen zugeordnet") : ""}
    ${head("Darstellung")}
    ${item("data-nav2", card._nav2 ? "mdi:table-large" : "mdi:view-dashboard-outline", card._nav2 ? "Nach Räumen sortieren" : "Nach Bereichen sortieren", "Zwischen neuer Bereichsnavigation und klassischer Ansicht wechseln")}
    ${card._admin && card._layout ? item('data-lsettings="true"', "mdi:view-dashboard-outline", "Neue Ansicht", "Zur neuen Einstellungsseite – zurück geht es über das Menü oben rechts") : ""}`);
}

/** Raumzeile: kopieren, übernehmen, zurücksetzen, löschen. Leer, wenn es hier nichts zu tun gibt. */
export function roomMenuHtml(card, room, changed) {
  const id = (room.attrs.settings || {}).entry_id;
  const body = [
    card._admin ? item(`data-copyroom="${room.id}"`, "mdi:content-copy", "Raum kopieren") : "",
    card._admin && changed ? item(`data-applyall="${room.id}"`, "mdi:content-duplicate", "Für alle Räume übernehmen") : "",
    changed ? item(`data-resetroom="${room.id}"`, "mdi:backup-restore", "Auf Standard zurücksetzen") : "",
    card._admin && id ? `<hr>${item(`data-deleteroom="${id}"`, "mdi:delete-outline", "Raum löschen", "", "bad")}` : "",
  ].join("");
  return body ? menu("kroom", "Raum: kopieren, zurücksetzen, löschen", `<span>${t("Raum")}</span>`, body) : "";
}

/** Einmaliger Hinweis, wohin die Knöpfe gewandert sind. */
export function menuHintHtml() {
  if (hintSeen(HINT_KEY)) return "";
  return `<div class="khint"><span>${t("Handbuch, Diagnose und mehr findest du jetzt oben rechts im Menü.")}</span><button data-khint>${t("Verstanden")}</button></div>`;
}

const seen = (root) => {
  markHint(HINT_KEY);
  const hint = root.querySelector(".khint");
  if (hint) hint.remove();
};

/** Einmal je Karte: schließen bei Auswahl, Tipp daneben und Escape; nur ein Menü gleichzeitig. */
export function bindMenus(card) {
  if (card._menusBound) return;
  card._menusBound = true;
  const root = card.shadowRoot;
  const closeAll = (keep) => root.querySelectorAll("details.kmenu[open]").forEach((d) => { if (d !== keep) d.open = false; });
  root.addEventListener("click", (ev) => {
    const el = ev.target.closest ? ev.target : null;
    if (el && el.closest("[data-khint]")) seen(root);
    if (el && el.closest(".kmain > summary")) seen(root);
    closeAll(el && !el.closest(".kpop button, .kpop a") ? el.closest("details.kmenu") : null);
  });
  root.addEventListener("keydown", (ev) => {
    const open = ev.key === "Escape" && root.querySelector("details.kmenu[open]");
    if (!open) return;
    open.open = false;
    open.querySelector("summary").focus();
  });
  // Tipps außerhalb der Karte
  document.addEventListener("click", (ev) => { if (card.isConnected && !ev.composedPath().includes(card)) closeAll(null); });
}
