// Zeitplan-Overlay der Raumkarten (#138): Woche ansehen, Zeitfenster ändern, hinzufügen, löschen.
// Eigenes Element am <body> mit <dialog>: liegt über allem und bleibt stehen, wenn die Karte neu zeichnet.
import { esc, fmt, schedDayName, t } from "../shared.js";

const DAYS = [0, 1, 2, 3, 4, 5, 6];
const MAX = 30;
const pad = (n) => String(n).padStart(2, "0");
const mins = (v) => { const [h, m] = String(v || "00:00").split(":").map((x) => parseInt(x, 10) || 0); return h * 60 + m; };
const on = (w, d) => !w.days.length || w.days.includes(d);

/** Arbeitskopie: Quellen und „auch bei Abwesenheit“ bleiben erhalten, auch wenn sie hier nicht zu sehen sind. */
export function schedDraft(list) {
  return (list || []).map((w) => ({
    days: [...(w.days || [])], start: w.start || "19:00", end: w.end || "21:00",
    temperature: Number(w.temperature ?? 21), sources: [...(w.sources || [])], always: !!w.always,
  }));
}

/** Tag umschalten. Leere Liste heißt „täglich“, der letzte Tag lässt sich nicht abwählen. */
export function schedToggleDay(days, d) {
  const cur = days.length ? days : DAYS;
  const next = cur.includes(d) ? cur.filter((x) => x !== d) : [...cur, d].sort((a, b) => a - b);
  if (!next.length) return days;
  return next.length === 7 ? [] : next;
}

/** Balken eines Tages in Minuten; Fenster über Mitternacht laufen am Folgetag weiter. */
export function schedBars(list, d) {
  const out = [];
  list.forEach((w, i) => {
    const a = mins(w.start), b = mins(w.end);
    if (b > a) { if (on(w, d)) out.push([i, a, b]); return; }
    if (on(w, d)) out.push([i, a, 1440]);
    if (on(w, (d + 6) % 7) && b > 0) out.push([i, 0, b]);
  });
  return out;
}

/** Darf dieser Benutzer hier ändern? Sonst kommt der Grund als Text zurück. */
export function schedLock(hass, a) {
  const s = (a && a.settings) || {};
  const src = s.schedule_source || "own";
  if (src === "helper") return t("Dieser Raum folgt gerade einem Zeitplan-Helfer aus Home Assistant. Ändern geht dort.");
  if (src.startsWith("room:")) return t("Dieser Raum übernimmt den Zeitplan von {r}. Ändere ihn dort, dann gilt er hier mit.", { r: src.slice(5) });
  if (!(hass && hass.user && hass.user.is_admin) && !s.schedule_users) return t("Ändern darf hier nur ein Administrator. Er kann es in den Raumklima-Einstellungen unter Wohnung für alle freigeben.");
  return "";
}

const CSS = `
:host{--on:var(--primary-color,#03a9f4)}
dialog{box-sizing:border-box;width:min(560px,100vw);max-width:100vw;max-height:92vh;max-height:92dvh;margin:auto;padding:0;border:0;border-radius:20px;overflow:hidden;
 background:var(--ha-card-background,var(--card-background-color,#fff));color:var(--primary-text-color,#212121);font-family:inherit;font-size:16px;box-shadow:0 12px 40px rgba(0,0,0,.35)}
dialog[open]{display:flex;flex-direction:column}
dialog::backdrop{background:rgba(0,0,0,.5)}
button,select{font:inherit;color:inherit}
button{cursor:pointer}
button:disabled,select:disabled{cursor:default;opacity:.6}
button:focus-visible,select:focus-visible{outline:2px solid var(--on);outline-offset:2px}
header{display:flex;align-items:center;gap:12px;padding:16px 12px 8px 20px}
header h2{flex:1;margin:0;font-size:1.2rem;font-weight:600;line-height:1.3;overflow-wrap:anywhere}
header h2 small{display:block;font-size:.875rem;font-weight:400;color:var(--secondary-text-color,#727272)}
.x{width:44px;height:44px;border:0;border-radius:50%;background:transparent;display:grid;place-items:center}
main{overflow:auto;padding:4px 20px 16px;display:flex;flex-direction:column;gap:16px}
.axis,.day>div{margin-left:36px}
.axis{display:flex;justify-content:space-between;font-size:.75rem;color:var(--secondary-text-color,#727272);font-variant-numeric:tabular-nums}
.day{position:relative;height:28px}
.day>span{position:absolute;left:0;top:0;line-height:28px;font-size:.875rem;color:var(--secondary-text-color,#727272)}
.day.today>span{color:var(--primary-text-color,#212121);font-weight:700}
.day>div{position:relative;height:28px;border-bottom:1px solid var(--divider-color,#ddd)}
.bar{position:absolute;top:3px;bottom:3px;min-width:6px;padding:0;border:0;border-radius:6px;font-size:.75rem;font-variant-numeric:tabular-nums;overflow:hidden;white-space:nowrap;
 background:color-mix(in srgb,var(--on) 26%,var(--card-background-color,#fff))}
.bar.on{background:var(--on);color:var(--text-primary-color,#fff)}
.edit{display:flex;flex-direction:column;gap:4px}
.days{display:grid;grid-template-columns:repeat(7,1fr);gap:4px;margin-bottom:4px}
.days button{height:44px;padding:0;border:1px solid var(--divider-color,#ddd);border-radius:10px;background:transparent;font-size:.875rem}
.days button.on{background:var(--on);border-color:var(--on);color:var(--text-primary-color,#fff)}
.line{display:flex;align-items:center;justify-content:space-between;gap:12px;min-height:52px}
.tm{display:flex;align-items:center;gap:6px}
select{height:44px;padding:0 8px;border:1px solid var(--divider-color,#ddd);border-radius:10px;background:var(--card-background-color,#fff);font-variant-numeric:tabular-nums}
.step{display:flex;align-items:center;gap:8px}
.step b{min-width:76px;text-align:center;font-weight:600;font-variant-numeric:tabular-nums}
.step button{width:44px;height:44px;border:1px solid var(--divider-color,#ddd);border-radius:50%;background:transparent;display:grid;place-items:center}
.txt{min-height:44px;padding:0 12px;border:0;border-radius:10px;background:transparent;display:inline-flex;align-items:center;gap:8px}
.del{align-self:flex-start;margin-left:-12px;color:var(--error-color,#db4437)}
.add{align-self:flex-start;border:1px solid var(--divider-color,#ddd)}
.note{margin:0;padding:12px 14px;border-radius:12px;background:var(--secondary-background-color,#f1f1f1);font-size:.9rem;line-height:1.45}
.none{margin:0;line-height:1.5;color:var(--secondary-text-color,#727272)}
.err{margin:0;color:var(--error-color,#db4437);font-size:.9rem}
footer{display:flex;justify-content:flex-end;gap:8px;padding:12px 20px calc(12px + env(safe-area-inset-bottom));border-top:1px solid var(--divider-color,#ddd)}
.save{background:var(--on);color:var(--text-primary-color,#fff);font-weight:600;padding:0 20px}
.save:disabled{opacity:.45}
@media (max-width:600px){dialog{width:100vw;margin:auto 0 0;border-radius:20px 20px 0 0}}
`;

export class RaumklimaScheduleDialog extends HTMLElement {
  /** Öffnen: `getHass` liefert immer den aktuellen Stand, `entity` ist das Thermostat des Raums. */
  show(getHass, entity, name) {
    this._getHass = getHass; this._entity = entity; this._name = name;
    const a = this._attrs();
    this._list = schedDraft((a.settings || {}).schedules);
    this._base = JSON.stringify(this._list);
    this._sel = this._first();
    this._lock = schedLock(getHass(), a);
    this.attachShadow({ mode: "open" }).innerHTML = `<style>${CSS}</style><dialog aria-labelledby="h"></dialog>`;
    this._dlg = this.shadowRoot.querySelector("dialog");
    this._dlg.addEventListener("cancel", (ev) => { ev.preventDefault(); this._close(); });
    this._dlg.addEventListener("click", (ev) => { if (ev.target === this._dlg) this._close(); else this._click(ev); });
    this._dlg.addEventListener("change", (ev) => this._time(ev));
    this._draw();
    this._dlg.showModal();
  }

  _attrs() { const h = this._getHass(); const st = h && h.states[this._entity]; return (st && st.attributes) || {}; }

  /** Zu Beginn das Fenster zeigen, das heute gilt. */
  _first() {
    const now = new Date(), d = (now.getDay() + 6) % 7, m = now.getHours() * 60 + now.getMinutes();
    const bars = schedBars(this._list, d);
    const hit = bars.filter(([, a, b]) => m >= a && m < b).pop() || bars.filter(([, a]) => a > m).sort((x, y) => x[1] - y[1])[0] || bars[0];
    return hit ? hit[0] : 0;
  }

  _dirty() { return !this._lock && JSON.stringify(this._list) !== this._base; }

  _close(force) {
    if (this._busy) return;
    if (!force && this._dirty() && !window.confirm(t("Änderungen verwerfen?"))) return;
    this._dlg.close();
    this.remove();
  }

  _sel2(which, value) {
    const [h, m] = [Math.floor(mins(value) / 60), mins(value) % 60];
    const opt = (list, cur) => list.map((x) => `<option value="${x}" ${x === cur ? "selected" : ""}>${pad(x)}</option>`).join("");
    const quarter = [0, 15, 30, 45];
    const mm = quarter.includes(m) ? quarter : [...quarter, m].sort((a, b) => a - b);
    const dis = this._lock || this._busy ? "disabled" : "";
    const l = which === "start" ? t("Von") : t("Bis");
    return `<div class="line"><span>${l}</span><span class="tm">
      <select data-t="${which}|h" aria-label="${esc(`${l}, ${t("Stunde")}`)}" ${dis}>${opt(Array.from({ length: 24 }, (_, i) => i), h)}</select>:
      <select data-t="${which}|m" aria-label="${esc(`${l}, ${t("Minute")}`)}" ${dis}>${opt(mm, m)}</select></span></div>`;
  }

  _draw() {
    const list = this._list, ro = !!this._lock, dis = ro || this._busy ? "disabled" : "";
    if (this._sel >= list.length) this._sel = Math.max(0, list.length - 1);
    const today = (new Date().getDay() + 6) % 7;
    const week = `<div><div class="axis"><span>0</span><span>6</span><span>12</span><span>18</span><span>24</span></div>${DAYS.map((d) => `<div class="day ${d === today ? "today" : ""}"><span>${esc(schedDayName(d))}</span><div>${
      schedBars(list, d).map(([i, a, b]) => {
        const w = list[i];
        return `<button class="bar ${i === this._sel ? "on" : ""}" data-w="${i}" style="left:${(a / 14.4).toFixed(2)}%;width:${((b - a) / 14.4).toFixed(2)}%" aria-label="${esc(`${schedDayName(d)} ${w.start} – ${w.end}, ${fmt(w.temperature)} °C`)}">${b - a >= 180 ? `${fmt(w.temperature)}°` : ""}</button>`;
      }).join("")}</div></div>`).join("")}</div>`;
    const w = list[this._sel];
    const edit = w ? `<div class="edit">
        <div class="days">${DAYS.map((d) => `<button data-d="${d}" class="${on(w, d) ? "on" : ""}" aria-pressed="${on(w, d)}" ${dis}>${esc(schedDayName(d))}</button>`).join("")}</div>
        ${this._sel2("start", w.start)}${this._sel2("end", w.end)}
        <div class="line"><span>${t("Temperatur")}</span><span class="step">
          <button data-c="-0.5" aria-label="${t("weniger")}" ${dis}><ha-icon icon="mdi:minus"></ha-icon></button><b>${fmt(w.temperature)} °C</b>
          <button data-c="0.5" aria-label="${t("mehr")}" ${dis}><ha-icon icon="mdi:plus"></ha-icon></button></span></div>
        ${ro ? "" : `<button class="txt del" data-del ${dis}><ha-icon icon="mdi:delete-outline"></ha-icon>${t("Zeitfenster löschen")}</button>`}
      </div>` : `<p class="none">${t("Noch kein Zeitfenster. Ohne Zeitplan gilt die Wunschtemperatur, solange jemand da ist.")}</p>`;
    const top = this._dlg.querySelector("main") ? this._dlg.querySelector("main").scrollTop : 0;
    const focus = this.shadowRoot.activeElement && this._mark(this.shadowRoot.activeElement);
    this._dlg.innerHTML = `<header><h2 id="h">${esc(this._name)}<small>${t("Zeitplan")}</small></h2><button class="x" data-x aria-label="${t("schließen")}"><ha-icon icon="mdi:close"></ha-icon></button></header>
      <main>${ro ? `<p class="note">${esc(this._lock)}</p>` : ""}${list.length ? week : ""}${edit}
        ${ro || list.length >= MAX ? "" : `<button class="txt add" data-add ${dis}><ha-icon icon="mdi:plus"></ha-icon>${t("Zeitfenster hinzufügen")}</button>`}
        ${this._err ? `<p class="err" role="alert">${esc(this._err)}</p>` : ""}</main>
      ${ro ? "" : `<footer><button class="txt" data-x ${this._busy ? "disabled" : ""}>${t("Abbrechen")}</button><button class="txt save" data-save ${this._dirty() && !this._busy ? "" : "disabled"}>${t("Speichern")}</button></footer>`}`;
    this._dlg.querySelector("main").scrollTop = top;
    const back = focus && this._dlg.querySelector(focus);
    if (back) back.focus({ preventScroll: true });
  }

  /** Selektor des fokussierten Elements, damit Tastatur und Vorleser beim Neuzeichnen an derselben Stelle bleiben. */
  _mark(el) {
    for (const k of ["w", "d", "c", "t"]) if (el.dataset && el.dataset[k] !== undefined) return `[data-${k}="${el.dataset[k]}"]`;
    return "";
  }

  _click(ev) {
    const b = ev.target.closest("button");
    if (!b || b.disabled) return;
    const s = b.dataset, w = this._list[this._sel];
    if (s.x !== undefined) { this._close(); return; }
    if (s.save !== undefined) { this._save(); return; }
    if (s.w !== undefined) this._sel = Number(s.w);
    else if (this._lock) return;
    else if (s.d !== undefined) w.days = schedToggleDay(w.days, Number(s.d));
    else if (s.c !== undefined) w.temperature = Math.min(30, Math.max(5, Math.round((w.temperature + Number(s.c)) * 2) / 2));
    else if (s.del !== undefined) this._list.splice(this._sel, 1);
    else if (s.add !== undefined) {
      const comfort = Number(this._attrs().comfort_temperature);
      this._list.push({ days: [], start: "19:00", end: "21:00", temperature: Number.isFinite(comfort) ? Math.round(comfort * 2) / 2 : 21, sources: [], always: false });
      this._sel = this._list.length - 1;
    }
    this._err = "";
    this._draw();
  }

  _time(ev) {
    const key = ev.target.dataset && ev.target.dataset.t, w = this._list[this._sel];
    if (!key || !w || this._lock) return;
    const [which, part] = key.split("|");
    const cur = mins(w[which]), v = Number(ev.target.value);
    w[which] = part === "h" ? `${pad(v)}:${pad(cur % 60)}` : `${pad(Math.floor(cur / 60))}:${pad(v)}`;
    this._err = "";
    this._draw();
  }

  async _save() {
    if (this._list.some((w) => w.start === w.end)) {
      this._sel = this._list.findIndex((w) => w.start === w.end);
      this._err = t("„Von“ und „Bis“ sind gleich. Bitte eine der beiden Zeiten ändern.");
      this._draw();
      return;
    }
    // Hat inzwischen jemand anders gespeichert, nicht stillschweigend überschreiben
    const live = JSON.stringify(schedDraft((this._attrs().settings || {}).schedules));
    if (live !== this._base && !window.confirm(t("Der Zeitplan wurde inzwischen an anderer Stelle geändert. Trotzdem mit deinen Zeiten überschreiben?"))) return;
    this._busy = true; this._err = ""; this._draw();
    try {
      await this._getHass().connection.sendMessagePromise({ type: "raumklima/room/schedules", entry_id: this._attrs().room, schedules: this._list });
      this._busy = false;
      this._close(true);
    } catch (e) {
      this._busy = false;
      this._err = t("Nicht gespeichert: {e}", { e: (e && e.message) || String(e) });
      this._draw();
    }
  }
}

export function openSchedule(getHass, entity, name) {
  if (!customElements.get("raumklima-schedule-dialog")) customElements.define("raumklima-schedule-dialog", RaumklimaScheduleDialog);
  const el = document.createElement("raumklima-schedule-dialog");
  document.body.appendChild(el);
  el.show(getHass, entity, name);
  return el;
}
