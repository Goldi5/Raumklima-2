// Einstellungsseite (Liste statt Reiter, Temperaturskala, Wochenplan) – seit 2.0.4 Standard.
// Mit layout.old_settings zeichnet weiter die bisherige RaumklimaSettingsCard.
// Hier stehen nur Aufbau und Aussehen – Werte, Speichern und alle Handler kommen unverändert von dort.
import { hintSeen, markHint } from "./settings/menu.js";
import { HISTORY_STYLES, ISSUE_STYLES, SETTINGS_STYLES, STATUS, STYLES, esc, fmt, planText, rkBind, rkEnhanceSelects, rkManualUrl, rkPaint, rkTrackPointer, schedDayName, schedDaysLabel, t, toneVar } from "../shared.js";
import { RK_NUM } from "../fields.js";
import { RaumklimaSettingsCard } from "./settings.js";
import { ROOM_TABS, ROOM_TAB_DEFAULT, SETTINGS_ROOM_GROUPS, SETTINGS_SECTIONS } from "./settings/const.js";
import { NEU_STYLES } from "./settings_neu_styles.js";

const LEVELS = [
  ["comfort_temperature", "Wunsch", "#ff7a45", "Gilt, wenn jemand da ist."],
  ["setback_short", "Kurz weg", "#ffb020", "Gilt, sobald alle weg sind."],
  ["setback_long", "Länger weg", "#8b7cf6", "Gilt ab 24 h oder im Urlaub."],
  ["frost_temperature", "Frostschutz", "#4f9dff", "Darunter heizt der Raum immer."],
];
const LMIN = 5, LMAX = 25, LPX = 24;

const OLD = "raumklima-settings-alt";
const SEEN = "raumklima-settings-neu-seen";

export class RaumklimaSettingsNeuCard extends RaumklimaSettingsCard {
  // Bis die Darstellung geladen ist, gilt der zuletzt in diesem Browser gesehene Stand (sonst blitzt die falsche Seite auf)
  _nActive() {
    const home = this._homeId(); // beim allerersten Zeichnen oft noch unbekannt: dann gilt die zuletzt gezeigte Wohnung
    const key = home ? `${OLD}:${home}` : OLD;
    try {
      if (!this._layout) return localStorage.getItem(key) !== "1";
      for (const k of [key, OLD]) if (this._layout.old_settings) localStorage.setItem(k, "1"); else localStorage.removeItem(k);
    } catch (e) { /* ohne Speicher: Standard */ }
    return !(this._layout && this._layout.old_settings);
  }
  // Einmal je Browser: die Seite sieht seit 2.0.4 anders aus. Wer noch keinen Raum hat, kennt die alte nicht.
  _nHello() {
    if (!this._orderedRooms().length || hintSeen(SEEN) || hintSeen("raumklima-settings-neu")) return "";
    return `<div class="khint"><span>${t(this._admin ? "Die Einstellungen sehen jetzt anders aus, deine Werte sind unverändert. Zurück zur alten Seite: Menü oben rechts → „Bisherige Ansicht“." : "Die Einstellungen sehen jetzt anders aus, deine Werte sind unverändert.")}</span><button data-nhello>${t("Verstanden")}</button></div>`;
  }

  // ------------------------------------------------------------ Texte für die Liste
  _nStatus(r) {
    const a = r.attrs;
    if (a.window_open) return [t("Fenster offen"), "warn"];
    if (a.monitor) return [t("nur Messen"), ""];
    const s = STATUS[a.status];
    return [s && s.label ? s.label : t("–"), a.status === "heating" ? "heat" : ""];
  }
  _nOpt(r, key) { return this._roomOpt(r, key) ?? (r.attrs.settings || {})[key] ?? r.attrs[key]; }
  _nTopic(r, id) {
    const a = r.attrs, s = a.settings || {};
    const opt = (k) => this._nOpt(r, k);
    const deg = (v) => (v == null ? "–" : `${fmt(v)}°`);
    if (id === "control") return [t("Wunsch {w}, kurz weg {k}", { w: deg(opt("comfort_temperature")), k: deg(opt("setback_short")) }), ""];
    if (id === "schedule") {
      const l = this._nOpt(r, "schedules") || [];
      return [l.length ? `${schedDaysLabel(l[0].days)} ${l[0].start} – ${l[0].end}${l.length > 1 ? t(" und {n} weitere", { n: l.length - 1 }) : ""}` : t("kein Zeitfenster"), ""];
    }
    if (id === "windows") {
      const n = (a.window_entities || []).length;
      return [`${n ? t(n > 1 ? "{n} Kontakte" : "1 Kontakt", { n }) : t("kein Kontakt")}${a.window_open ? t(", gerade offen") : ""}`, a.window_open ? "warn" : ""];
    }
    if (id === "presence") { const n = Object.keys(s.presence_sensors || {}).length; return [n ? t("{n} Melder", { n }) : t("kein Melder"), ""]; }
    if (id === "sources") { const n = (a.heat_sources || []).length; return [n ? t("{n} Quellen", { n }) : t("nur Heizkörper"), ""]; }
    if (id === "devices") { const n = 1 + (s.extra_trvs || []).length; return [`${a.monitor ? t("nur Messen") : t(n > 1 ? "{n} Thermostate" : "1 Thermostat", { n })}${a.temperature_sensor ? t(", eigener Raumfühler") : ""}`, ""]; }
    if (id === "notify") return [(this._st(r.sib.notifications) || {}).state === "off" ? t("aus") : t("an"), ""];
    if (id === "mold") return [this._nOpt(r, "mold_mode") === "off" ? t("aus") : t("an"), ""];
    if (id === "learn") return [s.heatup && s.heatup.minutes_2k != null ? t("+2° in etwa {m} min", { m: fmt(s.heatup.minutes_2k, 0) }) : t("lernt noch"), ""];
    return ["", ""];
  }
  _nSection(id) {
    const hub = (this._cfg && this._cfg.hub) || {}, st = hub.state || {};
    const issues = (st.issues || []).filter((i) => i.severity !== "info").length;
    if (id === "presence") { const n = (this._hubOpt("residents") || []).length; return [n ? t(n > 1 ? "{n} Bewohner" : "1 Bewohner", { n }) : t("noch niemand hinterlegt"), n ? "" : "warn"]; }
    if (id === "energy") return [this._hubOpt("energy_enabled") ? t("Zähler und Preise aktiv") : t("Heizsaison, Tarife, Berichte"), ""];
    if (id === "notify") { const n = Object.keys(this._hubOpt("recipients") || {}).length; return [n ? t(n > 1 ? "an {n} Empfänger" : "an 1 Empfänger", { n }) : t("noch kein Empfänger"), n ? "" : "warn"]; }
    if (id === "home") return [esc(this._ctxHome || ""), ""];
    if (id === "display") return [t("Kacheln, Reihenfolge, Farben"), ""];
    return issues ? [t(issues > 1 ? "{n} Hinweise" : "1 Hinweis", { n: issues }), "warn"] : [t("Selbsttest und Diagnose"), ""];
  }

  // ------------------------------------------------------------ Bausteine
  _nItem({ attr, icon, name, sub, tone, right = "", on = false, color = "" }) {
    return `<button class="nitem ${on ? "on" : ""}" ${attr}${on ? ' aria-current="page"' : ""}>
      ${icon ? `<ha-icon icon="${icon}"></ha-icon>` : `<span class="ndot" style="background:${color}"></span>`}
      <span class="ntx"><b>${name}</b><small class="${tone || ""}">${sub}</small></span>${right}<ha-icon class="nch" icon="mdi:chevron-right"></ha-icon></button>`;
  }
  _nMenu(room) {
    const b = (attr, icon, label, cls = "") => `<button class="${cls}" ${attr}><ha-icon icon="${icon}"></ha-icon>${t(label)}</button>`;
    const id = room && (room.attrs.settings || {}).entry_id;
    const roomPart = room ? `
      ${b(`data-onlychg aria-pressed="${!!this._onlyChanged}"`, "mdi:filter-outline", this._onlyChanged ? "Alle Einstellungen zeigen" : "Nur Geändertes zeigen")}
      ${this._admin ? b(`data-copyroom="${room.id}"`, "mdi:content-copy", "Raum kopieren") + b(`data-applyall="${room.id}"`, "mdi:content-duplicate", "Für alle Räume übernehmen") + b(`data-resetroom="${room.id}"`, "mdi:backup-restore", "Auf Standard zurücksetzen") : ""}
      ${this._admin && id ? b(`data-deleteroom="${esc(id)}"`, "mdi:delete-outline", "Raum löschen", "bad") : ""}<hr>` : "";
    return `<details class="nmenu"><summary aria-label="${t("Mehr")}" title="${t("Mehr")}"><ha-icon icon="mdi:dots-vertical"></ha-icon></summary><div class="npop">${roomPart}
      ${room ? "" : b(`data-onlychg aria-pressed="${!!this._onlyChanged}"`, "mdi:filter-outline", this._onlyChanged ? "Alle Einstellungen zeigen" : "Nur Geändertes zeigen")}
      ${b(`data-pro aria-pressed="${!!this._pro}"`, "mdi:unfold-more-horizontal", this._pro ? "Seltene Einstellungen zuklappen" : "Alles aufklappen")}
      ${b("data-onboard", "mdi:rocket-launch-outline", "Einrichtungsassistent")}${b("data-selftest", "mdi:clipboard-check-outline", "Selbsttest")}
      ${b("data-diag", "mdi:file-download-outline", "Diagnose")}${b("data-backup", "mdi:content-save-outline", "Sichern")}
      ${this._admin ? b("data-restore", "mdi:file-restore-outline", "Wiederherstellen") : ""}
      ${this._admin && this._layout ? b('data-lsettings="false"', "mdi:view-dashboard-outline", "Bisherige Ansicht") : ""}
      <a href="${rkManualUrl()}" target="_blank" rel="noopener"><ha-icon icon="mdi:book-open-variant"></ha-icon>${t("Handbuch (PDF)")}</a>${b("data-bug", "mdi:bug-outline", "Fehler melden")}</div></details>`;
  }

  // ------------------------------------------------------------ Temperaturskala
  _nLadder(r) {
    const s = r.attrs.settings || {}, scope = `room:${s.entry_id}`;
    const v = Object.fromEntries(LEVELS.map(([k]) => [k, Number(this._nOpt(r, k) ?? (k === "frost_temperature" ? 5 : 18))]));
    const y = (x) => Math.round((LMAX - Math.max(LMIN, Math.min(LMAX, x))) * LPX);
    let last = -99;
    const cur = LEVELS.find(([k]) => k === this._nlev) || LEVELS[0];
    const lv = LEVELS.map(([k, name, color]) => {
      last = Math.max(y(v[k]) - 24, last + 50);
      return `<button class="nlv ${k === cur[0] ? "on" : ""}" data-nlev="${k}" aria-pressed="${k === cur[0]}" style="top:${last}px"><i style="background:${color}"></i><span>${t(name)}</span><b>${fmt(v[k])}°</b></button>`;
    }).join("");
    const band = (a, b, c) => `<i style="top:${y(v[a])}px;height:${Math.max(0, y(v[b]) - y(v[a]))}px;background:${c}"></i>`;
    const i = LEVELS.indexOf(cur), f = RK_NUM[cur[0]] || { step: 0.5, min: 5, max: 28 };
    const hi = i ? Math.min(f.max, v[LEVELS[i - 1][0]]) : f.max, lo = i < 3 ? Math.max(f.min, v[LEVELS[i + 1][0]]) : f.min;
    const btn = (d, icon, l) => `<button class="nbig" data-opt="${scope}" data-key="${cur[0]}" data-step="${f.step}" data-min="${lo}" data-max="${hi}" data-val="${v[cur[0]]}" data-d="${d}" aria-label="${t(l)}" ${this._admin ? "" : "disabled"}><ha-icon icon="${icon}"></ha-icon></button>`;
    const now = r.attrs.current_temperature;
    return `<section class="nbox nlad"><div class="ngrid"><div>
      ${now != null ? `<div class="nnow"><i></i>${t("Gerade gemessen: {v}°", { v: fmt(now) })}</div>` : ""}
      <div class="nscale" style="height:${(LMAX - LMIN) * LPX + 26}px">${[25, 20, 15, 10, 5].map((x) => `<span class="ntick" style="top:${y(x) - 9}px">${x}°</span>`).join("")}
        <div class="nbar" style="height:${(LMAX - LMIN) * LPX}px">${band("comfort_temperature", "setback_short", LEVELS[0][2])}${band("setback_short", "setback_long", LEVELS[1][2])}${band("setback_long", "frost_temperature", LEVELS[2][2])}</div>
        ${now != null ? `<div class="nmark" style="top:${y(now) - 2}px"></div>` : ""}${lv}</div></div>
      <div class="nedit"><div class="nset">${btn(-1, "mdi:minus", "kälter")}<div><strong>${fmt(v[cur[0]])}°</strong><span>${t(cur[1])}</span></div>${btn(1, "mdi:plus", "wärmer")}</div><p>${t(cur[3])}</p></div></div></section>`;
  }

  // ------------------------------------------------------------ Wochenplan
  _nWeekOk(r) {
    const s = r.attrs.settings || {};
    return !this._nOpt(r, "schedule_from") && !(this._roomOpt(r, "schedule_entity") ?? s.schedule_entity);
  }
  _nWeek(r) {
    const s = r.attrs.settings || {}, id = s.entry_id, ro = !this._admin;
    const list = this._schedList(id, this._nOpt(r, "schedules") || []);
    this._nsel = Math.min(this._nsel || 0, Math.max(0, list.length - 1));
    const on = (w, d) => !(w.days || []).length || w.days.includes(d);
    const bar = (w, i, a, b) => `<button class="nblk ${i === this._nsel ? "on" : ""}" data-nwin="${i}" style="left:${(a / 14.4).toFixed(2)}%;width:${((b - a) / 14.4).toFixed(2)}%" aria-label="${esc(`${w.start} – ${w.end}, ${fmt(w.temperature)}°`)}">${b - a >= 170 ? `${fmt(w.temperature)}°` : ""}</button>`;
    const days = [0, 1, 2, 3, 4, 5, 6].map((d) => `<div class="nday"><span>${esc(schedDayName(d))}</span><div>${list.map((w, i) => {
      const a = this._schedStart(w), b = this._schedEnd(w);
      if (b > a) return on(w, d) ? bar(w, i, a, b) : "";
      return (on(w, d) ? bar(w, i, a, 1440) : "") + (on(w, (d + 6) % 7) && b > 0 ? bar(w, i, 0, b) : ""); // über Mitternacht
    }).join("")}</div></div>`).join("");
    const w = list[this._nsel], i = this._nsel;
    const line = (l, x) => `<div class="nline"><span>${t(l)}</span>${x}</div>`;
    const edit = w ? `<div class="ndays">${[0, 1, 2, 3, 4, 5, 6].map((d) => `<button class="${on(w, d) ? "on" : ""}" aria-pressed="${on(w, d)}" data-schedday="${id}|${i}|${d}" ${ro ? "disabled" : ""}>${esc(schedDayName(d))}</button>`).join("")}</div>
      ${line("Von", this._tmBtn(`sched:${id}|${i}|start`, w.start, ro, t("von")))}${line("Bis", this._tmBtn(`sched:${id}|${i}|end`, w.end, ro, t("bis")))}
      ${line("Temperatur", `<div class="stepper"><button data-schedtemp="${id}|${i}" data-d="-1" aria-label="${t("weniger")}" ${ro ? "disabled" : ""}>−</button><b>${fmt(w.temperature)} °C</b><button data-schedtemp="${id}|${i}" data-d="1" aria-label="${t("mehr")}" ${ro ? "disabled" : ""}>+</button></div>`)}
      ${this._schedSourcesRow(id, w, i, ro)}${this._schedAlwaysRow(id, w, i, ro)}
      ${ro ? "" : `<button class="ndel" data-scheddel="${id}|${i}"><ha-icon icon="mdi:delete-outline"></ha-icon>${t("Zeitfenster löschen")}</button>`}` : `<p class="nempty">${t("Noch kein Zeitfenster. Ohne Zeitplan gilt die Wunschtemperatur, solange jemand da ist.")}</p>`;
    return `<div class="ngrid"><section class="nbox nweek"><div class="naxis"><span>0</span><span>6</span><span>12</span><span>18</span><span>24 ${t("Uhr")}</span></div>${days}</section>
      <section class="nbox nwed">${edit}${ro ? "" : `<button class="nadd" data-schedadd="${id}" data-nadd><ha-icon icon="mdi:plus"></ha-icon>${t("Zeitfenster hinzufügen")}</button>`}</section></div>`;
  }

  // ------------------------------------------------------------ Zeichnen
  _render() {
    if (!this._hass || !this._rooms) return;
    const active = this._nActive();
    if (this._nWas !== undefined && active !== this._nWas) this.shadowRoot.innerHTML = ""; // Umschalten: ganz neu aufbauen
    if (active && !this._nWas && !this._nClicked) { this._section = "rooms"; this._tab = "general"; } // beginnt mit der Liste
    this._nClicked = false;
    this._nWas = active;
    if (!active) { super._render(); return; }
    rkTrackPointer(this);
    if (this._onboardOpen && this._onboardCollect) this._onboardCollect();
    this._nav2 = true;
    if (this._pro === undefined) { try { this._pro = localStorage.getItem("raumklima-settings-pro") === "1"; } catch (e) { this._pro = false; } }
    this._moreOpen = this._moreOpen || new Map();
    this._schedOpen = this._schedOpen || new Map();
    if (this._renderSoon()) return;
    const rooms = this._orderedRooms();
    const section = SETTINGS_SECTIONS.find((x) => x.id === this._section) || SETTINGS_SECTIONS[0];
    this._section = section.id;
    if (this._tab !== "general" && !rooms.find((r) => r.id === this._tab)) this._tab = "general";
    if (this._roomTabRoom !== this._tab) {
      // Sprung auf eine Unterseite behält sie, ein Raumwechsel beginnt auf der Übersicht
      if (!this._nKeepTab) this._roomTab = ROOM_TAB_DEFAULT;
      this._roomTabRoom = this._tab;
    }
    this._nKeepTab = false;
    if (!ROOM_TABS.some((x) => x.id === this._roomTab)) this._roomTab = ROOM_TAB_DEFAULT;
    const room = section.id === "rooms" ? rooms.find((r) => r.id === this._tab) : null;
    this._allowedGroups = section.id === "rooms" ? (room ? [...SETTINGS_ROOM_GROUPS] : []) : [...section.groups];
    if (!this._allowedGroups.includes(this._group)) this._group = this._allowedGroups[0] || null;
    const homes = (this._cfg && this._cfg.homes) || [];
    const me = homes.find((h) => h.entry_id === this._homeId());
    this._ctxHome = me ? me.name : (this._config && this._config.home) || t("Wohnung");
    const start = section.id === "rooms" && !room && !this._onboardOpen;
    const topics = room && this._roomTab === ROOM_TAB_DEFAULT && !this._onlyChanged && !this._onboardOpen;
    const searching = !!String(this._search || "").trim();
    const page = searching ? "search" : start ? "start" : topics ? "topics" : "page";
    const tabs = ROOM_TABS.filter((x) => !(room && room.attrs.monitor && ["control", "schedule", "sources"].includes(x.id)));
    const plain = !this._onboardOpen && !this._onlyChanged && !searching;
    const can = room && plain && !room.attrs.monitor && this._cfgRoom(room);
    const lad = can && this._roomTab === "control", wk = can && this._roomTab === "schedule" && this._nWeekOk(room);
    const extra = lad ? this._nLadder(room) : wk ? this._nWeek(room) : "";
    const a = room ? room.attrs : null;
    const cur = room ? ROOM_TABS.find((x) => x.id === this._roomTab) : null;
    const temps = room ? `${a.current_temperature != null ? `${fmt(a.current_temperature)}°` : "–"}${a.monitor ? "" : `, ${t("Ziel {v}°", { v: fmt(a.effective_target ?? a.temperature) })}`}` : "";
    const stat = room ? this._nStatus(room) : ["", ""];
    const title = this._onboardOpen ? t("Einrichtung") : room ? esc(room.name) : start ? t("Räume") : t(section.id === "home" ? "Wohnung" : section.label);
    const tabName = (x) => t(x.id === "control" ? "Temperatur" : x.label);
    const roomBtns = rooms.map((r) => {
      const [sub, tone] = this._nStatus(r), x = r.attrs;
      return this._nItem({ attr: `data-tab="${r.id}"`, color: r.color, name: esc(r.name), sub, tone, on: room === r,
        right: `<span class="nval"><b>${x.current_temperature != null ? `${fmt(x.current_temperature)}°` : "–"}</b><small>${x.monitor ? "" : t("Ziel {v}°", { v: fmt(x.effective_target ?? x.temperature) })}</small></span>` });
    }).join("");
    const secBtns = SETTINGS_SECTIONS.filter((x) => x.id !== "rooms").map((x) => {
      const [sub, tone] = this._nSection(x.id);
      return this._nItem({ attr: `data-section="${x.id}"`, icon: x.icon, name: t(x.id === "home" ? "Wohnung" : x.label), sub, tone, on: section.id === x.id });
    }).join("");
    const rail = !room && plain && this._allowedGroups.length > 1;
    const labels = { home: "Wohnung", learn: "Lernen", presence: "Anwesenheit", night: "Nacht", energy: "Energie & Tarife", weather: "Wetter", heating: "Heizsaison", reports: "Berichte", health: "Gesundheit", layout: "Darstellung", advanced: "Erweitert", notify: "Meldungen" };
    rkPaint(this, rkEnhanceSelects(`<style>${STYLES}${HISTORY_STYLES}${SETTINGS_STYLES}${ISSUE_STYLES}${NEU_STYLES}</style>
      <ha-card class="settings neu" style="--tone:${toneVar("off")}"><div style="--nchg:'${t("geändert")}'" class="nx ${lad ? "lad" : ""} ${wk ? "wk" : ""}" data-page="${page}" data-base="${start ? "start" : topics ? "topics" : "page"}">
        ${this._nHello()}
        <aside class="nside"><div class="nstick">
          <div class="nhead"><h1>${esc(this._config.title || t("Einstellungen"))}</h1><span class="nsm">${this._nMenu(null)}</span></div>
          ${homes.length > 1 && !this._config.home ? `<div class="nhomes">${homes.map((h) => `<button class="${h.entry_id === this._homeId() ? "on" : ""}" data-home="${h.entry_id}">${esc(h.name)}</button>`).join("")}</div>` : ""}
          <label class="nsearch"><ha-icon icon="mdi:magnify"></ha-icon><input id="rks" type="search" placeholder="${t("Suchen")}" aria-label="${t("Einstellungen durchsuchen")}" autocomplete="off" value="${esc(this._search || "")}"></label>
          <div class="nlist"><h2>${t("Räume")}</h2><nav class="nbox" aria-label="${t("Räume")}">${roomBtns || `<p class="nempty">${t("Noch kein Raum angelegt.")}</p>`}${this._admin ? `<button class="nitem nnew" data-onboard><ha-icon icon="mdi:plus"></ha-icon><span class="ntx"><b>${t("Raum hinzufügen")}</b></span></button>` : ""}</nav>
          <h2>${t("Für die ganze Wohnung")}</h2><nav class="nbox" aria-label="${t("Für die ganze Wohnung")}">${secBtns}</nav></div>
        </div></aside>
        <main class="nmain">
          <div class="nhead ntop"><button class="nback" ${room && this._roomTab !== ROOM_TAB_DEFAULT ? 'data-roomtab="overview"' : 'data-section="rooms"'} aria-label="${t("Zurück")}"><ha-icon icon="mdi:arrow-left"></ha-icon></button>
            <div class="nti"><h1><span class="nwide">${title}</span><span class="nnarrow">${room && !topics && plain ? tabName(cur) : title}</span></h1>${room ? `<p><span class="nnarrow">${topics ? "" : `${esc(room.name)}, `}</span>${temps} <em class="${stat[1]}">${stat[0]}</em></p>` : ""}</div>${this._nMenu(room)}</div>
          ${this._admin ? "" : `<div class="ndemo">${t("Nur Ansicht – Ändern erfordert Admin")}</div>`}
          ${room && !this._onboardOpen ? `<nav class="ntabs" aria-label="${esc(room.name)}">${tabs.map((x) => `<button class="${x.id === this._roomTab ? "on" : ""}" data-roomtab="${x.id}">${tabName(x)}</button>`).join("")}</nav>` : ""}
          ${topics ? `<nav class="nbox ntopics" aria-label="${esc(room.name)}">${tabs.filter((x) => x.id !== ROOM_TAB_DEFAULT).map((x) => { const [sub, tone] = this._nTopic(room, x.id); return this._nItem({ attr: `data-roomtab="${x.id}"`, icon: x.icon, name: tabName(x), sub, tone }); }).join("")}</nav>` : ""}
          ${rail ? `<div class="rail ntabs">${this._allowedGroups.map((g) => `<button class="railbtn" data-g="${g}">${t(labels[g] || g)}</button>`).join("")}</div>` : ""}
          ${extra}
          <div class="nosearch" style="display:none">${t("Kein Treffer – anderen Begriff versuchen")}</div>
          <div id="rkbody">${this._bodyHtml()}</div>
          <p class="nsaved">${t("Änderungen werden sofort gespeichert.")}</p>
        </main>
        ${this._admin ? `<input type="file" id="rkrestore" accept="application/json,.json" style="display:none">` : ""}
        ${this._copyRoom ? this._copyRoomHtml() : ""}${this._sheetHtml()}
        ${this._toast ? `<div class="toast">${esc(this._toast)}</div>` : ""}${this._timePop()}
      </div></ha-card>`, { admin: this._admin }), !!this._quiet);
    this._bind();
    this._nBind();
    this._restorePicks();
    this._reopenTime();
    this._filter();
    this._decFetch();
    const key = `${section.id}|${this._tab}|${this._roomTab}|${this._onboardOpen}`;
    if (this._nKey !== undefined && key !== this._nKey && !this._quiet) this._nTop();
    this._nKey = key;
  }

  // Neue Seite beginnt oben, nicht dort, wo die Liste zuletzt stand
  _nTop() {
    const nx = this.shadowRoot.querySelector(".nx");
    if (nx && nx.scrollIntoView && this.getBoundingClientRect().top < 0) this.scrollIntoView({ block: "start" });
  }

  _nBind() {
    const root = this.shadowRoot;
    const on = (sel, fn) => this._handlers.push({ type: "click", sel, make: (el) => () => fn(el) });
    on("[data-nlev]", (el) => { this._nlev = el.dataset.nlev; this._render(); });
    on("[data-nwin]", (el) => { this._nsel = Number(el.dataset.nwin); this._render(); });
    // neues Fenster gleich zum Bearbeiten auswählen (der eigentliche Handler lief schon)
    on("[data-nadd]", (el) => { this._nsel = Math.max(0, this._schedLen(el.dataset.schedadd) - 1); this._render(); });
    on(".npop button, .npop a", (el) => { const d = el.closest("details"); if (d) d.open = false; });
    on("[data-nhello]", (el) => { markHint(SEEN); el.closest(".khint").remove(); });
    const search = root.querySelector("#rks");
    if (search) rkBind(this, search, "input", () => {
      const nx = root.querySelector(".nx");
      const s = !!search.value.trim();
      nx.dataset.page = s ? "search" : nx.dataset.base;
      if (!s) this._render();
    });
    if (!this._nOut) {
      this._nOut = true;
      root.addEventListener("click", (ev) => root.querySelectorAll("details.nmenu[open]").forEach((d) => { if (!d.contains(ev.target)) d.open = false; }));
    }
  }

  _goto(target) {
    if (this._nWas && String(target || "").startsWith("roomtab:")) this._nKeepTab = true;
    super._goto(target);
  }
}
