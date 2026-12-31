// Einstellungen-Karte – Reiter „Allgemein“ (Wohnung, Anwesenheit, Heizsaison, Nacht, Benachrichtigungen, Berichte).
// Methoden der Klasse RaumklimaSettingsCard (angehängt in ../settings.js).
import { HISTORY_STYLES, ISSUE_STYLES, PRESENCE, RK_BUILDING, RK_VERSION, RK_CAL, RK_DEFAULT_PUSH, RK_HOMESENS, RK_KINDS, RK_LIGHT_SIGNALS, RK_MAIL_PROVIDERS, RK_MODES, RK_MOLD, RK_NIGHT, RK_PREHEAT, RK_QUIET, RK_SCHED_FALLBACK, RK_OFF, RK_PKIND, RK_WALL, RK_ROOM_TYPES, RK_SYNC, SEASON, SETTINGS_STYLES, STYLES, esc, fmt, loc, planText, rkBusy, rkHomeId, rkHub, rkIssueList, rkLater, rkLayout, rkLayoutApply, rkLayoutChanged, rkLayoutRemember, rkBugReportUrl, rkManualUrl, rkNeedsDashboard, rkPaint, rkPretty, rkRooms, rkRoomsOrdered, rkSchedSortKey, rkScrolling, rkTimeValue, rkWindowOpen, schedDayName, schedDaysLabel, setLang, t, toneVar } from "../../shared.js";
import { HELP } from "../../help.js";
import { RK_NUM } from "../../fields.js";
import { getLang } from "../../i18n.js";
import { RK_GROUP_META, RK_IMPLICIT, RK_LAYOUT_COLORS, RK_GROUP_ORDER, RK_FACADES, rkFacadeName, SETTINGS_SECTIONS, ROOM_SEARCH, ROOM_TABS, ROOM_TAB_DEFAULT, rkParseSearch, rkSearchMatch } from "./const.js";

export const GeneralMethods = {
  // Raumkacheln – gemeinsam für „Alle Räume“ und die Räume-Liste (Phase 1).
  _roomTiles(q = "") {
    const issues = ((this._cfg && this._cfg.hub && this._cfg.hub.state && this._cfg.hub.state.issues) || []);
    const needle = String(q || "").toLowerCase().trim();
    return this._orderedRooms().filter((r) => !needle
      || String(r.name || "").toLowerCase().includes(needle)
      || String((r.attrs.settings || {}).name || "").toLowerCase().includes(needle)
    ).map((r) => {
      const s = r.attrs.settings || {};
      const notif = (this._st(r.sib.notifications) || {}).state === "on";
      const wl = (this._st(r.sib.window_logic) || {}).state === "on";
      const roomIssues = issues.filter((i) => i.entry_id === s.entry_id && i.severity !== "info");
      const changed = (s.changed || []).length;
      const plan = r.attrs.plan_reason && r.attrs.plan_reason !== "normal" ? planText(r.attrs, false, true) : "";
      const flags = [
        roomIssues.length ? `<ha-icon icon="mdi:alert-circle" style="color:var(--rk-warn)" title="${t("{n} Warnungen", { n: roomIssues.length })}"></ha-icon>` : "",
        wl ? `<ha-icon icon="mdi:window-open-variant" title="${t("Fensterlogik an")}"></ha-icon>` : "",
        notif ? `<ha-icon icon="mdi:bell-outline" title="${t("Hinweise an")}"></ha-icon>` : "",
        r.attrs.humidity_limit != null ? `<ha-icon icon="mdi:water-percent" title="${fmt(r.attrs.humidity_limit, 0)} %"></ha-icon>` : "",
        changed ? `<span class="rchg" title="${t("{n} Einstellungen vom Standard abweichend", { n: changed })}">${changed}</span>` : "",
      ].join("");
      return `<button class="rtile" data-tab="${r.id}" style="--c:${r.color}">
        <span class="rtop"><span class="rname">${esc(r.name)}</span><span class="rtyp">${RK_ROOM_TYPES[s.room_type] || s.room_type || "–"}</span></span>
        <span class="rbig">${fmt(r.attrs.comfort_temperature)}<i>°</i></span>
        ${plan ? `<span class="rsub">${plan}</span>` : ""}
        <span class="rsub">${t("Absenkung")} ${fmt(s.setback_short)} / ${fmt(s.setback_long)} °C · ${t("Frost")} ${fmt(s.frost_temperature ?? 5)} °C</span>
        <span class="rsub">${t("Lüften ab {v} °C", { v: fmt(r.attrs.airing_min_temp) })}</span>
        <span class="rflags">${flags}</span></button>`;
    }).join("");
  },

  // ---------------------------------------------------------------- Allgemein
  _generalCtx() {
    const ch = this._cfg.choices || {};
    const st = this._cfg.hub.state || {};
    return {
      ch,
      st,
      H: "hub",
      hubIds: rkHub(this._hass),
      pres: PRESENCE[st.stage] || PRESENCE.home,
      seas: SEASON[st.decision] || SEASON.heating,
      residents: this._hubOpt("residents") || [],
      persons: st.persons || {},
    };
  },

  _timeField(key, val) {
    const hm = String(val || "").slice(0, 5);
    return `<button class="timebtn" data-timeopen="${key}" data-val="${hm}" ${this._admin ? "" : "disabled"}>${hm || "–:–"}</button>`;
  },

  _sectionBody(id, ctx) {
    switch (id) {
      case "rooms": return this._roomList();
      case "presence": return `${this._groupPresence(ctx)}${this._groupGuests()}${this._groupNight(ctx)}`;
      case "energy": return `${this._groupEnergy()}${this._groupWeather()}${this._groupHeating(ctx)}${this._groupReports(ctx)}`;
      case "notify": return `${this._groupRecipients(ctx)}${this._groupNotify(ctx)}`;
      case "display": return this._groupLayout();
      case "system": return `${this._groupHealth(ctx)}${this._groupDevices()}${this._groupBatteries()}${this._groupAdvanced()}`;
      default: return `${this._groupHomeWelcome(ctx)}${this._groupHomeApartment(ctx)}${this._groupLearn(ctx)}`;
    }
  },

  _general() {
    if (this._err) return `<div class="hint">${t("Einstellungen konnten nicht geladen werden: {e}", { e: esc(this._err) })}</div>`;
    if (!this._cfg) return `<div class="hint">${t("Lade Einstellungen …")}</div>`;
    if (!this._cfg.hub) return `<div class="hint">${t("„Raumklima Allgemein“ wird gerade eingerichtet – bitte die Seite gleich neu laden.")}</div>`;
    const ctx = this._generalCtx();
    const sec = this._nav2 ? (SETTINGS_SECTIONS.find((x) => x.id === this._section) || SETTINGS_SECTIONS[0]) : null;
    if (sec && sec.id === "rooms") return `<div class="groups">${this._sectionBody(sec.id, ctx)}</div>`;
    // „Nur geänderte“ (2.0.4b22): alle abweichenden Einstellungen aller Bereiche auf einer Seite
    const bar = `<div class="chgbar"><button class="chip2 onlychg ${this._onlyChanged ? "on" : ""}" data-onlychg style="--c:var(--rk-warn)" aria-pressed="${!!this._onlyChanged}"><i></i>${t("Nur geänderte")}</button></div>`;
    if (this._onlyChanged) {
      this._rowFilter = "hub";
      try {
        const all = SETTINGS_SECTIONS.filter((x) => x.id !== "rooms").map((x) => this._sectionBody(x.id, ctx)).join("");
        return `${bar}<div class="groups">${/class="row"/.test(all) ? all : `<div class="hint span">${t("Alle allgemeinen Einstellungen stehen auf Standard.")}</div>`}</div>`;
      } finally {
        this._rowFilter = null;
      }
    }
    if (sec) return `${bar}<div class="groups">${this._sectionBody(sec.id, ctx)}</div>`;
    // Klassische Ansicht: gewohnte Reihenfolge, aber ohne die redundante Raumtabelle.
    return `${bar}<div class="groups">${[
      this._groupHomeWelcome(ctx),
      this._groupHealth(ctx),
      this._groupDevices(),
      this._groupBatteries(),
      this._groupPresence(ctx),
      this._groupGuests(),
      this._groupHeating(ctx),
      this._groupRecipients(ctx),
      this._groupNotify(ctx),
      this._groupNight(ctx),
      this._groupReports(ctx),
      this._groupHomeApartment(ctx),
      this._groupLearn(ctx),
      this._groupLayout(),
    ].join("")}</div>`;
  },

  _roomSearchBlock(q) {
    const parsed = rkParseSearch(q, this._rooms || []);
    const needle = parsed.terms.join(" ");
    if (!needle) return "";
    const hit = ROOM_SEARCH.find((x) => x.terms.some((term) => parsed.terms.some((w) => w.includes(term) || term.includes(w))));
    if (!hit) return "";
    const rooms = this._orderedRooms()
      .filter((r) => !parsed.room || r.id === parsed.room.id)
      .filter((r) => !r.attrs.monitor || hit.tab !== "sources");
    if (!rooms.length) return "";
    return `<div class="grp roomhits" data-g="search-rooms"><div class="gh"><div class="ic"><ha-icon icon="mdi:door-open"></ha-icon></div><b>${t("Räume")}</b><span class="chip" style="--tone:var(--rk-air)">${t(hit.label)}</span></div><div class="rws"><div class="roomgrid">${rooms.map((r) => `<button class="rtile" data-goto="roomtab:${r.id}:${hit.tab}" style="--c:${r.color}"><span class="rtop"><span class="rname">${esc(r.name)}</span><span class="rtyp">${t(hit.label)}</span></span><span class="rsub">${t("öffnen")}</span></button>`).join("")}</div></div></div>`;
  },

  _tabLabel(tab) {
    const found = ROOM_TABS.find((x) => x.id === tab);
    return found ? t(found.label) : tab;
  },

  // Treffer in den Einstellungen anderer Räume – als „Auch in“-Leiste.
  // Bewusst ohne DOM-Zwang: fehlt querySelectorAll (Tests), bleibt die Liste leer.
  _roomSettingHits(q) {
    const parsed = rkParseSearch(q, this._rooms || []);
    if (!parsed.terms.length || typeof document === "undefined") return [];
    let box;
    try {
      box = document.createElement("div");
    } catch (e) {
      return [];
    }
    if (!box || typeof box.querySelectorAll !== "function") return [];
    const hits = [];
    for (const room of this._orderedRooms()) {
      if (room.id === this._tab) continue;
      if (parsed.room && room.id !== parsed.room.id) continue;
      box.innerHTML = this._room(room);
      const tabs = [...new Set([...box.querySelectorAll(".grp[data-room]")]
        .filter((el) => rkSearchMatch(el.textContent, parsed.terms))
        .map((el) => el.dataset.room || ROOM_TAB_DEFAULT))];
      for (const tab of tabs) hits.push({ room, tab });
    }
    return hits;
  },

  // Phase 5: globale Suche. Alle Bereichsgruppen werden einmal gezeichnet; _filter()
  // blendet die Treffer ein. Der aktuelle Raum bleibt dabei sichtbar, damit auch
  // Raumeinstellungen gefunden werden.
  _searchBody(q) {
    const ctx = this._generalCtx();
    const groups = SETTINGS_SECTIONS.filter((x) => x.id !== "rooms")
      .map((x) => this._sectionBody(x.id, ctx)).join("");
    const room = (this._rooms || []).find((r) => r.id === this._tab);
    const roomGroups = room ? this._room(room) : "";
    const parsed = rkParseSearch(q, this._rooms || []);
    // Nur ein Raumname (z. B. „Büro EG“): die Kachel dieses Raums. Raum + Begriff: direkt die Fundstellen.
    const nameHits = parsed.room ? (parsed.terms.length ? "" : this._roomTiles(parsed.room.name)) : this._roomTiles(q);
    const roomBlock = nameHits
      ? `<div class="grp roomhits" data-g="search-rooms"><div class="gh"><div class="ic"><ha-icon icon="mdi:door-open"></ha-icon></div><b>${t("Räume")}</b></div><div class="rws"><div class="roomgrid">${nameHits}</div></div></div>`
      : this._roomSearchBlock(q);
    const settingHits = this._roomSettingHits(q);
    const settingBlock = settingHits.length
      ? `<div class="grp roomhits" data-g="search-rooms"><div class="gh"><div class="ic"><ha-icon icon="mdi:map-search-outline"></ha-icon></div><b>${t("Auch in")}</b><span class="chip" style="--tone:var(--rk-air)">${settingHits.length}</span></div><div class="rws"><div class="roomgrid">${settingHits.map((h) => `<button class="rtile" data-goto="roomtab:${h.room.id}:${h.tab}" style="--c:${h.room.color}"><span class="rtop"><span class="rname">${esc(h.room.name)}</span><span class="rtyp">${esc(this._tabLabel(h.tab))}</span></span><span class="rsub">${t("öffnen")}</span></button>`).join("")}</div></div></div>`
      : "";
    return `<div class="groups searching">${roomGroups}${groups}${roomBlock}${settingBlock}</div>`;
  },

  _mailSetup(mailServices = []) {
    const o = (k) => this._mailForm && this._mailForm[k] !== undefined ? this._mailForm[k] : (this._hubOpt(k) ?? "");
    const cur = String(this._hubOpt("report_email") || "");
    const viaService = cur.startsWith("notify.");
    const active = cur === "raumklima";
    const ok = active && !!(this._hubOpt("mail_server") && this._hubOpt("mail_to"));
    const open = this._mailOpen ?? (active && !ok);
    const dis = this._admin ? "" : "disabled";
    const sec = o("mail_security") || "starttls";
    const auth = o("mail_auth") === "" ? true : o("mail_auth") !== false;
    const provs = Object.entries(RK_MAIL_PROVIDERS).map(([k, p]) => `<option value="${k}" ${p[0] === o("mail_server") ? "selected" : ""}>${esc(p[3])}</option>`).join("");
    const field = (key, label, type = "text", ph = "", hint = "") => `<label class="mf"><span>${t(label)}${hint ? `<small>${t(hint)}</small>` : ""}</span>
      <input class="inp" data-mail="${key}" type="${type}" value="${type === "password" ? "" : esc(String(o(key)))}" placeholder="${esc(ph)}" autocomplete="${type === "password" ? "new-password" : "off"}" ${dis}></label>`;
    return `<details class="mailbox" ${open ? "open" : ""} data-mailbox>
      <summary><ha-icon icon="mdi:email-outline"></ha-icon>${t("E-Mail einrichten")} ${viaService ? `<span class="ok">● ${t("über {s}", { s: esc(rkPretty(cur)) })}</span>` : ok ? `<span class="ok">● ${t("eingerichtet")}</span>` : `<span class="no">○ ${t("noch nicht eingerichtet")} – ${t("hier antippen")}</span>`}</summary>
      <div class="mailform">
        <label class="mf"><span>${t("Anbieter")}<small>${t("füllt Server, Port und Verschlüsselung aus")}</small></span>
          <div class="segs mailprov">${Object.entries(RK_MAIL_PROVIDERS).map(([k, p]) => `<button class="${p[0] === o("mail_server") ? "on" : ""}" data-mailprov="${k}" ${dis}>${esc(p[3])}</button>`).join("")}<button data-mailprov="other" ${dis}>${t("Anderer Anbieter")}</button></div></label>
        <label class="mf"><span>${t("Anmeldung am Server")}<small>${t("„ohne“ nur für Mailserver im eigenen Netz, die ohne Anmeldung annehmen (z. B. Spamfilter auf Port 25)")}</small></span><div class="segs">${[[true, t("mit Benutzer/Passwort")], [false, t("ohne")]].map(([v, l]) => `<button class="${v === auth ? "on" : ""}" data-mailauth="${v}" ${dis}>${l}</button>`).join("")}</div></label>
        ${auth ? field("mail_user", "Benutzer", "email", "name@gmx.de", "meist deine E-Mail-Adresse") : ""}
        ${auth ? field("mail_password", "Passwort", "password", this._hubOpt("mail_password_set") ? t("gespeichert – leer lassen zum Behalten") : "", "bei Gmail, iCloud, Outlook: App-Passwort") : ""}
        ${auth ? "" : field("mail_from", "Absender", "email", "raumklima@example.de", "nötig ohne Anmeldung – viele Server lehnen Mails ohne Absender ab")}
        ${field("mail_to", "Empfänger", "text", "ich@example.de, partner@example.de", "mehrere mit Komma")}
        <details class="adv"><summary>${t("Server-Einstellungen")}</summary>
          ${field("mail_server", "Server", "text", "smtp.example.de")}
          ${field("mail_port", "Port", "number", "587")}
          <label class="mf"><span>${t("Verschlüsselung")}</span><div class="segs">${["starttls", "ssl", "none"].map((v) => `<button class="${v === sec ? "on" : ""}" data-mailsec="${v}" ${dis}>${{ starttls: "STARTTLS", ssl: "SSL/TLS", none: t("keine") }[v]}</button>`).join("")}</div></label>
          ${auth ? field("mail_from", "Absender", "email", "", "leer = Benutzer") : ""}
        </details>
        <div class="mailact"><button class="btn" data-mailcheck ${dis}><ha-icon icon="mdi:shield-check-outline"></ha-icon>${t("Zugang prüfen")}</button><button class="btn primary" data-mailsave ${dis}><ha-icon icon="mdi:email-check-outline"></ha-icon>${t("Speichern & Test-Mail senden")}</button></div>
        ${this._mailSteps ? `<div class="msteps">${this._mailSteps.map((s) => `<div class="mstep ${s.ok ? "ok" : "bad"}"><b>${s.ok ? "✓" : "✕"}</b><span><b>${esc(t({ connect: "Server erreichbar", tls: "Verschlüsselung", login: "Anmeldung", recipients: "Empfänger" }[s.step] || s.step))}</b> – ${esc(s.msg)}</span></div>`).join("")}</div>` : ""}
        ${this._mailMsg ? `<div class="hint ${this._mailMsg[0]}">${esc(this._mailMsg[1])}</div>` : ""}
        ${mailServices.length || viaService ? `<label class="mf"><span>${t("Oder vorhandenen Mail-Dienst nutzen")}<small>${t("statt der Zugangsdaten oben")}</small></span>
          <select class="sel" data-sel="hub" data-key="report_email" ${dis}><option value="${active ? "raumklima" : ""}">${t("– nein, Zugangsdaten oben –")}</option>${[...new Set([...mailServices, ...(viaService ? [cur] : [])])].map((n) => `<option value="${esc(n)}" ${n === cur ? "selected" : ""}>${esc(rkPretty(n))}</option>`).join("")}</select></label>` : ""}
        <div class="hint">${t("Das Passwort wird nur in Home Assistant gespeichert und nie angezeigt. Tipp: Für Gmail unter myaccount.google.com → Sicherheit → App-Passwörter ein eigenes Passwort für Raumklima erstellen.")}</div>
      </div></details>`;
  },
};
