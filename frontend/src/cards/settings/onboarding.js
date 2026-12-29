// Einrichtungsassistent: führt Schritt für Schritt durch die wichtigsten Facetten.
import { ROOM_APPLY_KEYS } from "./const.js";
import { RK_ROOM_TYPES, esc, fmt, t } from "../../shared.js";

const STEPS = [
  {
    id: "start", title: "Willkommen", fields: [],
    intro: "Der Assistent fragt die wichtigsten Punkte ab. Du kannst jederzeit abbrechen und später in den Einstellungen weitermachen.",
  },
  {
    id: "home", title: "Wohnung", fields: [
      { key: "home_name", label: "Name der Wohnung", type: "text", placeholder: "z. B. Zuhause", required: true },
      { key: "zone", label: "Zone", type: "select", choices: "zones", allowEmpty: true },
      { key: "weather_entity", label: "Wetterquelle", type: "select", choices: "weather", allowEmpty: true },
    ],
  },
  {
    id: "heat", title: "Heizung", fields: [
      { key: "room_name", label: "Name des Raums", type: "text", placeholder: "z. B. Bad", required: true },
      { key: "heat_type", label: "Art der Heizung", type: "select", options: [["trv","Thermostat"],["floor","Fußbodenheizung"],["monitor","Nur messen"]], required: true },
      { key: "room_type", label: "Raumtyp", type: "select", options: Object.entries(RK_ROOM_TYPES), required: true },
    ],
  },
  {
    id: "trv", title: "Thermostat & Fühler", fields: [
      { key: "trv", label: "Thermostat", type: "select", choices: "climate", required: true, show: (d) => d.heat_type !== "monitor" },
      { key: "extra_trvs", label: "Weitere Thermostate", type: "multi", choices: "climate", show: (d) => d.heat_type !== "monitor" },
      { key: "temperature_sensor", label: "Temperaturfühler", type: "select", choices: "outdoor", required: true },
      { key: "humidity_sensor", label: "Feuchtefühler (optional)", type: "select", choices: "humidity", allowEmpty: true },
      { key: "window_sensors", label: "Fensterkontakte (optional)", type: "multi", choices: "windows" },
    ],
  },
  {
    id: "pv", title: "Photovoltaik", fields: [
      { key: "pv_yes", label: "PV-Anlage vorhanden?", type: "toggle" },
      { key: "pv_entity", label: "PV-Ertrag", type: "select", choices: "pv", show: (d) => d.pv_yes, allowEmpty: true },
      { key: "pv_self_use", label: "Eigenverbrauch", type: "number", unit: " %", show: (d) => d.pv_yes, min: 0, max: 100, step: 5 },
    ],
  },
  {
    id: "energy", title: "Energie & Tarif", fields: [
      { key: "energy_source", label: "Quelle", type: "select", options: [["auto","Automatisch"],["electric","Strom"],["gas","Gas"],["oil","Heizöl"],["heatpump","Wärmepumpe"],["district","Fernwärme"]] },
      { key: "energy_meter", label: "Zähler", type: "select", choices: "energy", allowEmpty: true },
      { key: "energy_tariff", label: "Tarif", type: "select", choices: "tariff", allowEmpty: true },
      { key: "energy_price", label: "Arbeitspreis", type: "number", unit: " €/kWh", min: 0, max: 2, step: 0.01 },
      { key: "energy_base", label: "Grundpreis", type: "number", unit: " €", min: 0, max: 1000, step: 1 },
    ],
  },
  {
    id: "presence", title: "Anwesenheit", fields: [
      { key: "presence_sensors", label: "Präsenzmelder", type: "multi", choices: "presence" },
      { key: "presence_kind", label: "Auswertung", type: "select", options: [["auto","Automatisch"],["mmwave","mmWave"],["pir","PIR"]] },
    ],
  },
  {
    id: "comfort", title: "Komfort & Absenkung", fields: [
      { key: "comfort_temperature", label: "Wunschtemperatur", type: "number", unit: " °C", min: 12, max: 26, step: 0.5 },
      { key: "setback_short", label: "Absenkung kurz weg", type: "number", unit: " °C", min: 10, max: 24, step: 0.5 },
      { key: "setback_long", label: "Absenkung länger weg", type: "number", unit: " °C", min: 8, max: 22, step: 0.5 },
      { key: "frost_temperature", label: "Frostschutz", type: "number", unit: " °C", min: 5, max: 15, step: 0.5 },
    ],
  },
  {
    id: "air", title: "Lüften", fields: [
      { key: "co2_limit", label: "CO₂-Grenze", type: "select", options: [["800","800 ppm"],["1000","1000 ppm"],["1200","1200 ppm"],["1500","1500 ppm"]] },
    ],
  },
  {
    id: "shade", title: "Verschattung", fields: [
      { key: "shading_covers", label: "Rollläden/Jalousien", type: "multi", choices: "covers" },
      { key: "shading_mode", label: "Modus", type: "select", options: [["off","Aus"],["advise","Nur empfehlen"],["auto","Automatisch"]] },
    ],
  },
  {
    id: "floor", title: "Fußbodenheizung", show: (d) => d.heat_type === "floor", fields: [
      { key: "floor_supply", label: "Vorlauffühler", type: "select", choices: "outdoor", allowEmpty: true },
      { key: "floor_return", label: "Rücklauffühler", type: "select", choices: "outdoor", allowEmpty: true },
    ],
  },
  {
    id: "summary", title: "Fertig", fields: [],
    intro: "Der Assistent legt die Wohnung an, übernimmt die Energie-/Tarifdaten und erstellt den Raum. Du kannst danach alles in den Einstellungen feinjustieren.",
  },
];

const EMPTY = {
  home_name: "", room_name: "", heat_type: "trv", room_type: "living", energy_source: "auto",
  extra_trvs: [],
  presence_kind: "auto", co2_limit: 1000,
  shading_mode: "off", pv_yes: false, pv_self_use: 0,
  energy_price: 0.3, energy_base: 0, floor_supply: "", floor_return: "",
};

export const OnboardingMethods = {
  _onboardFreeClimates() {
    const used = new Set();
    for (const r of this._rooms || []) {
      const trv = (((r.attrs || {}).settings || {}).trv) || "";
      if (trv) used.add(trv);
    }
    return ((this._cfg && this._cfg.choices && this._cfg.choices.climate) || []).filter((x) => !used.has(x.id));
  },

  _onboardMonitorSensors() {
    const used = new Set();
    for (const r of this._rooms || []) {
      const settings = (r.attrs || {}).settings || {};
      if (!settings.trv && settings.temperature_sensor) used.add(settings.temperature_sensor);
    }
    return used;
  },

  /** Einstellungen eines Raums für einen neuen Raum: alles außer Geräten, Namen und Zuordnungen. */
  _onboardCopy(from) {
    const s = from.attrs.settings || {};
    const own = (key) => (s.sources || {})[key] === "room";
    const values = {};
    for (const key of ROOM_APPLY_KEYS) {
      if (!own(key) || /_(power|energy)$/.test(key)) continue; // Messsteckdosen gehören zum alten Raum
      const value = this._roomOpt(from, key);
      if (value !== undefined && value !== null) values[key] = value;
    }
    const windows = this._roomOpt(from, "schedules") ?? s.schedules ?? [];
    if (windows.length) values.schedules = windows.map((w) => ({ days: [...(w.days || [])], start: w.start, end: w.end, temperature: Number(w.temperature), sources: [], always: !!w.always }));
    const type = this._roomOpt(from, "room_type") ?? s.room_type;
    return { name: from.name, type: type || "living", heat: from.attrs.monitor ? "monitor" : values.floor_heating ? "floor" : "trv", values };
  },

  _onboardStart(from = null) {
    const roomOnly = (this._rooms || []).length > 0;
    const free = this._onboardFreeClimates();
    const data = { ...EMPTY, trv: free.length ? free[0].id : "" };
    const copy = from ? this._onboardCopy(from) : null;
    if (copy) { data.heat_type = copy.heat; data.room_type = copy.type; }
    if (!free.length) data.heat_type = "monitor";
    this._onboard = { step: 0, roomOnly, data, copy };
    this._onboardOpen = true;
    this._render();
  },

  _onboardClose() {
    this._onboardOpen = false;
    this._onboard = null;
    this._render();
  },

  /** Wer im offenen Assistenten einen Reiter antippt, will dorthin – Assistent schließen (#90). */
  _onboardLeave() {
    if (!this._onboardOpen) return;
    this._onboardOpen = false;
    this._onboard = null;
  },

  _onboardVisible() {
    const d = (this._onboard && this._onboard.data) || {};
    return STEPS.filter((s) => {
      // Kopie: nur fragen, was am neuen Raum wirklich anders ist
      if (this._onboard && this._onboard.copy && !["heat", "trv", "floor", "summary"].includes(s.id)) return false;
      if (this._onboard && this._onboard.roomOnly && (s.id === "start" || s.id === "home" || s.id === "pv" || s.id === "energy")) return false;
      return !s.show || s.show(d);
    });
  },

  _onboardCollect() {
    const root = this.shadowRoot;
    if (!root || !this._onboard) return;
    root.querySelectorAll("[data-onb]").forEach((el) => {
      const key = el.dataset.onb;
      if (el._rkOptions && !el.value) return; // Suchfeld ohne Treffer: bisherige Auswahl behalten
      if (el.type === "checkbox") this._onboard.data[key] = !!el.checked;
      else if (el.dataset.onbtype === "toggle") this._onboard.data[key] = el.classList.contains("on");
      else if (el.multiple) this._onboard.data[key] = Array.from(el.selectedOptions || []).map((o) => o.value).filter(Boolean);
      else if (el.dataset.onbtype === "number") this._onboard.data[key] = el.value === "" ? null : Number(el.value);
      else this._onboard.data[key] = el.value;
    });
  },

  _onboardNext(delta) {
    this._onboardCollect();
    const steps = this._onboardVisible();
    const step = steps[this._onboard.step];
    if (step && step.fields) {
      for (const f of step.fields) {
        if (!f.required) continue;
        const v = this._onboard.data[f.key];
        if (v === undefined || v === null || v === "" || (Array.isArray(v) && !v.length)) {
          this._flash(t("Bitte {f} ausfüllen", { f: t(f.label) }));
          return;
        }
      }
    }
    const next = Math.max(0, Math.min(steps.length - 1, this._onboard.step + delta));
    this._onboard.step = next;
    this._render();
  },

  _onboardField(f, value) {
    const v = value ?? this._onboard.data[f.key];
    const id = `onb-${f.key}`;
    if (f.type === "select") {
      let choices = f.choices ? ((this._cfg && this._cfg.choices && this._cfg.choices[f.choices]) || []) : (f.options || []).map(([id, name]) => ({ id, name }));
      if (f.choices === "climate" && f.key === "trv") {
        const used = new Set((this._rooms || []).map((r) => (((r.attrs || {}).settings || {}).trv) || "").filter(Boolean));
        choices = choices.filter((x) => !used.has(x.id));
      }
      if (f.key === "trv" && !choices.length) return `<div class="hint">${t("Keine freien Thermostate – bitte „Nur messen“ wählen.")}</div>`;
      if (f.key === "temperature_sensor" && this._onboard.data.heat_type === "monitor") {
        const used = this._onboardMonitorSensors();
        choices = choices.filter((x) => !used.has(x.id));
        if (!choices.length) {
          this._onboard.data.temperature_sensor = "";
          return `<div class="hint">${t("Keine freien Temperaturfühler – bitte einen bestehenden Messraum entfernen oder „Thermostat“ wählen.")}</div>`;
        }
      }
      const opts = (f.allowEmpty ? [["", t("– keins –")]] : []).concat(choices.map((x) => [x.id, x.name]));
      return `<select class="sel" id="${id}" data-onb="${f.key}" data-onbtype="select">${opts.map(([oid, name]) => `<option value="${esc(oid)}"${String(v ?? "") === String(oid) ? " selected" : ""}>${esc(name)}</option>`).join("")}</select>`;
    }
    if (f.type === "multi") {
      let choices = f.choices ? ((this._cfg && this._cfg.choices && this._cfg.choices[f.choices]) || []) : [];
      const cur = Array.isArray(v) ? v : [];
      if (f.key === "extra_trvs") {
        const used = new Set((this._rooms || []).map((r) => (((r.attrs || {}).settings || {}).trv) || "").filter(Boolean));
        const main = (this._onboard && this._onboard.data.trv) || choices[0]?.id;
        choices = choices.filter((x) => !used.has(x.id) && x.id !== main);
      }
      const selected = cur.map((sid) => {
        const c = choices.find((x) => x.id === sid);
        return `<span class="chip2" style="--c:var(--rk-ok)"><i></i>${esc(c ? c.name : sid)} <button class="mini x" data-onbrm="${esc(f.key)}|${esc(sid)}" title="${t("entfernen")}">✕</button></span>`;
      }).join("") || `<span class="v mute">${t("keine")}</span>`;
      const avail = choices.filter((x) => !cur.includes(x.id));
      const add = avail.length ? `<div class="addrow"><select class="sel" data-onbadd="${esc(f.key)}">${avail.map((x) => `<option value="${esc(x.id)}">${esc(x.name)}</option>`).join("")}</select><button class="btn" data-onbaddbtn="${esc(f.key)}" style="--c:var(--rk-eco)"><ha-icon icon="mdi:plus"></ha-icon>${t("Hinzufügen")}</button></div>` : (cur.length ? `<div class="hint">${t("Keine weiteren verfügbar")}</div>` : "");
      return `<div class="chips">${selected}</div>${add}`;
    }
    if (f.type === "toggle") {
      const on = !!v;
      return `<button class="tgl ${on ? "on" : ""}" data-onb="${f.key}" data-onbtype="toggle" data-val="${on ? 1 : 0}" aria-label="${t("umschalten")}"></button>`;
    }
    if (f.type === "number") {
      return `<input class="inp" type="number" id="${id}" data-onb="${f.key}" data-onbtype="number" value="${v ?? ""}" min="${f.min ?? ""}" max="${f.max ?? ""}" step="${f.step ?? 1}">`;
    }
    return `<input class="inp" id="${id}" data-onb="${f.key}" data-onbtype="text" value="${esc(v ?? "")}" placeholder="${esc(f.placeholder || "")}">`;
  },

  _onboardAdd(key, value) {
    if (!this._onboard || !value) return;
    const cur = Array.isArray(this._onboard.data[key]) ? this._onboard.data[key] : [];
    if (!cur.includes(value)) this._onboard.data[key] = [...cur, value];
    this._render();
  },

  _onboardRemove(key, value) {
    if (!this._onboard) return;
    const cur = Array.isArray(this._onboard.data[key]) ? this._onboard.data[key] : [];
    this._onboard.data[key] = cur.filter((x) => x !== value);
    this._render();
  },

  _onboardHtml() {
    if (!this._onboardOpen || !this._onboard) return "";
    const steps = this._onboardVisible();
    const step = steps[this._onboard.step] || steps[0];
    const fields = (step.fields || []).filter((f) => !f.show || f.show(this._onboard.data));
    const body = fields.map((f) => `<label class="mf"><span>${t(f.label)}</span>${this._onboardField(f)}</label>`).join("");
    const last = this._onboard.step >= steps.length - 1;
    return `<div class="sheet onb" role="dialog" aria-modal="false">
        <div class="stitle"><ha-icon icon="mdi:rocket-launch-outline"></ha-icon><span>${t("Einrichtungsassistent")} · ${t(step.title)}</span><button class="onbx" data-onbclose title="${t("Assistent schließen")}" aria-label="${t("Assistent schließen")}">×</button></div>
        <div class="sintro">${this._onboard.copy ? t("Neuer Raum mit den Einstellungen von „{n}“. Name und Geräte wählst du hier, alles andere wird übernommen.", { n: esc(this._onboard.copy.name) }) : t(this._onboard.roomOnly ? "Neuer Raum – die Wohnung bleibt unverändert." : (step.intro || "Schritt {n} von {m}"), { n: this._onboard.step + 1, m: steps.length })}</div>
        ${body || `<div class="hint">${t("Keine weiteren Fragen – bereit zum Abschließen.")}</div>`}
        <div class="sbtns">
          ${this._onboard.step > 0 ? `<button class="btn" data-onbback style="--c:var(--rk-off)"><ha-icon icon="mdi:arrow-left"></ha-icon>${t("Zurück")}</button>` : ""}
          ${last ? `<button class="btn primary" data-onbfinish><ha-icon icon="mdi:check"></ha-icon>${t("Abschließen")}</button>` : `<button class="btn primary" data-onbnext><ha-icon icon="mdi:arrow-right"></ha-icon>${t("Weiter")}</button>`}
          <button class="btn" data-onbclose style="--c:var(--rk-off)">${t("Abbrechen")}</button>
        </div>
    </div>`;
  },

  async _onboardFinish() {
    this._onboardCollect();
    const d = this._onboard.data;
    const hubChanges = {};
    if (!this._onboard.roomOnly) {
      if (d.home_name) hubChanges.name = d.home_name;
      if (d.zone !== undefined) hubChanges.zone = d.zone || null;
      if (d.weather_entity !== undefined) hubChanges.weather_entity = d.weather_entity || null;
      if (d.energy_source) hubChanges.energy_source = d.energy_source;
      if (d.energy_meter !== undefined) hubChanges.energy_meter = d.energy_meter || null;
      if (d.energy_tariff !== undefined) hubChanges.energy_tariff = d.energy_tariff || null;
      if (d.energy_price !== undefined) hubChanges.energy_price = Number(d.energy_price ?? 0.3);
      if (d.energy_base !== undefined) hubChanges.energy_base = Number(d.energy_base ?? 0);
      if (d.energy_meter) hubChanges.energy_enabled = true;
      if (d.pv_yes && d.pv_entity) {
        hubChanges.pv_entity = d.pv_entity;
        hubChanges.pv_self_use = Number(d.pv_self_use ?? 0);
      }
    }
    try {
      if (Object.keys(hubChanges).length) {
        await this._hass.callWS({ type: "raumklima/hub/update", changes: hubChanges, ...this._homeMsg() });
      }
      const create = d.heat_type !== "monitor" ? (d.trv && d.temperature_sensor) : d.temperature_sensor;
      if (create) {
        const roomChanges = {
          name: d.room_name || d.home_name || t("Neuer Raum"),
          trv: d.heat_type === "monitor" ? "" : (d.trv || ""),
          temperature_sensor: d.temperature_sensor,
          room_type: d.room_type || "living",
        };
        if (d.humidity_sensor) roomChanges.humidity_sensor = d.humidity_sensor;
        if ((d.window_sensors || []).length) roomChanges.window_sensors = d.window_sensors;
        if ((d.extra_trvs || []).length) roomChanges.extra_trvs = d.extra_trvs;
        if ((d.shading_covers || []).length) roomChanges.shading_covers = d.shading_covers;
        if (d.heat_type === "floor") {
          if (d.floor_supply) roomChanges.floor_supply = d.floor_supply;
          if (d.floor_return) roomChanges.floor_return = d.floor_return;
        }
        if (d.comfort_temperature !== undefined && d.comfort_temperature !== null) roomChanges.comfort_temperature = Number(d.comfort_temperature);
        if (d.setback_short !== undefined && d.setback_short !== null) roomChanges.setback_short = Number(d.setback_short);
        if (d.setback_long !== undefined && d.setback_long !== null) roomChanges.setback_long = Number(d.setback_long);
        if (d.frost_temperature !== undefined && d.frost_temperature !== null) roomChanges.frost_temperature = Number(d.frost_temperature);
        // In die gerade gewählte Wohnung – ohne „home“ landete der Raum immer in der ersten.
        const created = await this._hass.callWS({ type: "raumklima/room/create", ...roomChanges, ...this._homeMsg() });
        const copy = this._onboard.copy;
        const extra = {};
        if (!copy && d.co2_limit !== undefined) extra.co2_limit = Number(d.co2_limit);
        if (!copy && d.presence_kind) extra.presence_kind = d.presence_kind;
        // Präsenzmelder kennt „Raum anlegen“ nicht – sie kommen mit den übrigen Raumwerten.
        if ((d.presence_sensors || []).length) extra.presence_sensors = d.presence_sensors;
        if (!copy && d.shading_mode) extra.shading_mode = d.shading_mode;
        if (d.heat_type === "floor") extra.floor_heating = true;
        if (copy) {
          Object.assign(extra, copy.values);
          if (d.heat_type !== "floor") for (const k of Object.keys(extra)) if (k.startsWith("floor_")) delete extra[k];
        }
        if (created && created.entry_id && Object.keys(extra).length) {
          await this._hass.callWS({ type: "raumklima/room/update", entry_id: created.entry_id, changes: extra });
        }
      }
      this._onboardOpen = false;
      this._onboard = null;
      this._flash(create ? t("Einrichtung abgeschlossen") : t("Einstellungen übernommen – kein Raum angelegt (Thermostat oder Temperaturfühler fehlt)"));
      await this._load();
      this._section = "rooms";
      this._tab = "general";
      this._render();
    } catch (e) {
      this._flash(t("Fehler: {e}", { e: e.message || e }));
    }
  },
};
