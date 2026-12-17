import { esc, fmt, RK_VERSION, rkIssueList, t, toneVar } from "../../../shared.js";

export const SystemSectionMethods = {
  _groupHealth(ctx) {
    const { st } = ctx;
    const issues = st.issues || [];
    const bad = issues.filter((i) => i.severity !== "info").length;
    const healthTone = issues.some((i) => i.severity === "alert") ? "cold" : bad ? "warn" : "ok";
    const healthExtra = `<span class="chip" style="--tone:${toneVar(healthTone)}">${bad ? t("{n} offen", { n: bad }) : "ok"}</span>`;
    return this._grp("health", "Gesundheit der Heizung", "mdi:heart-pulse", healthTone, rkIssueList(issues, true, this._config.strip_prefix) + `<div class="hint">${t("Prüft alle 10 Minuten: Batterien, Raum wird trotz offenem Ventil nicht warm, Fühler hängt, Funkaussetzer, Fensterkontakt still. Meldungen gehen an alle mit „🩺 Gesundheit“.")}</div>`, "span", healthExtra);
  },

  // Wartung (2.0.4b23): alle Thermostate aller Räume auf einen Blick
  _groupDevices() {
    const states = (this._hass && this._hass.states) || {};
    const now = Date.now();
    const lines = [];
    let offline = 0, weak = 0;
    for (const r of this._rooms || []) {
      const s = (r.attrs && r.attrs.settings) || {};
      if (!s.trv) continue;
      const devs = [{ id: s.trv, sync: r.attrs.sync }, ...(s.extra_trvs || []).map((x) => ({ id: x.entity_id, sync: x.sync }))];
      const bats = (s.battery_forecast || []).map((b) => ({ ...b, v: Number((states[b.entity_id] || {}).state) })).filter((b) => Number.isFinite(b.v));
      const low = bats.length ? bats.reduce((a, b) => (b.v < a.v ? b : a)) : null;
      devs.forEach((d, i) => {
        const st = states[d.id];
        const down = !st || ["unavailable", "unknown"].includes(st.state);
        const hrs = down && st && st.last_changed ? (now - Date.parse(st.last_changed)) / 3600000 : null;
        if (down) offline++;
        const name = (st && st.attributes && st.attributes.friendly_name) || d.id;
        const state = down
          ? `<span class="chip" style="--tone:var(--rk-cold)">${hrs != null ? t("offline seit {h} h", { h: fmt(hrs, hrs < 10 ? 1 : 0) }) : t("offline")}</span>`
          : d.sync === "failed" ? `<span class="chip" style="--tone:var(--rk-warn)">${t("reagiert nicht")}</span>`
          : d.sync === "pending" ? `<span class="chip" style="--tone:var(--rk-off)">${t("wartet")}</span>`
          : `<span class="chip" style="--tone:var(--rk-ok)">ok</span>`;
        let bat = "–";
        if (i === 0 && low) {
          if (low.v <= 25) weak++;
          const tone = low.v <= 15 ? "cold" : low.v <= 25 ? "warn" : "ok";
          bat = `<span style="color:${toneVar(tone)}">${fmt(low.v, 0)} %</span>${low.days_left != null ? ` <small>· ${t("ca. {d} Tage", { d: low.days_left })}</small>` : ""}`;
        }
        lines.push(`<div class="devrow">${i === 0 ? `<button class="linkbtn" data-tab="${r.id}">${esc(r.name)}</button>` : "<span></span>"}<span class="dn" title="${esc(d.id)}">${esc(name)}</span>${state}<span class="db">${bat}</span></div>`);
      });
    }
    if (!lines.length) return "";
    const tone = offline ? "cold" : weak ? "warn" : "ok";
    const extra = `<span class="chip" style="--tone:${toneVar(tone)}">${offline ? t("{n} offline", { n: offline }) : weak ? t("{n} Batterie schwach", { n: weak }) : "ok"}</span>`;
    const head = `<div class="devrow head"><span>${t("Raum")}</span><span>${t("Thermostat")}</span><span>${t("Zustand")}</span><span>${t("Batterie")}</span></div>`;
    return this._grp("devices", "Wartung: Thermostate", "mdi:wrench-outline", tone, `<div class="devtab">${head}${lines.join("")}</div>`, "span", extra);
  },

  _groupLayout() {
    return this._layoutGroup();
  },

  _groupAdvanced() {
    const c = this._cfg || {};
    const h = this._hass || {};
    const cfg = h.config || {};
    const rows = [
      this._row("Integration", this._v(esc(c.version || "–"), false), ""),
      this._row("Home Assistant", this._v(esc(cfg.version || "–"), false), ""),
      this._row("Python", this._v(esc(c.python || cfg.python_version || "–"), false), ""),
      this._row("Zeitzone", this._v(esc(cfg.time_zone || "–"), false), ""),
      this._row("Entitäten", this._v(String(Object.keys(h.states || {}).length), false), t("alle Entitäten in Home Assistant")),
      this._row("Räume", this._v(String((this._rooms || []).length), false), t("Raumklima-Räume")),
      this._row("Offene Hinweise", this._v(String(((c.hub && c.hub.state && c.hub.state.issues) || []).length), false), t("Gesundheit der Heizung")),
      this._row("Karte", this._v(RK_VERSION, false), t("Version der Karte im Browser")),
      this._row("Datenquelle", this._v("WebSocket", false), t("Live-Verbindung zur Integration")),
      this._row("Debug-Protokoll", this._optToggle("hub", "debug_log", this._hubOpt("debug_log") ?? true), t("DEBUG-Zeilen für die Diagnose mitschreiben; auf eMMC kann das Log groß werden")),
      this._row("Werkzeuge", `<div class="chips"><button class="btn" data-selftest style="--c:var(--rk-ok)"><ha-icon icon="mdi:clipboard-check-outline"></ha-icon>${t("Selbsttest")}</button><button class="btn" data-diag style="--c:var(--rk-eco)"><ha-icon icon="mdi:file-download-outline"></ha-icon>${t("Diagnose")}</button><button class="btn" data-bug style="--c:var(--rk-warn)"><ha-icon icon="mdi:bug-outline"></ha-icon>${t("Fehler melden")}</button></div>`, t("Selbsttest, Diagnose-Datei oder Fehlerbericht öffnen")),
    ];
    return this._grp("advanced", "System & Diagnose", "mdi:cog-outline", "off", rows.join(""), "span");
  },
};
