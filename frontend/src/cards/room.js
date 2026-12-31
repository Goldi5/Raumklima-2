import { rkAiringEffect, rkOccupancy, rkDark, rkLook, rkLookStyles, moldBadge, STATUS, statusFor, STYLES, VENT, esc, fmt, humTone, loc, planText, rkClock, rkTime, rkDuration, rkOpenSince, setLang, t, toneVar, rkBind, rkPaint, rkChanged, rkScrolling, rkLater, rkBattery } from "../shared.js";
import { rkSensorReading } from "../util.js";
import { openSchedule } from "./room_schedule.js";

// Boost-Fenster: Zeitstrahl und Auswahl (eigene Styles, damit die Karte unverändert bleibt)
const BOOST_CSS = `
.bsheet{margin:8px 12px 4px;padding:10px 12px;border-radius:14px;background:var(--card-background-color,#fff);box-shadow:0 2px 10px rgba(0,0,0,.12);position:relative;z-index:3}
.bshead{display:flex;align-items:center;gap:8px;font-weight:600;color:var(--primary-text-color,#111)}
.bshead ha-icon{color:var(--rk-heat,#e8590c)}
.bshead span{flex:1}
.bsx{border:0;background:transparent;font-size:22px;line-height:1;color:var(--secondary-text-color,#777);cursor:pointer}
.btl{margin:10px 0 4px}
.btlbar{position:relative;height:10px;border-radius:6px;background:rgba(120,120,120,.18);overflow:hidden}
.btlfill{position:absolute;left:0;top:0;bottom:0;border-radius:6px;background:var(--rk-heat,#e8590c);opacity:.85}
.btlticks{position:relative;height:14px;font-size:10px;color:var(--secondary-text-color,#888)}
.btlticks span{position:absolute;transform:translateX(-50%)}
.bslabel{font-size:12px;color:var(--secondary-text-color,#777);margin:2px 0 8px}
.bschips{display:flex;flex-wrap:wrap;gap:6px}
.bschip{border:1px solid rgba(120,120,120,.35);background:transparent;border-radius:999px;padding:6px 12px;font:inherit;font-size:13px;cursor:pointer;color:inherit}
@media (hover: hover){.bschip:hover{border-color:var(--rk-heat,#e8590c)}}
.bschip.def{border-color:var(--rk-heat,#e8590c);font-weight:600}
.bslabel.on{color:var(--rk-heat,#e8590c);font-weight:600}
`;

function boostMinutes(a) {
  const n = Number(a && a.settings && a.settings.boost_minutes);
  return Number.isFinite(n) && n > 0 ? Math.max(5, Math.min(240, n)) : 30;
}

/** Wunsch weicht ohne Ablaufzeit vom Grundwert ab (#91): z. B. am Thermostat gedreht, kein Zeitplan. */
export function rkHandAdjusted(a, mon, isOff) {
  if (mon || isOff || !a) return false;
  if (((a.settings && a.settings.schedules) || []).length) return false; // Zeitplan setzt den Wunsch selbst
  if (a.boost_until || a.boost_open) return false;
  const wish = Number(a.wish);
  const base = Number(a.comfort_temperature);
  if (!Number.isFinite(wish) || !Number.isFinite(base)) return false;
  return Math.abs(wish - base) >= 0.25;
}

export class RaumklimaCard extends HTMLElement {
  // Neu zeichnen ohne Springen der Seite
  set _html(html) { rkPaint(this, html); }
  static getConfigForm() {
    return {
      schema: [
        { name: "entity", required: true, selector: { entity: { domain: "climate", integration: "raumklima" } } },
        { name: "name", selector: { text: {} } },
      ],
      computeLabel: (s) => ({ entity: t("Raum (Raumklima-Thermostat)"), name: t("Anzeigename (optional)") }[s.name]),
    };
  }

  static getStubConfig(hass) {
    const e = Object.values(hass.entities || {}).find((x) => x.platform === "raumklima" && x.entity_id.startsWith("climate."));
    return { entity: e ? e.entity_id : "" };
  }

  setConfig(config) {
    if (!config.entity) throw new Error(t("Bitte ein Raumklima-Thermostat (entity) angeben"));
    this._config = { ...config, variant: config.variant === "medium" ? "medium" : "full" };
    this._pending = null;
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
  }

  connectedCallback() { this._timer = setInterval(() => this._tick(), 1000); }
  disconnectedCallback() { clearInterval(this._timer); }
  getCardSize() { return this._config && this._config.variant === "medium" ? 3 : 6; }
  getGridOptions() { return { columns: 6, min_columns: 4, rows: "auto" }; }

  set hass(hass) {
    this._hass = hass;
    setLang(hass);
    // nur neu zeichnen, wenn sich an diesem Raum etwas geändert hat – nicht bei jeder Lampe im Haus
    const st = hass.states[this._config.entity];
    const ids = [this._config.entity, ...Object.values(this._siblings()), ...((st && st.attributes.window_entities) || []), ...(st && st.attributes.dehumidifier_entity ? [st.attributes.dehumidifier_entity] : [])];
    if (!rkChanged(this, hass, ids) && this.shadowRoot && this.shadowRoot.firstChild) return;
    if (rkScrolling()) { rkLater(this, () => this._render()); return; }
    this._render();
  }

  // Entfeuchter: immer sichtbar, sobald einer gewählt ist; Antippen schaltet ihn (gilt 2 Stunden, dann regelt die Feuchte)
  _dehumBtn(a, cls) {
    if (!a.dehumidifier_entity) return "";
    const on = a.dehumidifier_active, gone = !on && a.dehumidifier_state !== "off";
    const since = on && a.dehumidifier_since ? rkDuration(Date.now() - Date.parse(a.dehumidifier_since)) : "";
    const text = gone ? t("Entfeuchter nicht erreichbar") : on ? (a.dehumidifier_maxed ? t("Entfeuchter läuft ohne Besserung") : t("Entfeuchter läuft")) : t("Entfeuchter aus");
    const tip = gone ? text : `${text}. ${on ? t("Antippen schaltet ihn aus") : t("Antippen schaltet ihn ein")}`;
    const tone = a.dehumidifier_maxed && on ? "var(--rk-warn)" : on ? "var(--rk-air)" : "var(--rk-off)";
    return `<button class="${cls} dehumbtn ${on ? "dehum" : ""}" ${gone ? "disabled" : `data-dehum="${esc(a.dehumidifier_entity)}"`} aria-pressed="${!!on}" style="--tone:${tone}" title="${esc(tip)}" aria-label="${esc(tip)}"><ha-icon icon="${on ? "mdi:air-humidifier" : "mdi:air-humidifier-off"}"></ha-icon>${cls === "chip" ? `${text}${since ? ` · ${since}` : ""}` : since ? `<span>${since}</span>` : ""}</button>`;
  }

  _siblings() {
    const reg = this._hass.entities || {};
    const me = reg[this._config.entity];
    const out = {};
    if (!me || !me.device_id) return out;
    for (const e of Object.values(reg)) {
      if (e.device_id === me.device_id && e.platform === "raumklima" && e.translation_key) out[e.translation_key] = e.entity_id;
    }
    return out;
  }

  _call(domain, service, data) { return this._hass.callService(domain, service, data); }

  _step(delta) {
    const st = this._hass.states[this._config.entity];
    if (!st) return;
    const a = st.attributes;
    const mon = a.monitor === true;
    const base = this._pending ?? a.wish ?? a.temperature ?? 20;
    const next = Math.min(a.max_temp ?? 30, Math.max(a.min_temp ?? 5, Math.round((base + delta) * 2) / 2));
    this._pending = next;
    this._render();
    clearTimeout(this._debounce);
    this._debounce = setTimeout(() => {
      this._call("climate", "set_temperature", { entity_id: this._config.entity, temperature: next });
      setTimeout(() => { this._pending = null; }, 1500);
    }, 700);
  }

  _moreInfo(entityId) {
    this.dispatchEvent(new CustomEvent("hass-more-info", { detail: { entityId }, bubbles: true, composed: true }));
  }

  // Zeitplan in einer Zeile: „20 °C bis 20:00 · danach 17 °C“ (Issue #52)
  _schedLine(a) {
    const st = a.schedule_status;
    if (!st) return "";
    const hm = (iso) => {
      const d = new Date(iso);
      if (Number.isNaN(d.getTime())) return "";
      const time = rkTime(d, { hour: "2-digit", minute: "2-digit" });
      const today = new Date();
      const days = Math.round((new Date(d.getFullYear(), d.getMonth(), d.getDate()) - new Date(today.getFullYear(), today.getMonth(), today.getDate())) / 864e5);
      if (days === 0) return time;
      if (days === 1) return t("morgen {t}", { t: time });
      return `${d.toLocaleDateString(loc(), { weekday: "short" })} ${time}`;
    };
    let text;
    if (st.active) {
      text = st.until
        ? t("Zeitplan: {v} °C bis {u} · danach {o} °C", { v: fmt(st.temp, 1), u: hm(st.until), o: fmt(st.after != null ? st.after : st.outside, 1) })
        : t("Zeitplan: {v} °C ganztägig", { v: fmt(st.temp, 1) });
    } else if (st.next) {
      text = t("Zeitplan: ab {u} {v} °C · bis dahin {o} °C", { u: hm(st.next), v: fmt(st.next_temp, 1), o: fmt(st.outside, 1) });
    } else {
      text = t("Zeitplan: kein Fenster in den nächsten 24 h · {o} °C", { o: fmt(st.outside, 1) });
    }
    return `<div class="since sched"><ha-icon icon="mdi:calendar-clock"></ha-icon><span>${esc(text)}</span></div>`;
  }

  _boostSheet(a) {
    const active = !!(a.boost_until || a.boost_open);
    const until = a.boost_until ? Date.parse(a.boost_until) : null;
    const mins = until ? Math.max(0, Math.round((until - Date.now()) / 60000)) : null;
    const span = 360; // 6 h Zeitstrahl
    const width = mins == null ? 100 : Math.min(100, (mins / span) * 100);
    const ticks = [0, 1, 2, 3, 4, 5, 6].map((h) => {
      const d = new Date(Date.now() + h * 3600000);
      return `<span style="left:${(h / 6) * 100}%">${h === 6 ? "" : d.toLocaleTimeString(loc(), { hour: "2-digit" })}</span>`;
    }).join("");
    const chip = (mode, min, label, isDef = false) => `<button class="bschip${isDef ? " def" : ""}" data-bs="${mode}"${min ? ` data-min="${min}"` : ""}>${label}</button>`;
    const def = Number(boostMinutes(a));
    // feste Dauern; ist die Standarddauer eine davon, wird sie dort markiert statt doppelt gezeigt (#88)
    const fixed = [[15, t("15 min")], [30, t("30 min")], [60, t("1 h")], [120, t("2 h")]];
    return `<style>${BOOST_CSS}</style>
      <div class="bsheet">
        <div class="bshead"><ha-icon icon="mdi:fire"></ha-icon><span>${t("Wärmer für kurze Zeit")}</span><button class="bsx" data-bsclose aria-label="${t("schließen")}">×</button></div>
        <div class="btl">
          <div class="btlbar"><i class="btlfill" style="width:${width}%"></i></div>
          <div class="btlticks">${ticks}</div>
        </div>
        <div class="bslabel ${active ? "on" : ""}">${active ? (mins == null ? t("Boost läuft ohne Zeitlimit") : t("Boost läuft noch {m} min", { m: mins })) : t("Noch nicht gestartet – Dauer wählen")}</div>
        <div class="bschips">
          ${fixed.some(([m]) => m === def) ? "" : chip("minutes", null, `${t("{n} min", { n: def })} (${t("Standard")})`, true)}
          ${fixed.map(([m, label]) => chip("minutes", m, m === def ? `${label} (${t("Standard")})` : label, m === def)).join("")}
          ${chip("next", null, t("Bis Zeitfenster"))}${chip("unlimited", null, t("Ohne Limit"))}
          ${active ? chip("off", null, t("Beenden")) : ""}
        </div>
      </div>`;
  }

  async _resume() {
    const st = this._hass && this._hass.states[this._config.entity];
    const entry = st && st.attributes && st.attributes.room;
    if (!entry) return;
    try {
      await this._hass.connection.sendMessagePromise({ type: "raumklima/room/resume", entry_id: entry });
      this._pending = null;
      this._render();
    } catch (e) {
      console.error("raumklima resume:", e);
    }
  }

  async _boost(mode, minutes) {
    const st = this._hass.states[this._config.entity];
    const entry = st && st.attributes && st.attributes.room;
    if (!entry) return;
    const payload = { type: "raumklima/boost", entry_id: entry, mode };
    if (minutes) payload.minutes = Number(minutes);
    try {
      await this._hass.connection.sendMessagePromise(payload);
    } catch (e) {
      console.error("raumklima boost:", e);
    }
    this._boostOpen = false;
    this._render();
  }

  /** #133: Fenster-Knopf (pro Raum in den Einstellungen aktivierbar): Fenster von Hand als offen/zu melden. */
  _winBtn(a, winOpen, cls) {
    const contact = !!a.window_contact_open && !a.window_contact_ignored && !a.window_virtual;
    const title = contact ? t("Der Kontakt meldet offen – antippen, wenn er defekt oder leer ist: der Raum gilt dann als geschlossen, bis der Kontakt wechselt")
      : a.window_contact_ignored ? t("Kontakt wird ignoriert bis zu seinem nächsten Wechsel – antippen meldet das Fenster offen")
      : winOpen ? t("Fenster ist zu – antippen, dann heizt der Raum gleich weiter")
      : t("Fenster ist offen – antippen, dann pausiert die Heizung");
    return `<button class="${cls} winbtn ${winOpen ? "open" : ""}" data-winset title="${esc(title)}" aria-label="${esc(title)}"><ha-icon icon="${winOpen ? "mdi:window-open-variant" : "mdi:window-closed-variant"}"></ha-icon></button>`;
  }

  async _winSet() {
    const st = this._hass.states[this._config.entity];
    const a = (st && st.attributes) || {};
    if (!a.room) return;
    // Kontakt meldet offen und wird übergangen: nicht aus Versehen auslösen
    const contactOpen = !!a.window_contact_open && !a.window_contact_ignored && !a.window_virtual;
    if (contactOpen
      && typeof window.confirm === "function"
      && !window.confirm(t("Kontakt wirklich als defekt melden? Der Raum gilt dann als geschlossen und heizt weiter, bis der Kontakt das nächste Mal von selbst wechselt."))) return;
    try {
      if (a.window_virtual) await this._hass.connection.sendMessagePromise({ type: "raumklima/room/window_closed", entry_id: a.room });
      else await this._hass.connection.sendMessagePromise({ type: "raumklima/room/window_set", entry_id: a.room, open: contactOpen ? false : a.window_contact_ignored ? true : !a.window_manual });
    } catch (e) {
      console.error("raumklima window:", e);
    }
  }

  /** #118: Party des Raums starten/beenden – läuft die der Wohnung, wird diese beendet. */
  async _party() {
    const st = this._hass.states[this._config.entity];
    const a = (st && st.attributes) || {};
    if (!a.room) return;
    try {
      if (a.party_until && !a.party_room) {
        await this._hass.connection.sendMessagePromise({ type: "raumklima/hub/action", action: "party", value: false, ...(a.home ? { home: a.home } : {}) });
      } else {
        await this._hass.connection.sendMessagePromise({ type: "raumklima/room/party", entry_id: a.room, ...(a.party_until ? { hours: 0 } : {}) });
      }
    } catch (e) {
      console.error("raumklima party:", e);
    }
  }

  _tick() {
    const bl = this.shadowRoot && this.shadowRoot.querySelector("[data-boostleft]");
    if (bl && this._boostUntil) {
      const m = Math.max(0, Math.round((this._boostUntil - Date.now()) / 60000));
      bl.textContent = t("noch {m} min", { m });
    }
    const since = this.shadowRoot && this.shadowRoot.querySelector("[data-since]");
    if (since && this._winSince) since.textContent = t("Fenster offen seit {c} · {d}", { c: rkClock(this._winSince), d: rkDuration(Date.now() - this._winSince) });
    const empty = this.shadowRoot && this.shadowRoot.querySelector("[data-empty]");
    if (empty && this._emptySince) empty.textContent = t(this._roomEco ? "Raum leer seit {d} – abgesenkt" : "Raum leer seit {d}", { d: rkDuration(Date.now() - this._emptySince) });
    const el = this.shadowRoot && this.shadowRoot.querySelector("[data-count]");
    if (!el || !this._openSince) return;
    const total = this._recMin * 60;
    const passed = (Date.now() - this._openSince) / 1000;
    const left = Math.max(0, total - passed);
    el.textContent = `${Math.floor(left / 60)}:${String(Math.floor(left % 60)).padStart(2, "0")}`;
    const bar = this.shadowRoot.querySelector("[data-bar]");
    if (bar) bar.style.width = `${Math.min(100, (passed / total) * 100)}%`;
  }

  _arc(cur, target, off) {
    // Skala 14–26 °C, bei Bedarf erweitert, damit Ist und Ziel sichtbar sind
    const vals = [cur, target].filter((v) => v !== null && v !== undefined);
    const min = Math.min(14, ...vals.map((v) => Math.floor(v - 1)));
    const max = Math.max(26, ...vals.map((v) => Math.ceil(v + 1)));
    const R = 100, cx = 120, cy = 112, start = 135, sweep = 270;
    const pos = (v) => start + (Math.min(max, Math.max(min, v)) - min) / (max - min) * sweep;
    const pt = (deg, r = R) => { const a = (deg * Math.PI) / 180; return [cx + r * Math.cos(a), cy + r * Math.sin(a)]; };
    const path = (a, b) => { const [x1, y1] = pt(a), [x2, y2] = pt(b); return `M ${x1} ${y1} A ${R} ${R} 0 ${b - a > 180 ? 1 : 0} 1 ${x2} ${y2}`; };
    const c = cur === null || cur === undefined ? start : pos(cur);
    let knob = "";
    if (!off && target !== null && target !== undefined) {
      const tp = pos(target);
      const [kx, ky] = pt(tp);
      knob = `<circle class="knob" cx="${kx}" cy="${ky}" r="11"/><circle cx="${kx}" cy="${ky}" r="4.5" fill="var(--tone)"/>`;
    }
    const [ax, ay] = pt(start, R + 18), [bx, by] = pt(start + sweep, R + 18);
    return `<svg viewBox="0 0 240 200" aria-hidden="true">
      <path class="track" d="${path(start, start + sweep)}" stroke-width="14" fill="none" stroke-linecap="round"/>
      ${cur === null || cur === undefined ? "" : `<path class="fill ${off ? "muted" : ""}" d="${path(start, Math.max(start + 0.5, c))}" stroke-width="14" fill="none" stroke-linecap="round"/>`}
      ${knob}
      <text x="${ax}" y="${ay}" text-anchor="middle" class="scale">${min}°</text>
      <text x="${bx}" y="${by}" text-anchor="middle" class="scale">${max}°</text>
    </svg>`;
  }

  _render() {
    try {
      this._renderInner();
    } catch (e) {
      // Lieber eine sichtbare Fehlerkarte als eine Karte, die einfach verschwindet.
      console.error("raumklima-card:", e);
      this._html = `<style>${STYLES}</style><ha-card class="rcard"><div class="err">${esc(t("Karte konnte nicht gezeichnet werden"))}: ${esc(String(e && e.message || e))}</div></ha-card>`;
    }
  }

  /** „Handverstellt“ bzw. laufende Handverstellung zurücknehmen – große und mittlere Karte. */
  _resumePill(a, mon, isOff) {
    if (mon || isOff || !a) return "";
    if (a.override_until && Date.parse(a.override_until) > Date.now()) {
      return `<button class="pill" data-resume style="--c:var(--rk-eco)"><ha-icon icon="mdi:calendar-check-outline"></ha-icon>${((a.settings && a.settings.schedules) || []).length ? t("Zeitplan fortsetzen") : t("Wunschtemperatur fortsetzen")}</button>`;
    }
    if (!rkHandAdjusted(a, mon, isOff)) return "";
    return `<button class="pill" data-resume style="--c:var(--rk-eco)" title="${t("Der Wunsch weicht vom Grundwert aus den Einstellungen ab (z. B. am Thermostat gedreht).")}"><ha-icon icon="mdi:hand-back-left-outline"></ha-icon>${t("Handverstellt · zurück auf {t} °C", { t: fmt(Number(a.comfort_temperature), 1) })}</button>`;
  }

  /** #118: Party-Knopf – zeigen, wenn der Raum mitmacht oder die Karte `show: [party]` hat. */
  _partyWanted(a, mon) {
    if (mon || !a) return false;
    const show = this._config.show;
    return !!(a.party_until || a.party_member || (Array.isArray(show) && show.includes("party")));
  }

  /** #138: Uhr-Symbol – je Raum in den Einstellungen (Zeitplan) oder je Karte über `show: [schedule]`. */
  _schedWanted(a, mon) {
    if (mon || !a) return false;
    const show = this._config.show;
    return !!((a.settings && a.settings.schedule_button) || (Array.isArray(show) && show.includes("schedule")));
  }

  _schedBtn(cls) {
    const tip = t("Zeitplan ansehen und ändern");
    return `<button class="${cls}" data-schedopen title="${esc(tip)}" aria-label="${esc(tip)}"><ha-icon icon="mdi:clock-outline"></ha-icon></button>`;
  }

  _partyBtn(a, cls) {
    const on = !!a.party_until;
    const until = on ? rkClock(Date.parse(a.party_until)) : "";
    const tip = on
      ? (a.party_room ? t("Party-Modus beenden") : t("Party der Wohnung beenden"))
      : t("Party-Modus starten ({t} °C)", { t: fmt(Number(a.party_temperature ?? 19), 1) });
    return `<button class="${cls} party ${on ? "on" : ""}" data-party title="${esc(tip)}" aria-label="${esc(tip)}"><ha-icon icon="mdi:party-popper"></ha-icon>${on ? `<span>${t("bis {t}", { t: until })}</span>` : ""}</button>`;
  }

  _renderMedium({ a, sib, mon, status, target, isOff, name, accent, winOpen }) {
    const cfgS = a.settings || {};
    const resume = this._resumePill(a, mon, isOff);
    const boostMin = boostMinutes(a);
    const boostOn = !!(a.boost_until || a.boost_open);
    const calOff = a.offset != null ? a.offset : a.offset_auto;
    const trvNote = !mon && !a.hide_trv_sensor && a.trv_target != null && a.temperature != null && Math.abs(a.trv_target - a.temperature) >= 0.3
      ? (calOff != null && Math.abs(calOff) >= 0.1
        ? t("Thermostat {v}° (Abgleich {o}°)", { v: fmt(a.trv_target), o: (calOff > 0 ? "+" : "") + fmt(calOff) })
        : t("Thermostat {v}°", { v: fmt(a.trv_target) }))
      : "";
    const targetText = mon
      ? (a.humidity_sensor ? `${fmt(a.current_humidity, 0)} %` : t("nur Messen"))
      : this._pending != null
        ? t("Ziel <b>{v} °C</b>", { v: fmt(target) })
        : planText(a, isOff, true);
    // #118: `show:` wählt die Zeilen; ohne Angabe wie bisher Feuchte, Ventil und außen.
    const show = Array.isArray(this._config.show) ? this._config.show : ["humidity", "valve", "outdoor"];
    const items = {
      humidity: a.humidity_sensor && !mon && a.current_humidity != null ? `<span><ha-icon icon="mdi:water-percent"></ha-icon>${fmt(a.current_humidity, 0)} %</span>` : "",
      dew_point: a.dew_point != null ? `<span title="${esc(t("Taupunkt"))}"><ha-icon icon="mdi:water-thermometer-outline"></ha-icon>${t("Taupunkt")} ${fmt(a.dew_point)}°</span>` : "",
      valve: a.valve_position != null ? `<span class="${a.hvac_action === "heating" ? "heat" : ""}"><ha-icon icon="mdi:valve"></ha-icon>${t("Ventil")} ${fmt(a.valve_position, 0)} %</span>` : "",
      outdoor: a.outdoor_temperature != null ? `<span><ha-icon icon="mdi:weather-partly-cloudy"></ha-icon>${t("außen")} ${fmt(a.outdoor_temperature)}°</span>` : "",
      outdoor_humidity: a.outdoor_humidity != null ? `<span><ha-icon icon="mdi:weather-rainy"></ha-icon>${t("außen")} ${fmt(a.outdoor_humidity, 0)} %</span>` : "",
    };
    const meta = show.map((k) => items[k] || "").join("");
    const party = this._partyWanted(a, mon);
    const batt = rkBattery(a, show.includes("battery"));
    const look = rkLook(this._config);
    const dark = look !== "classic" && rkDark(this._hass, this._config, cfgS);
    this._html = `<style>${STYLES}${rkLookStyles(look)}</style>
      <ha-card class="rcard medium ${look === "classic" ? "" : look}${dark ? " dark" : ""}" style="--tone:${toneVar(status.tone)}; --accent:${accent || "transparent"}">
        <div class="mtop">
          <div class="mname" data-more="${this._config.entity}" title="${esc(name)}">${name}</div>
          <div class="mflags">
            ${a.window_open !== undefined ? (a.window_button || a.window_virtual ? this._winBtn(a, winOpen, "micon") : `<span class="micon ${winOpen ? "open" : ""}" title="${winOpen ? t("Fenster offen") : t("Fenster geschlossen")}"><ha-icon icon="${winOpen ? "mdi:window-open-variant" : "mdi:window-closed-variant"}"></ha-icon></span>`) : ""}
            ${this._schedWanted(a, mon) ? this._schedBtn("mboost") : ""}
            ${party ? this._partyBtn(a, "mboost") : ""}
            ${!mon && sib.boost ? `<button class="mboost ${boostOn ? "on" : ""}" data-boostmain title="${boostOn ? t("Boost beenden") : `${t("Dauer des Boosts")}: ${t("{n} min", { n: boostMin })}`}" aria-label="${boostOn ? t("Boost beenden") : `${t("Dauer des Boosts")}: ${t("{n} min", { n: boostMin })}`}"><ha-icon icon="mdi:fire"></ha-icon></button>` : ""}
          </div>
        </div>
        <div class="mstatus">
          <span class="chip"><ha-icon icon="${status.icon}"></ha-icon>${status.label}${mon ? "" : moldBadge(a)}</span>
          ${this._dehumBtn(a, "micon")}
          ${batt ? `<span class="micon ${batt.low ? "warn" : ""}" title="${esc(batt.tip)}"><ha-icon icon="${batt.icon}"></ha-icon>${fmt(batt.level, 0)} %</span>` : ""}
          ${boostOn ? `<span class="chip" style="--tone:var(--rk-heat)"><ha-icon icon="mdi:fire"></ha-icon>${t("Boost")} ${a.boost_open ? "∞" : t("bis {t}", { t: rkClock(Date.parse(a.boost_until)) })}</span>` : ""}
        </div>
        ${trvNote ? `<div class="trvnote" title="${esc(trvNote)}"><ha-icon icon="mdi:thermometer-lines"></ha-icon><span>${trvNote}</span></div>` : ""}
        ${winOpen && this._winSince ? `<div class="since"><ha-icon icon="mdi:window-open-variant"></ha-icon><span data-since></span></div>` : ""}
        <div class="mmain">
          <div class="mnow">${fmt(a.current_temperature)}<small>°C</small></div>
          <div class="mtarget">${targetText}</div>
          ${mon ? "" : `<div class="mctrl">
            <button class="round" data-step="-0.5" ${isOff ? "disabled" : ""} aria-label="${t("kälter")}"><ha-icon icon="mdi:minus"></ha-icon></button>
            <button class="round" data-power aria-label="${t("an/aus")}" style="${isOff ? "" : "color:var(--tone)"}"><ha-icon icon="mdi:power"></ha-icon></button>
            <button class="round" data-step="0.5" ${isOff ? "disabled" : ""} aria-label="${t("wärmer")}"><ha-icon icon="mdi:plus"></ha-icon></button>
          </div>`}
        </div>
        ${resume ? `<div class="mactions">${resume}</div>` : ""}
        ${meta ? `<div class="mmeta">${meta}</div>` : ""}
      </ha-card>`;
    this._bind();
  }

  _renderInner() {
    if (!this._hass || !this._config) return;
    const st = this._hass.states[this._config.entity];
    if (!st) {
      this._html = `<style>${STYLES}</style><ha-card class="rcard"><div class="err">${t("Entität {e} nicht gefunden", { e: this._config.entity })}</div></ha-card>`;
      return;
    }
    const a = st.attributes;
    const sib = this._siblings();
    const mon = a.monitor === true;
    const status = mon ? { label: t("Überwachung"), icon: "mdi:eye-outline", tone: "eco" } : statusFor(a);
    let vent = VENT[a.ventilation] || null;
    // Bei Dauerlüftung / gewohntem Lüften nicht „bitte schließen" anzeigen – es wird nicht gemahnt.
    if (vent && a.ventilation === "please_close" && a.airing_phase) {
      const phases = {
        long: { label: t("Dauerlüftung – ich erinnere nicht"), icon: "mdi:weather-windy", tone: "air" },
        learned: { label: t("Gewohntes Lüften – keine Erinnerung"), icon: "mdi:history", tone: "air" },
        planned: { label: t("Geplantes Lüften – keine Erinnerung"), icon: "mdi:calendar-clock", tone: "air" },
        activity: { label: t("Lüften gewollt – Gerät läuft"), icon: "mdi:run", tone: "air" },
      };
      vent = phases[a.airing_phase] || vent;
    }
    const target = this._pending ?? a.temperature;
    const isOff = st.state === "off";
    const name = this._config.name || a.friendly_name || t("Raum");
    const accent = this._config.accent || null;
    const winOpen = a.window_open;
    this._openSince = a.window_open_since ? Date.parse(a.window_open_since) : null;
    this._boostUntil = a.boost_until ? Date.parse(a.boost_until) : null;
    this._winSince = rkOpenSince(this._hass, a);
    this._emptySince = a.occupied === false && a.empty_since ? Date.parse(a.empty_since) : null;
    this._roomEco = !!a.room_eco;
    this._recMin = a.recommended_minutes || 5;

    if (this._config.variant === "medium") {
      this._renderMedium({ a, sib, mon, status, target, isOff, name, accent, winOpen });
      return;
    }

    let banner = "";
    if (vent && a.ventilation !== "ok" && !a.night_airing) {
      const showBar = winOpen && this._openSince && ["airing", "please_close", "done"].includes(a.ventilation);
      const extra = a.ventilation === "please_open"
        ? `<span>${a.ventilation_reason === "co2" ? t("{c} ppm · ca. {m} min", { c: fmt(a.co2, 0), m: this._recMin }) : t("{h} % · ca. {m} min", { h: fmt(a.current_humidity, 0), m: this._recMin })}</span>`
        : showBar ? `<span class="count" data-count>–</span>` : "";
      banner = `<div class="banner" style="--vt:${toneVar(vent.tone)}">
          <ha-icon icon="${vent.icon}"></ha-icon><span class="grow">${vent.label}${showBar ? ` · ${this._recMin} min` : ""}</span>${extra}
        </div>${showBar ? `<div class="bar" style="--vt:${toneVar(vent.tone)}"><i data-bar style="width:0%"></i></div>` : ""}`;
    }

    // Lüft-Ergebnis (#131): 30 min nach dem Schließen, sichtbar bis 6 h danach
    if (!banner && !winOpen) banner = rkAiringEffect(a);

    const stat = (icon, label, value, tone, entity) =>
      `<div class="stat" ${entity ? `data-more="${entity}" style="cursor:pointer"` : ""}><div class="l"><ha-icon icon="${icon}"></ha-icon>${label}</div>
        <div class="v ${tone ? "tone" : ""}" style="${tone ? `--st:${toneVar(tone)}` : ""}">${value}</div></div>`;

    // Messwert-Kacheln öffnen den Verlauf der jeweiligen Sensor-Entität
    const cfgS = a.settings || {};
    // Ventilfarbe nach dem tatsächlichen Heizzustand, nicht nach dem Prozentwert: viele Geräte
    // (Bosch SHc, Livisi, Homematic) lassen das Ventil im Leerlauf 2–6 % offen – das ist
    // Ventilschutz und kein Heizen. Ohne hvac_action bleibt es beim alten Verhalten.
    const valveTone = a.hvac_action
      ? (a.hvac_action === "heating" ? "heat" : null)
      : (a.valve_position > 0 ? "heat" : null);
    // Thermostat-Ansicht: Kacheln für Heizkörper, Soll, Ventil und Offset zeigen das gewählte Gerät
    const _ex = (a.settings && a.settings.extra_trvs) || [];
    const selX = this._devSel ? _ex.find((e) => e.entity_id === this._devSel) || null : null;
    const stats = [
      a.humidity_sensor ? stat("mdi:water-percent", t("Feuchte"), `${fmt(a.current_humidity, 0)} %`, humTone(a.current_humidity), cfgS.humidity_sensor || a.humidity_entity) : "",
      a.co2 != null ? stat("mdi:molecule-co2", "CO₂", `${fmt(a.co2, 0)}<small>ppm</small>`, a.co2 >= 1400 ? "cold" : a.co2 >= 1000 ? "warn" : "ok", cfgS.co2_sensor) : "",
      a.pm25 != null ? stat("mdi:molecule", t("Feinstaub"), `${fmt(a.pm25, 0)}<small>µg/m³</small>`, a.pm25 >= 50 ? "cold" : a.pm25 >= 35 ? "warn" : "ok", cfgS.pm25_sensor) : "",
      a.dew_point !== undefined && a.dew_point !== null ? stat("mdi:water-thermometer", t("Taupunkt"), `${fmt(a.dew_point)}°`, null, sib.dew_point) : "",
      // Keine gemeldete Öffnung (Livisi, RWE VRCC) → Kachel weglassen statt „–" anzeigen.
      selX ? (selX.valve != null ? stat("mdi:valve", t("Ventil"), `${fmt(selX.valve, 0)} %`, selX.valve > 0 ? "heat" : null, null) : "")
      : a.valve_position === null || a.valve_position === undefined
        ? (a.valve_estimate != null && !mon
          // Gerät meldet keine Stellung (z. B. Sonoff TRVZB): Schätzung zeigen, klar als solche (#83)
          ? stat("mdi:valve", t("Ventil ≈"), `${fmt(a.valve_estimate, 0)} %<small>${t("geschätzt")}</small>`, a.valve_estimate > 0 ? "heat" : null, null)
          : "")
        : stat("mdi:valve", (a.valve_sources || 0) > 1 ? t("Ventil Ø") : t("Ventil"), `${fmt(a.valve_position, 0)} %`, valveTone, a.valve_sensor),
      a.outdoor_temperature !== undefined && a.outdoor_temperature !== null
        ? stat("mdi:weather-partly-cloudy", t("Außen"), `${fmt(a.outdoor_temperature)}°<small>${fmt(a.outdoor_humidity, 0)} %</small>`, null, cfgS.weather_entity) : "",
      mon || (a.hide_trv_sensor && !selX) ? "" : selX
        ? stat("mdi:radiator", t("Heizkörper"), `${fmt(selX.temperature)}°`, null, selX.entity_id)
          + (selX.setpoint != null ? stat("mdi:target", t("Soll"), `${fmt(selX.setpoint)}°`, null, null) : "")
        : stat("mdi:radiator", t("Heizkörper"), `${fmt(a.trv_temperature)}°`, null, cfgS.trv),
      // „Offset" gibt es nur, wenn das Gerät eine Offset-Entität hat. Sonst regelt
      // Raumklima über den Sollwert – dann zeigen wir die Abweichung Fühler↔Thermostat.
      (() => {
        if (selX) return selX.offset != null && selX.offset !== 0 ? stat("mdi:tune-variant", t("Offset"), `${selX.offset > 0 ? "+" : ""}${fmt(selX.offset)}°`, null, null) : "";
        if (a.offset !== undefined && a.offset !== null) {
          return stat("mdi:tune-variant", t("Offset"), `${a.offset > 0 ? "+" : ""}${fmt(a.offset)}°`, null, sib.offset);
        }
        // Gelernte Abweichung (wird dauerhaft auf den Sollwert gerechnet) hat Vorrang.
        if (a.hide_trv_sensor) return "";
        if (a.calibration_mode === "target" && a.offset_auto != null && Math.abs(a.offset_auto) >= 0.1) {
          return stat("mdi:tune-variant", t("Abgleich"), `${a.offset_auto > 0 ? "+" : ""}${fmt(a.offset_auto)}°`, Math.abs(a.offset_auto) >= 1 ? "warn" : null, null);
        }
        if (a.calibration_mode === "target" && a.current_temperature != null && a.trv_temperature != null) {
          const d = a.current_temperature - a.trv_temperature;
          return stat("mdi:tune-variant", t("Abgleich"), `${d > 0 ? "+" : ""}${fmt(d)}°`, Math.abs(d) >= 1 ? "warn" : null, null);
        }
        return "";
      })(),
    ].join("");

    // Mehrere Thermostate im Raum: jedes mit eigenem Sollwert und eigener Öffnung.
    // Geräte ohne Positionsmeldung erscheinen ohne Prozentwert – keine erfundene Zahl.
    const extras = (a.settings && a.settings.extra_trvs) || [];
    const shortName = (n) => String(n || "").split(" - ").pop();
    const mainValve = a.valve_own;
    // Namen erst nach Antippen – die langen Gerätenamen liefen sonst ineinander.
    const mainId = a.settings && a.settings.trv;
    const mainSt = mainId ? this._hass.states[mainId] : null;
    const devRows = () => [
      { name: (mainSt && mainSt.attributes.friendly_name) || mainId || t("Haupt"), main: true,
        setpoint: a.trv_target, valve: mainValve, available: true, sync: a.sync, entity_id: "main" },
      ...extras,
    ].map((x) => {
      const cls = !x.available ? "off" : x.sync === "ok" || x.sync == null ? "" : "warn";
      const bits = [
        x.main ? t("Haupt") : "",
        x.available && x.setpoint != null ? t("Soll {v}°", { v: fmt(x.setpoint) }) : "",
        x.available && x.valve != null ? t("Ventil {v} %", { v: fmt(x.valve, 0) }) : "",
        !x.available ? t("nicht erreichbar") : "",
      ].filter(Boolean).join(" · ");
      const sel = x.main ? !selX : !!selX && selX.entity_id === x.entity_id;
      return `<div class="devrow ${cls}${sel ? " sel" : ""}" data-devsel="${esc(x.entity_id)}" role="button" tabindex="0" aria-pressed="${sel}" title="${esc(t("Karte auf dieses Thermostat umstellen"))}"><span>${esc(shortName(x.name))}</span><small>${bits}</small></div>`;
    }).join("");
    const devLine = extras.length
      ? `<div class="devs">
          <button class="devtoggle" data-devs aria-expanded="${this._devsOpen ? "true" : "false"}" title="${esc(t("Jedes Thermostat mit eigenem Sollwert und eigener Öffnung"))}">
            <ha-icon icon="mdi:radiator"></ha-icon>
            <span>${t("{n} Thermostate", { n: extras.length + 1 })}</span>
            ${mainValve != null ? `<small>${t("Haupt")} ${fmt(mainValve, 0)} %</small>` : ""}
            <ha-icon class="chev" icon="${this._devsOpen ? "mdi:chevron-up" : "mdi:chevron-down"}"></ha-icon>
          </button>
          ${this._devsOpen ? `<div class="devlist">${devRows()}</div>` : ""}
        </div>`
      : "";
    // #137: mehrere Raumfühler – oben steht der Mittelwert, hier jeder einzelne
    const zones = (a.settings && a.settings.room_sensors) || [];
    const sensorName = (id) => { const st = this._hass.states[id]; return (st && st.attributes.friendly_name) || id; };
    const zoneLine = zones.length
      ? `<div class="zones" title="${esc(t("Oben steht der Mittelwert aller Raumfühler"))}">${[{ entity: a.temperature_sensor, value: (rkSensorReading((this._hass.states[a.temperature_sensor] || {}).state, a.settings.sensor_offset) || {}).corrected }, ...zones]
        .map((z) => `<span data-more="${esc(z.entity)}">${esc(shortName(sensorName(z.entity)))} <b>${z.value == null ? "–" : `${fmt(z.value)}°`}</b></span>`).join("")}</div>`
      : "";
    const syncCls = a.sync === "ok" ? "" : a.sync;
    const syncLabel = { ok: t("synchron"), pending: t("sendet …"), failed: t("keine Antwort") }[a.sync] || a.sync;
    const notif = sib.notifications ? this._hass.states[sib.notifications] : null;
    const wlogic = sib.window_logic ? this._hass.states[sib.window_logic] : null;

    // Status-Hinweis: Gerätesollwert weicht ab – mit dem angewendeten Abgleich.
    const calOff = a.offset != null ? a.offset : a.offset_auto;
    const trvNote = !mon && !a.hide_trv_sensor && a.trv_target != null && a.temperature != null && Math.abs(a.trv_target - a.temperature) >= 0.3
      ? (calOff != null && Math.abs(calOff) >= 0.1
        ? t("Thermostat {v}° (Abgleich {o}°)", { v: fmt(a.trv_target), o: (calOff > 0 ? "+" : "") + fmt(calOff) })
        : t("Thermostat {v}°", { v: fmt(a.trv_target) }))
      : "";
    const look = rkLook(this._config);
    const dark = look !== "classic" && rkDark(this._hass, this._config, a.settings || {});
    const batt = rkBattery(a);
    const boostMin = boostMinutes(a);
    const boostLabel = t("{n} min", { n: boostMin });
    const boostOn = !!(a.boost_until || a.boost_open);
    this._html = `<style>${STYLES}${rkLookStyles(look)}</style>
      <ha-card class="rcard ${look === "classic" ? "" : look}${dark ? " dark" : ""}" style="--tone:${toneVar(status.tone)}; --accent:${accent || "transparent"}">
        <div class="top">
          <div class="name" data-more="${this._config.entity}" title="${esc(name)}">${name}</div>
          ${a.window_open !== undefined ? (a.window_button || a.window_virtual ? this._winBtn(a, winOpen, "wins") : `<div class="wins"><ha-icon class="${winOpen ? "open" : ""}" icon="${winOpen ? "mdi:window-open-variant" : "mdi:window-closed-variant"}"></ha-icon></div>`) : ""}
          ${this._schedWanted(a, mon) ? this._schedBtn("boostbtn") : ""}
          ${this._partyWanted(a, mon) ? this._partyBtn(a, "boostbtn") : ""}
          ${!mon && sib.boost ? `<span class="boostwrap ${boostOn ? "on" : ""}">
            <button class="boostbtn ${boostOn ? "on" : ""}" data-boostmain title="${boostOn ? t("Boost beenden") : `${t("Dauer des Boosts")}: ${boostLabel}`}" aria-label="${boostOn ? t("Boost beenden") : `${t("Dauer des Boosts")}: ${boostLabel}`}"><ha-icon icon="mdi:fire"></ha-icon>${a.boost_open ? `<span>∞</span>` : a.boost_until ? `<span>${t("bis {t}", { t: rkClock(Date.parse(a.boost_until)) })}</span>` : `<span>${t("Boost")} ${boostLabel}</span>`}</button>
            <button class="boostmore" data-boostopen title="${t("Dauer des Boosts")}" aria-label="${t("Dauer des Boosts")}"><ha-icon icon="mdi:chevron-down"></ha-icon></button>
          </span>` : ""}
        </div>
        ${this._boostOpen ? this._boostSheet(a) : ""}
        <div class="chips">
          <span class="chip"><ha-icon icon="${status.icon}"></ha-icon>${status.label}${mon ? "" : moldBadge(a)}</span>
          ${this._dehumBtn(a, "chip")}
          ${batt ? `<span class="chip" style="--tone:var(--rk-${batt.low ? "warn" : "ok"})" title="${esc(batt.tip)}"><ha-icon icon="${batt.icon}"></ha-icon>${t("Batterie {p} %", { p: batt.level })}</span>` : ""}
          ${a.notify_paused_until ? `<span class="chip" style="--tone:var(--rk-warn)" title="${t("Hinweise für diesen Raum pausiert")}"><ha-icon icon="mdi:bell-off-outline"></ha-icon>${t("Pause bis {time}", { time: new Date(a.notify_paused_until).toLocaleTimeString(loc(), { hour: "2-digit", minute: "2-digit" }) })}</span>` : ""}
        </div>
        ${selX ? `<div class="trvnote sel"><ha-icon icon="mdi:radiator"></ha-icon><span>${t("Zeigt Thermostat {n}", { n: esc(shortName(selX.name)) })}</span><button data-devsel="main">${t("zurück zum Raum")}</button></div>` : ""}
        ${trvNote ? `<div class="trvnote" title="${esc(trvNote)}"><ha-icon icon="mdi:thermometer-lines"></ha-icon><span>${trvNote}</span></div>` : ""}
        ${(() => {
          const o = rkOccupancy(a);
          if (!o) return "";
          // Melder „leer“: Zähler „leer seit …“ wie bisher; Schalter: Grund als Text (#85)
          const text = o.in ? o.why : o.switch ? o.why : "";
          return `<div class="since occ ${o.in ? "in" : ""}" title="${esc(o.why)}"><ha-icon icon="${o.in ? "mdi:account" : "mdi:account-off-outline"}"></ha-icon><span ${!o.in && !o.switch ? "data-empty" : ""}>${esc(text)}</span></div>`;
        })()}
        ${winOpen && this._winSince ? `<div class="since"><ha-icon icon="mdi:window-open-variant"></ha-icon><span data-since></span></div>` : ""}
        <div class="dial">
          ${mon ? "" : this._arc(a.current_temperature, target, isOff)}
          <div class="center">
            <div class="now">${fmt(a.current_temperature)}<small>°C</small></div>
            <div class="target">${mon
              ? [a.humidity_sensor ? `${fmt(a.current_humidity, 0)} %` : "", a.co2_sensor ? `${fmt(a.current_co2, 0)} ppm` : ""]
                  .filter(Boolean).join(" · ") || t("nur Messen")
              : this._pending != null ? t("Ziel <b>{v} °C</b>", { v: fmt(target) }) : planText(a, isOff, true)}</div>
          </div>
        </div>
        ${mon ? "" : `<div class="ctrl">
          <button class="round" data-step="-0.5" ${isOff ? "disabled" : ""} aria-label="${t("kälter")}"><ha-icon icon="mdi:minus"></ha-icon></button>
          <button class="round" data-power aria-label="${t("an/aus")}" style="${isOff ? "" : "color:var(--tone)"}"><ha-icon icon="mdi:power"></ha-icon></button>
          <button class="round" data-step="0.5" ${isOff ? "disabled" : ""} aria-label="${t("wärmer")}"><ha-icon icon="mdi:plus"></ha-icon></button>
        </div>`}
        ${banner}
        ${mon || isOff ? "" : this._schedLine(a)}
        <div class="stats">${stats}</div>
        ${zoneLine}${devLine}
        <div class="actions">
          ${this._resumePill(a, mon, isOff)}
          ${wlogic ? `<button class="pill ${wlogic.state === "on" ? "on" : ""}" data-toggle="${sib.window_logic}"><ha-icon icon="mdi:window-shutter-auto"></ha-icon>${t("Fensterlogik")}</button>` : ""}
          ${notif ? `<button class="pill ${notif.state === "on" ? "on" : ""}" data-toggle="${sib.notifications}"><ha-icon icon="${notif.state === "on" ? "mdi:bell-ring-outline" : "mdi:bell-off-outline"}"></ha-icon>${t("Hinweise")}</button>` : ""}
          ${mon ? "" : `<span class="sync ${syncCls}"><ha-icon icon="${a.sync === "ok" ? "mdi:check-circle-outline" : "mdi:sync"}"></ha-icon>${syncLabel}</span>`}
        </div>
      </ha-card>`;

    this._bind();
  }

  _bind() {
    this.shadowRoot.querySelectorAll("[data-step]").forEach((b) => rkBind(this, b, "click", () => this._step(parseFloat(b.dataset.step))));
    const p = this.shadowRoot.querySelector("[data-power]");
    if (p) rkBind(this, p, "click", () => {
      const st = this._hass.states[this._config.entity];
      this._call("climate", st && st.state === "off" ? "turn_on" : "turn_off", { entity_id: this._config.entity });
    });
    this.shadowRoot.querySelectorAll("[data-toggle]").forEach((b) => rkBind(this, b, "click", () => this._call("switch", "toggle", { entity_id: b.dataset.toggle })));
    this.shadowRoot.querySelectorAll("[data-dehum]").forEach((b) => rkBind(this, b, "click", (ev) => { ev.stopPropagation(); this._call("homeassistant", "toggle", { entity_id: b.dataset.dehum }); }));
    const resume = this.shadowRoot.querySelector("[data-resume]");
    if (resume) rkBind(this, resume, "click", (ev) => { ev.stopPropagation(); this._resume(); });
    this.shadowRoot.querySelectorAll("[data-boostmain]").forEach((b) => rkBind(this, b, "click", (ev) => {
      ev.stopPropagation();
      const st = this._hass.states[this._config.entity];
      const attrs = st && st.attributes;
      if (attrs && (attrs.boost_until || attrs.boost_open)) {
        this._boost("off");
      } else {
        this._boost("minutes");
      }
    }));
    this.shadowRoot.querySelectorAll("[data-boostopen]").forEach((b) => rkBind(this, b, "click", (ev) => {
      ev.stopPropagation();
      this._boostOpen = !this._boostOpen;
      this._render();
      // direkt unter dem Knopf geöffnet; ragt es trotzdem aus dem Bild, sanft hineinscrollen (#88)
      const sheet = this._boostOpen && this.shadowRoot.querySelector(".bsheet");
      if (sheet && sheet.scrollIntoView) sheet.scrollIntoView({ block: "nearest", behavior: "smooth" });
    }));
    this.shadowRoot.querySelectorAll("[data-bs]").forEach((b) => rkBind(this, b, "click", (ev) => { ev.stopPropagation(); this._boost(b.dataset.bs, b.dataset.min); }));
    this.shadowRoot.querySelectorAll("[data-bsclose]").forEach((b) => rkBind(this, b, "click", (ev) => { ev.stopPropagation(); this._boostOpen = false; this._render(); }));
    this.shadowRoot.querySelectorAll("[data-devs]").forEach((b) => rkBind(this, b, "click", (ev) => {
      ev.stopPropagation();
      this._devsOpen = !this._devsOpen;
      this._render();
    }));
    this.shadowRoot.querySelectorAll("[data-devsel]").forEach((b) => {
      const pick = (ev) => {
        ev.stopPropagation();
        const id = b.dataset.devsel;
        this._devSel = id === "main" || this._devSel === id ? null : id;
        this._render();
      };
      rkBind(this, b, "click", pick);
      rkBind(this, b, "keydown", (ev) => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); pick(ev); } });
    });
    this.shadowRoot.querySelectorAll("[data-winset]").forEach((b) => rkBind(this, b, "click", (ev) => { ev.stopPropagation(); this._winSet(); }));
    this.shadowRoot.querySelectorAll("[data-schedopen]").forEach((b) => rkBind(this, b, "click", (ev) => {
      ev.stopPropagation();
      const st = this._hass.states[this._config.entity];
      openSchedule(() => this._hass, this._config.entity, this._config.name || (st && st.attributes.friendly_name) || t("Raum"));
    }));
    this.shadowRoot.querySelectorAll("[data-party]").forEach((b) => rkBind(this, b, "click", (ev) => {
      ev.stopPropagation();
      this._party();
    }));
    this.shadowRoot.querySelectorAll("[data-more]").forEach((b) => rkBind(this, b, "click", () => this._moreInfo(b.dataset.more)));
    this._tick();
  }
}

export class RaumklimaMediumCard extends RaumklimaCard {
  // #118: zusätzliche Zeilen wählbar – angezeigt wird nur, was der Raum liefert
  static getConfigForm() {
    const base = RaumklimaCard.getConfigForm();
    const opts = [
      ["humidity", "Luftfeuchte"], ["dew_point", "Taupunkt"], ["valve", "Ventil"],
      ["outdoor", "Außentemperatur"], ["outdoor_humidity", "Außenfeuchte"], ["party", "Party-Knopf"], ["schedule", "Zeitplan (Uhr-Symbol)"],
    ];
    return {
      schema: [...base.schema, { name: "show", selector: { select: { multiple: true, mode: "list", options: opts.map(([value, label]) => ({ value, label: t(label) })) } } }],
      computeLabel: (s) => (s.name === "show" ? t("Zusätzlich anzeigen") : base.computeLabel(s)),
    };
  }

  setConfig(config) {
    super.setConfig({ ...config, variant: "medium" });
  }
}
