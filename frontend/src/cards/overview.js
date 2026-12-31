import { rkFloorGroups, rkOccupancy, rkDark, rkLook, rkLookStyles, moldBadge, RK_VERSION, rkLayout, rkLayoutApply, rkLayoutColor, rkOnLayoutChanged, PRESENCE, SEASON, STATUS, statusFor, STYLES, VENT, esc, escRe, fmt, humTone, rkClock, rkDuration, rkHomeId, rkHomes, rkHub, rkOpenSince, planTag, rkVersionMismatch, setLang, t, toneVar, rkBind, rkPaint, rkChanged, rkScrolling, rkLater, rkBattery } from "../shared.js";

// Ziel und Wunsch je auf eine eigene Zeile: Der Trennpunkt blieb sonst am Zeilenende
// hängen und schob die obere Zahl nach links.
export function rkTargetLines(text) {
  const i = text.lastIndexOf(" · ");
  const parts = i < 0 ? [text] : [text.slice(0, i), text.slice(i + 3)];
  return parts.filter(Boolean).map((p) => `<span class="tl1">${p}</span>`).join("");
}

/** Raumname der Kachel: Kurzname je nach Einstellung nie, immer oder nur, wenn der volle nicht in eine Zeile passt. */
export function rkTileName(name, short, mode) {
  if (!short || mode === "off") return `<div class="rn">${esc(name)}</div>`;
  if (mode === "always") return `<div class="rn" title="${esc(name)}">${esc(short)}</div>`;
  return `<div class="rn fit" title="${esc(name)}"><span class="voll">${esc(name)}</span><span class="kurz">${esc(short)}</span></div>`;
}

// Kacheln nebeneinander (1–6): zuerst die Angabe an der Karte, dann die der Wohnung, sonst 0 = automatisch
export function rkColumns(config, layout) {
  for (const src of [config, layout]) {
    const n = Math.round(Number(src && src.columns));
    if (n >= 1) return Math.min(6, n);
  }
  return 0;
}

export class RaumklimaOverviewCard extends HTMLElement {
  // Neu zeichnen ohne Springen der Seite
  set _html(html) { rkPaint(this, html); }
  static getConfigForm() {
    return {
      schema: [
        { name: "title", selector: { text: {} } },
        { name: "weather", selector: { entity: { domain: "weather" } } },
        { name: "columns", selector: { number: { min: 1, max: 6, step: 1, mode: "box" } } },
      ],
      computeLabel: (s) => ({ title: t("Titel"), weather: t("Wetter (optional)"), columns: t("Kacheln nebeneinander (leer = wie unter Darstellung)") }[s.name]),
    };
  }
  static getStubConfig() { return { title: t("Heizung") }; }
  setConfig(config) { this._config = config || {}; if (!this.shadowRoot) this.attachShadow({ mode: "open" }); }
  getCardSize() { return 4; }
  getGridOptions() { return { columns: 12, rows: "auto" }; }
  set hass(hass) {
    this._hass = hass;
    setLang(hass);
    // Welche Dashboards gibt es wirklich? Die Zentrale weiß es verlässlicher als hass.dashboards.
    if (!this._dashAsked) {
      this._dashAsked = true;
      hass.callWS({ type: "raumklima/dashboards" })
        .then((r) => { this._known = new Set((r && r.dashboards) || []); this._render(); })
        .catch(() => {});
    }
    // Wetterquelle: es gilt die Einstellung der Wohnung – nicht die Kopie, die beim
    // Anlegen des Dashboards hineingeschrieben wurde.
    if (!this._weatherAsked) {
      this._weatherAsked = true;
      hass.callWS({ type: "raumklima/config", home: rkHomeId(hass, this._config) })
        .then((r) => {
          const wx = r && r.hub && r.hub.options && r.hub.options.weather_entity;
          if (wx && wx !== this._hubWeather) { this._hubWeather = wx; this._render(); }
        })
        .catch(() => {});
    }
    // Darstellung je Wohnung (Reihenfolge, Ausblenden, Farbe)
    if (!this._layoutAsked) {
      this._layoutAsked = true;
      rkLayout(hass, rkHomeId(hass, this._config))
        .then((L) => { this._layout = L; this._render(); })
        .catch(() => {});
    }
    // nur bei Änderungen an Raumklima-Entitäten (und deren Fenstern) neu zeichnen
    const own = Object.values(hass.entities || {}).filter((e) => e.platform === "raumklima").map((e) => e.entity_id);
    const wins = own.filter((id) => id.startsWith("climate.")).flatMap((id) => (hass.states[id] && hass.states[id].attributes.window_entities) || []);
    if (!rkChanged(this, hass, [...own, ...wins]) && this.shadowRoot && this.shadowRoot.firstChild) return;
    if (rkScrolling()) { rkLater(this, () => this._render()); return; }
    this._render();
  }
  // Passt der volle Name in eine Zeile? Nach jedem Zeichnen und bei jeder Breitenänderung.
  _fitNames() {
    const names = [...this.shadowRoot.querySelectorAll(".rn.fit")];
    names.forEach((n) => { n.classList.remove("eng"); n.classList.add("mess"); });
    const tight = names.map((n) => n.clientWidth > 0 && n.firstElementChild.getBoundingClientRect().width > n.clientWidth + 0.5);
    names.forEach((n, i) => { n.classList.remove("mess"); n.classList.toggle("eng", tight[i]); });
    // Beobachtet wird die ha-card: das Element selbst ist inline und meldet keine Breite
    const card = this.shadowRoot.querySelector("ha-card");
    if (!card || card === this._roCard || !this.isConnected || typeof ResizeObserver !== "function") return;
    if (this._ro) this._ro.disconnect();
    this._roCard = card;
    let last = 0;
    this._ro = new ResizeObserver(([x]) => {
      const w = Math.round(x.contentRect.width);
      if (w && w !== last) { last = w; this._fitNames(); }
    });
    this._ro.observe(card);
  }
  connectedCallback() {
    if (this._hass && this.shadowRoot && this.shadowRoot.firstChild) this._fitNames(); // wieder eingehängt (Pop-up)
    this._timer = setInterval(() => (rkScrolling() ? null : this._render()), 30000);
    this._layoutUnsub = rkOnLayoutChanged(() => this._reloadLayout());
  }
  disconnectedCallback() {
    clearInterval(this._timer);
    if (this._ro) { this._ro.disconnect(); this._ro = null; this._roCard = null; }
    if (this._layoutUnsub) this._layoutUnsub();
  }
  _reloadLayout() {
    this._layoutAsked = true;
    rkLayout(this._hass, rkHomeId(this._hass, this._config))
      .then((L) => { this._layout = L; this._sig = null; this._render(); })
      .catch(() => {});
  }

  _render() {
    if (!this._hass) return;
    const homeId = rkHomeId(this._hass, this._config);
    const rooms = Object.values(this._hass.entities || {})
      .filter((e) => e.platform === "raumklima" && e.entity_id.startsWith("climate."))
      .map((e) => this._hass.states[e.entity_id])
      .filter(Boolean)
      .filter((r) => !homeId || !r.attributes.home || r.attributes.home === homeId)
      .sort((a, b) => (a.attributes.friendly_name || "").localeCompare(b.attributes.friendly_name || ""));
    const rows = rkLayoutApply(rooms, this._layout);
    const homes = rkHomes(this._hass);
    const curHome = homeId || (rooms[0] && rooms[0].attributes.home);
    // Nur umschalten, wenn das Ziel-Dashboard wirklich existiert – sonst landet man auf dem Standard
    const curPath = String((this._hass && this._hass.panelUrl) || "").replace(/^\//, "");
    const dashTarget = (h) => {
      const path = String(h.dashboard || "").replace(/^\//, "");
      if (!path) return { ok: false, path };
      const known = (this._hass && this._hass.dashboards) || {};
      const server = this._known instanceof Set ? this._known.has(path) : false;
      return { ok: path === curPath || server || Object.prototype.hasOwnProperty.call(known, path), path };
    };
    const homeBar = homes.length > 1 ? `<div class="homes">${homes.map((h) => {
      const on = h.id === curHome;
      const d = dashTarget(h);
      const title = on || d.ok ? "" : t("Für diese Wohnung ist noch kein eigenes Dashboard eingerichtet – erst anlegen, dann lässt sich umschalten.");
      return `<a class="hm ${on ? "on" : ""}${d.ok || on ? "" : " nodash"}" ${on || !d.ok ? "" : `data-nav="/${esc(d.path)}"`} title="${esc(title)}"><ha-icon icon="mdi:home-outline"></ha-icon>${esc(h.name)}</a>`;
    }).join("")}</div>` : "";
    const heating = rows.filter((r) => r.attributes.status === "heating").length;
    const windows = rows.filter((r) => r.attributes.window_open).length;
    // Ausgeschaltete Räume werden bei Abwesenheit nicht abgesenkt – das war bisher nicht erkennbar
    const offRooms = rows.filter((r) => r.state === "off").length;
    const warn = rows.filter((r) => ["please_open", "please_close", "too_cold"].includes(r.attributes.ventilation) || r.attributes.sync === "failed" || ["sensor_unavailable", "trv_unavailable"].includes(r.attributes.status)).length;
    const wxId = this._hubWeather || this._config.weather;
    const w = wxId ? this._hass.states[wxId] : null;
    const outT = w ? w.attributes.temperature : rows.map((r) => r.attributes.outdoor_temperature).find((v) => v !== undefined && v !== null);
    const outH = w ? w.attributes.humidity : rows.map((r) => r.attributes.outdoor_humidity).find((v) => v !== undefined && v !== null);
    const allSync = rows.every((r) => r.attributes.sync === "ok");
    const hubIds = rkHub(this._hass, curHome);
    const presSt = hubIds.presence ? this._hass.states[hubIds.presence] : null;
    const seasSt = hubIds.heating_mode ? this._hass.states[hubIds.heating_mode] : null;
    const hoSt = hubIds.home_office ? this._hass.states[hubIds.home_office] : null;
    const hoActive = !!(hoSt && (hoSt.state === "on" || hoSt.attributes.active_now));
    const pres = presSt ? PRESENCE[presSt.state] : null;
    const seas = seasSt ? SEASON[seasSt.state] : null;
    const people = presSt ? Object.entries(presSt.attributes.persons || {}) : [];
    const cal = (this._cfg && this._cfg.hub && this._cfg.hub.state && this._cfg.hub.state.calendar) || null;
    const calCur = cal && (cal.events || [])[0];
    const calNext = cal && (cal.upcoming || [])[0];
    const calWhen = (e) => (e && e.all_day ? String(e.start || "").slice(0, 10) : String((e && e.start) || "").slice(11, 16));
    const calLine = calCur || calNext
      ? `<div class="cal" style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:8px 0 0;font-size:.8rem;color:var(--secondary-text-color)">${calCur ? `<span class="chip">📅 ${esc(calCur.summary)} · ${calWhen(calCur)}</span>` : ""}${calNext ? `<span class="next" style="opacity:.8">${t("Als Nächstes")}: ${esc(calNext.summary)} · ${calWhen(calNext)}</span>` : ""}</div>`
      : "";

    const row = (r) => {
      const a = r.attributes;
      const mon = a.monitor === true;
      const s = mon ? { label: t("Überwachung"), tone: "eco", icon: "mdi:eye-outline" } : statusFor(a);
      const v = VENT[a.ventilation];
      const off = r.state === "off";
      const tone = v && a.ventilation !== "ok" ? v.tone : s.tone;
      const label = v && a.ventilation !== "ok" ? v.label : s.label;
      // Steht das Thermostat anders als Raumklimas Ziel? Das erklärt „Heizt“ bei erreichtem Ziel.
      const trvNote = a.trv_target != null && a.temperature != null && Math.abs(a.trv_target - a.temperature) >= 0.3
        ? ` · ${a.offset != null && Math.abs(a.offset) >= 0.1
            ? t("Thermostat {v}° (Abgleich {o}°)", { v: fmt(a.trv_target), o: (a.offset > 0 ? "+" : "") + fmt(a.offset) })
            : t("Thermostat {v}°", { v: fmt(a.trv_target) })}`
        : "";
      const prefix = this._config.strip_prefix ?? "";
      const name = (a.friendly_name || "").replace(new RegExp("^" + escRe(prefix) + "\\s*"), "");
      const short = ((this._layout && this._layout.short) || {})[r.entity_id];
      // Angezeigt wird, worauf der Raum gerade regelt (Zeitplan, Boost, Absenkung).
      // Der Wunsch steht daneben, wenn er davon abweicht – sonst wirken HA-Dial und Karte widersprüchlich (Issue #12).
      const applied = a.effective_target != null ? a.effective_target : a.temperature;
      const wish = a.wish != null ? a.wish : a.temperature;
      const wishDiffers = applied != null && wish != null && Math.abs(applied - wish) >= 0.05;
      // Grund nennen, wenn eine Regel das Ziel setzt (Schimmel, Zeitplan, Boost …):
      // „Ziel 22,2° · Wunsch 19,0°" ließ offen, warum es wärmer ist als gewünscht.
      const tag = planTag(a);
      const targetText = mon
        ? ""
        : off
        ? t("aus")
        : a.plan_reason === "season"
          ? t("Pause")
          : tag
            ? (wishDiffers
              ? t("{tag} {v}° · Wunsch {w}°", { tag: tag, v: fmt(applied), w: fmt(wish) })
              : t("{tag} {v}°", { tag: tag, v: fmt(applied) }))
            : wishDiffers
              ? (applied < wish
                ? t("↓ {v}° · Wunsch {w}°", { v: fmt(applied), w: fmt(wish) })
                : t("Ziel {v}° · Wunsch {w}°", { v: fmt(applied), w: fmt(wish) }))
              : t("Ziel {v}°", { v: fmt(applied) });
      const batt = rkBattery(a);
      return `<div class="room${mon ? " static" : ""}" ${mon ? "" : `data-more="${r.entity_id}"`} style="--tone:${toneVar(tone)}">
        <div class="rtop"><div class="dot"><ha-icon icon="${v && a.ventilation !== "ok" ? v.icon : s.icon}"></ha-icon></div>
          ${(() => {
            // Person: belegt (Melder oder Schalter); durchgestrichen nur bei Schalter-Steuerung (#85)
            const o = rkOccupancy(a);
            if (!o || (!o.in && !o.switch)) return "";
            return `<ha-icon class="occ${o.in ? "" : " off"}" icon="${o.in ? "mdi:account" : "mdi:account-off-outline"}" title="${esc(o.why)}"></ha-icon>`;
          })()}
          ${a.dehumidifier_active ? `<span class="dehum${a.dehumidifier_maxed ? " maxed" : ""}" title="${esc(a.dehumidifier_maxed ? t("Entfeuchter läuft ohne Besserung") : t("Entfeuchter läuft"))}"><ha-icon icon="mdi:air-humidifier"></ha-icon>${a.dehumidifier_since ? `<span>${rkDuration(Date.now() - Date.parse(a.dehumidifier_since))}</span>` : ""}</span>` : ""}
          ${a.window_open ? `<span class="wopen${a.window_virtual && a.room ? " tap" : ""}" ${a.window_virtual && a.room ? `data-winclose="${esc(a.room)}" title="${esc(t("Fenster ist zu – antippen, dann heizt der Raum gleich weiter"))}" role="button"` : ""}><ha-icon class="win" icon="mdi:window-open-variant"></ha-icon>${(() => { const s = rkOpenSince(this._hass, a); return s ? `<span title="${t("offen seit {c}", { c: rkClock(s) })}">${rkDuration(Date.now() - s)}</span>` : ""; })()}</span>` : ""}</div>
        ${rkTileName(name, short, this._layout && this._layout.short_mode)}
        <div class="rs">${label}${mon ? "" : moldBadge(a)}${trvNote}</div>
        <div class="rbottom">
          <div class="rt">${fmt(a.current_temperature)}°</div>
          <div class="rmeta">${rkTargetLines(targetText)}<span class="rinfo">${batt ? `<span class="${batt.low ? "low" : ""}" title="${esc(batt.tip)}"><ha-icon icon="${batt.icon}"></ha-icon>${fmt(batt.level, 0)} %</span>` : ""}${a.humidity_sensor ? `<b style="--st:${toneVar(humTone(a.current_humidity))}" title="${esc(t("Feuchte"))}"><ha-icon icon="mdi:water-percent"></ha-icon>${fmt(a.current_humidity, 0)} %</b>` : ""}</span></div>
        </div>
      </div>`;
    };

    const look = rkLook(this._config);
    const cols = rkColumns(this._config, this._layout);
    const grid = `<div class="rooms${cols ? ` fixed${cols > 2 ? " many" : ""}` : ""}"${cols ? ` lang="${esc((this._hass.locale && this._hass.locale.language) || this._hass.language || "de")}" style="--cols:${cols}"` : ""}>`;
    const settings = (rows[0] && rows[0].attributes.settings) || {};
    const dark = look !== "classic" && rkDark(this._hass, this._config, settings);
    this._html = `<style>${STYLES}${rkLookStyles(look)}
      .head { display:flex; align-items:flex-end; gap:16px; flex-wrap:wrap; }
      .title { font-size:1.5rem; font-weight:650; letter-spacing:-.02em; color:var(--primary-text-color); }
      .sub { color:var(--secondary-text-color); font-size:.9rem; margin-top:2px; }
      .ver { display:block; margin-top:3px; font-size:.72rem; letter-spacing:.02em;
             color:color-mix(in srgb, var(--secondary-text-color) 75%, transparent); }
      .out { text-align:right; color:var(--primary-text-color); }
      .out b { font-size:1.6rem; font-weight:300; letter-spacing:-.03em; }
      .out span { display:block; font-size:.78rem; color:var(--secondary-text-color); }
      .kpis { display:flex; gap:8px; margin:16px 0 8px; flex-wrap:wrap; }
      .rooms { display:grid; gap:10px; grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); }
      /* höchstens --cols Spalten; unter 92 px je Kachel (Handy) lieber eine weniger */
      ha-card .rooms.rooms.fixed { gap:10px; }
      .rooms.fixed { grid-template-columns: repeat(auto-fill, minmax(max(92px, calc((100% - (var(--cols) - 1) * 10px) / var(--cols) - .1px)), 1fr)); }
      .rooms.fixed .room { container-type:inline-size; min-width:0; overflow-wrap:anywhere; hyphens:auto; }
      .rooms.fixed.many .room { padding:12px 9px; }
      .rooms.fixed .rmeta { min-width:0; }
      @container (max-width: 150px) {
        .rooms.fixed .rtop { flex-wrap:wrap; gap:4px; }
        .rooms.fixed .dot { width:28px; height:28px; border-radius:10px; } .rooms.fixed .dot ha-icon { --mdc-icon-size:17px; }
        .rooms.fixed .rn { font-size:.88rem; } .rooms.fixed .rs { font-size:.7rem; }
        .rooms.fixed .rbottom { flex-direction:column; align-items:stretch; gap:6px; padding-top:6px; }
        .rooms.fixed .rt { font-size:1.4rem; } .rooms.fixed .rmeta { font-size:.7rem; }
      }
      .floor + .floor { margin-top:22px; }
      .fhead { display:flex; align-items:center; gap:8px; margin:6px 2px 10px; font-weight:650; font-size:.95rem; color:var(--primary-text-color); }
      .fhead ha-icon { --mdc-icon-size:20px; color:var(--secondary-text-color); }
      .fhead span { font-weight:500; font-size:.8rem; color:var(--secondary-text-color); }
      .room.static { cursor:default; }
      .room { display:flex; flex-direction:column; gap:2px; padding:14px; border-radius:20px; cursor:pointer; min-height:130px;
        background: color-mix(in srgb, var(--tone) 7%, color-mix(in srgb, var(--primary-text-color) 3%, transparent));
        border: 1px solid color-mix(in srgb, var(--tone) 18%, transparent); transition: transform .15s, background .2s; }
      .room:hover { transform: translateY(-2px); background: color-mix(in srgb, var(--tone) 12%, transparent); }
      .rtop { display:flex; justify-content:space-between; align-items:center; margin-bottom:6px; }
      .dot { width:36px; height:36px; border-radius:12px; display:grid; place-items:center; color:var(--tone); background: color-mix(in srgb, var(--tone) 16%, transparent); }
      .dot ha-icon { --mdc-icon-size:20px; }
      .win { color: var(--rk-air); --mdc-icon-size:20px; }
      .occ { color: var(--rk-ok); --mdc-icon-size:18px; margin-left:auto; margin-right:6px; }
      .occ.off { color: var(--secondary-text-color); opacity:.8; }
      .dehum { display:inline-flex; align-items:center; gap:3px; margin-left:auto; margin-right:6px; padding:1px 6px 1px 4px; border-radius:999px; background:color-mix(in srgb, var(--rk-air) 16%, transparent); color:var(--rk-air); font-size:.78rem; font-weight:600; font-variant-numeric:tabular-nums; }
      .dehum ha-icon { --mdc-icon-size:16px; animation: rkdehum 2.4s ease-in-out infinite; }
      .dehum.maxed { color:var(--rk-warn); background:color-mix(in srgb, var(--rk-warn) 16%, transparent); }
      .occ + .dehum { margin-left:0; }
      @keyframes rkdehum { 0%,100% { opacity:1; } 50% { opacity:.45; } }
      @media (prefers-reduced-motion: reduce) { .dehum ha-icon { animation:none; } }
      .wopen { display:inline-flex; align-items:center; gap:4px; color:var(--rk-air); font-size:.78rem; font-weight:600; font-variant-numeric:tabular-nums; }
      .wopen.tap { cursor:pointer; padding:2px 8px; border-radius:999px; border:1px dashed currentColor; }
      .wopen.tap:hover { background:color-mix(in srgb, currentColor 12%, transparent); }
      .rn { font-weight:650; color:var(--primary-text-color); }
      .rn.fit .kurz, .rn.eng .voll { display:none; } .rn.eng .kurz { display:inline; } .rn.mess .voll { white-space:nowrap; }
      .rs { font-size:.78rem; color: var(--tone); font-weight:600; }
      .homes { display:flex; gap:6px; margin:-4px 0 14px; flex-wrap:wrap; }
      .hm { all:unset; cursor:pointer; display:inline-flex; align-items:center; gap:6px; padding:8px 16px; border-radius:999px; font-weight:650; font-size:.95rem;
        color:var(--secondary-text-color); background: color-mix(in srgb, var(--primary-text-color) 6%, transparent); }
      .hm ha-icon { --mdc-icon-size:17px; }
      .hm.on { background: color-mix(in srgb, var(--primary-text-color) 16%, transparent); color: var(--primary-text-color); box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--primary-text-color) 30%, transparent); cursor:default; }
      .hm.nodash { opacity:.5; cursor:default; }
      .rbottom { margin-top:auto; display:flex; align-items:flex-end; justify-content:space-between; gap:8px; }
      .rt { font-size:1.7rem; font-weight:300; letter-spacing:-.03em; font-variant-numeric: tabular-nums; color:var(--primary-text-color); line-height:1; }
      .rmeta { text-align:right; font-size:.78rem; color:var(--secondary-text-color); display:flex; flex-direction:column; gap:2px; }
      .rt { white-space:nowrap; }
      .tl1 { white-space:nowrap; }
      .rmeta b { color: var(--st); font-weight:650; }
      .rinfo { display:flex; flex-wrap:wrap; justify-content:flex-end; gap:2px 8px; font-variant-numeric:tabular-nums; }
      .rinfo > * { display:inline-flex; align-items:center; gap:2px; white-space:nowrap; } .rinfo ha-icon { --mdc-icon-size:15px; } .rinfo .low { color:var(--rk-warn); font-weight:650; }
    </style>
    <ha-card class="${look === "classic" ? "" : look}${dark ? " dark" : ""}" style="--tone:${toneVar(warn ? "warn" : heating ? "heat" : "ok")}">
      ${homeBar}
      <div class="head">
        <div style="flex:1;min-width:0"><div class="title">${this._config.title || t("Heizung")}</div>
          <div class="sub">${t("{r} Räume · {h} heizen · {w} Fenster offen", { r: rows.length, h: heating, w: windows })}<span class="ver">Raumklima ${RK_VERSION}${(() => {
            const neu = rkVersionMismatch(this._cfg, RK_VERSION);
            return neu
              ? ` <span title="${esc(t("Die Karte im Browser ist älter als die Integration – Seite mit Strg+Shift+R neu laden."))}" style="color:var(--rk-warn)">· ${esc(t("neu: {v} – Seite neu laden", { v: neu }))}</span>`
              : "";
          })()}</span></div></div>
        ${outT !== undefined && outT !== null ? `<div class="out"><b>${fmt(outT)}°</b><span>${t("außen · {h} %", { h: fmt(outH, 0) })}</span></div>` : ""}
      </div>
      <div class="kpis">
        <span class="chip" style="--tone:${toneVar(heating ? "heat" : "off")}"><ha-icon icon="mdi:fire"></ha-icon>${t("{n} heizen", { n: heating })}</span>
        ${pres && presSt && ["away_short", "away_long"].includes(presSt.state) && offRooms ? `<span class="chip" style="--tone:${toneVar("off")}"><ha-icon icon="mdi:power-plug-off"></ha-icon>${offRooms > 1 ? t("{n} Räume aus", { n: offRooms }) : t("1 Raum aus")}</span>` : ""}
        <span class="chip" style="--tone:${toneVar(windows ? "air" : "off")}"><ha-icon icon="mdi:window-open-variant"></ha-icon>${t("{n} offen", { n: windows })}</span>
        <span class="chip" style="--tone:${toneVar(warn ? "warn" : "ok")}"><ha-icon icon="${warn ? "mdi:alert-circle-outline" : "mdi:check-circle-outline"}"></ha-icon>${warn ? (warn > 1 ? t("{n} Hinweise", { n: warn }) : t("1 Hinweis")) : t("alles gut")}</span>
        <span class="chip" style="--tone:${toneVar(allSync ? "ok" : "warn")}"><ha-icon icon="mdi:sync"></ha-icon>${allSync ? t("synchron") : t("sendet …")}</span>
        ${pres && presSt.attributes.configured ? people.map(([id, p]) => {
          const place = p.place === "home" ? t("Zuhause") : p.place === "away" ? t("unterwegs") : p.place && p.place !== "unknown" ? p.place : t("unbekannt");
          const isHome = p.present === true || p.place === "home";
          const tone = isHome ? "ok" : p.approaching ? "warn" : p.place === "away" ? "cold" : p.place && p.place !== "unknown" ? "air" : "off";
          const icon = isHome ? "mdi:home-account" : p.approaching ? "mdi:car-arrow-right" : p.place === "away" ? "mdi:home-export-outline" : p.place && p.place !== "unknown" ? "mdi:map-marker-outline" : "mdi:account-question-outline";
          return `<span class="chip" data-more="${esc(id)}" style="--tone:${toneVar(tone)};cursor:pointer"><ha-icon icon="${icon}"></ha-icon>${esc(p.name)} · ${esc(place)}</span>`;
        }).join("") : ""}
        ${pres && presSt.attributes.configured && presSt.state === "preheat" && presSt.attributes.preheat_by ? `<span class="chip" data-more="${hubIds.presence}" style="--tone:${toneVar("heat")};cursor:pointer"><ha-icon icon="mdi:home-clock"></ha-icon>${t("Vorheizen")} · ${esc(presSt.attributes.preheat_by)}</span>` : ""}
        ${seas ? `<span class="chip" data-more="${hubIds.heating_mode}" style="--tone:${toneVar(seas.tone)};cursor:pointer"><ha-icon icon="${seas.icon}"></ha-icon>${seas.label}${seasSt.attributes.mean_combined != null ? ` · Ø ${fmt(seasSt.attributes.mean_combined)}°` : ""}</span>` : ""}
        ${hoActive ? `<span class="chip" data-more="${hubIds.home_office}" style="--tone:${toneVar("heat")};cursor:pointer"><ha-icon icon="mdi:home-city"></ha-icon>${t("Homeoffice")}</span>` : ""}
      </div>
      ${calLine}
      ${(() => {
        // Beta (#80): nach Stockwerk gruppieren, nur wenn in „Darstellung“ eingeschaltet
        const groups = this._layout && this._layout.beta_floors ? rkFloorGroups(this._hass, rows) : [];
        if (!groups.length) return `${grid}${rows.map(row).join("")}</div>`;
        return groups.map((g) => `<div class="floor"><div class="fhead"><ha-icon icon="${esc(g.icon)}"></ha-icon>${esc(g.name)}<span>${g.rooms.length}</span></div>${grid}${g.rooms.map(row).join("")}</div></div>`).join("");
      })()}
    </ha-card>`;
    this._fitNames();
    this.shadowRoot.querySelectorAll("[data-winclose]").forEach((b) =>
      rkBind(this, b, "click", (ev) => {
        // #124: geschätztes Fenster (ohne Kontakt) als geschlossen bestätigen
        ev.stopPropagation();
        this._hass.connection.sendMessagePromise({ type: "raumklima/room/window_closed", entry_id: b.dataset.winclose })
          .catch((e) => console.error("raumklima window_closed:", e));
      }));
    this.shadowRoot.querySelectorAll("[data-more]").forEach((b) =>
      rkBind(this, b, "click", () => this.dispatchEvent(new CustomEvent("hass-more-info", { detail: { entityId: b.dataset.more }, bubbles: true, composed: true }))));
    this.shadowRoot.querySelectorAll("[data-nav]").forEach((el) => rkBind(this, el, "click", () => {
      history.pushState(null, "", el.dataset.nav);
      window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
    }));
  }
}
