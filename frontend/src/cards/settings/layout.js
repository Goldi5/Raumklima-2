// Einstellungen-Karte – Darstellung: Reihenfolge und Farben der Räume.
// Methoden der Klasse RaumklimaSettingsCard (angehängt in ../settings.js).
import { HISTORY_STYLES, ISSUE_STYLES, PRESENCE, RK_BUILDING, RK_VERSION, RK_CAL, RK_DEFAULT_PUSH, RK_HOMESENS, RK_KINDS, RK_LIGHT_SIGNALS, RK_MAIL_PROVIDERS, RK_MODES, RK_MOLD, RK_NIGHT, RK_PREHEAT, RK_QUIET, RK_SCHED_FALLBACK, RK_OFF, RK_PKIND, RK_WALL, RK_ROOM_TYPES, RK_SYNC, SEASON, SETTINGS_STYLES, STYLES, esc, fmt, loc, planText, rkBusy, rkHomeId, rkHub, rkIssueList, rkLater, rkLayout, rkLayoutApply, rkLayoutChanged, rkLayoutRemember, rkBugReportUrl, rkManualUrl, rkNeedsDashboard, rkPaint, rkPretty, rkRooms, rkRoomsOrdered, rkSchedSortKey, rkScrolling, rkTimeValue, rkWindowOpen, schedDayName, schedDaysLabel, setLang, t, toneVar } from "../../shared.js";
import { HELP } from "../../help.js";
import { RK_NUM } from "../../fields.js";
import { getLang } from "../../i18n.js";
import { RK_GROUP_META, RK_IMPLICIT, RK_LAYOUT_COLORS, RK_GROUP_ORDER, RK_FACADES, rkFacadeName } from "./const.js";

export const LayoutMethods = {
  // ---------------------------------------------------------------- Darstellung (A3)
  _loadLayout() {
    const home = this._homeId();
    const run = (this._layoutRun = (this._layoutRun || 0) + 1);
    rkLayout(this._hass, home)
      .then((L) => {
        if (run !== this._layoutRun) return; // inzwischen andere Wohnung gewählt
        if (JSON.stringify(L) === JSON.stringify(this._layout || {})) return;
        this._layout = L;
        this._sig = null;
        this._render();
      })
      .catch(() => {});
  },

  _layoutSave() {
    const home = this._homeId();
    const L = this._layout || { order: [], hidden: [], size: {}, color: {} };
    rkLayoutRemember(L, home);
    this._hass
      .callWS({ type: "raumklima/layout/save", home, layout: L })
      .then(() => {
        rkLayoutChanged(home);
        this._flash(t("Gespeichert"));
      })
      .catch((e) => this._flash(t("Fehler: {e}", { e: e.message || e })));
  }

  /** Räume in der gepflegten Reihenfolge – „aus" blendet hier bewusst nichts aus. */,

  _orderedRooms() {
    return rkRoomsOrdered(this._rooms || [], this._layout);
  },

  _layoutList() {
    const L = this._layout || { order: [], hidden: [], size: {}, color: {} };
    return rkLayoutApply(this._rooms || [], L);
  },

  _layoutGroup() {
    if (!this._layout) {
      return this._grp("layout", "Darstellung", "mdi:view-dashboard-outline", "air", this._row("Reihenfolge", this._v("lädt …", true)));
    }
    const L = this._layout;
    const list = this._layoutList();
    const rows = list.map((r, i) => {
      const size = (L.size || {})[r.id] || "big";
      const col = (L.color || {})[r.id] || "";
      const arrow = (dir, glyph, on) =>
        `<button class="mini" data-lmove="${r.id}" data-dir="${dir}" ${on ? "" : "disabled"} aria-label="${dir < 0 ? t("nach oben") : t("nach unten")}">${glyph}</button>`;
      const sizes = [["big", t("große Karte")], ["medium", t("mittlere Karte")], ["tile", t("Kachel")], ["off", t("aus")]]
        .map(([k, lab]) => `<button class="chip2 ${size === k ? "" : "off"}" data-lsize="${r.id}" data-v="${k}">${lab}</button>`)
        .join("");
      const dots = RK_LAYOUT_COLORS.map(
        (c) => `<button class="dotbtn ${col === c ? "on" : ""}" style="--c:${c}" data-lcolor="${r.id}" data-v="${c}" aria-label="${c}" title="${c}"></button>`,
      ).join("");
      return `<div class="lrow">
        <div class="ltop"><span class="lname">${arrow(-1, "▲", i > 0)}${arrow(1, "▼", i < list.length - 1)}<b>${esc(r.name)}</b></span><div class="chips">${sizes}</div></div>
        <div class="lbot"><span class="llab">${t("Farbe")}</span><div class="dots">${dots}</div></div>
        <label class="lbot"><span class="llab">${t("Kurzname")}</span><input class="inp lshort" type="text" maxlength="24" data-lshort="${r.id}" value="${esc((L.short || {})[r.id] || "")}" placeholder="${esc(r.name)}" ${this._admin ? "" : "disabled"}></label>
      </div>`;
    }).join("");
    const foot = `<div class="hint">${t("Reihenfolge gilt im generierten Dashboard und in der Übersicht; „große Karte“ zeigt die volle Raumseite, „mittlere Karte“ die kompakte Raumkarte, „Kachel“ nur die Übersicht, „aus“ versteckt den Raum ganz. Farbe färbt Rand und Akzente der Karte.")} ${t("Ein Kurzname steht nur auf den Kacheln der Übersicht, etwa „Arbeitsz.“ statt „Arbeitszimmer“. Leer bleibt der volle Name.")}</div>
      <div class="addrow"><button class="btn" data-lsave style="--c:var(--rk-heat)"><ha-icon icon="mdi:content-save-outline"></ha-icon>${t("Speichern")}</button></div>`;
    const look = this._row(t("Dunkler Look"), this._segs("hub", "look_dark", { auto: t("Automatisch"), on: t("Immer dunkel"), off: t("Immer hell") }, this._hubOpt("look_dark") || "auto"), t("gilt für alle Räume und Karten dieser Wohnung"));
    const battery = this._row(t("Batterie in den Karten"), this._segs("hub", "show_battery", { low: t("nur wenn schwach"), always: t("immer") }, this._hubOpt("show_battery") || "low"), t("Zeigt den Stand der schwächsten Batterie im Raum. Fährst du mit der Maus darüber, steht dort das Gerät."));
    const columns = this._row(t("Kacheln nebeneinander"),
      `<div class="segs">${[0, 1, 2, 3, 4, 5, 6].map((n) => `<button class="${(L.columns || 0) === n ? "on" : ""}" data-lcolumns="${n}">${n || t("Auto")}</button>`).join("")}</div>`,
      t("gilt für die Übersicht. „Auto“ zeigt am Handy meist zwei, auf breiten Bildschirmen mehr. Reicht der Platz für deine Zahl nicht, sind es weniger."));
    const mode = L.short_mode || "fit";
    const shorts = this._row(t("Kurznamen zeigen"),
      `<div class="segs">${[["fit", t("wenn es eng ist")], ["always", t("immer")], ["off", t("aus")]].map(([v, l]) => `<button class="${mode === v ? "on" : ""}" data-lshortmode="${v}">${l}</button>`).join("")}</div>`,
      t("Den Kurznamen trägst du unten bei jedem Raum ein. „Wenn es eng ist“ nimmt ihn nur, wenn der volle Name nicht in eine Zeile passt."));
    // Beta (#80): neue Anordnung nach Stockwerken erst ausprobieren, Bestand bleibt unverändert
    const floors = this._row(t("Neue Übersicht testen (Beta)"),
      `<div class="segs">${[[false, t("aus")], [true, t("nach Stockwerk gruppieren")]].map(([v, l]) => `<button class="${!!L.beta_floors === v ? "on" : ""}" data-lfloors="${v}">${l}</button>`).join("")}</div>`,
      t("ordnet Übersicht und Raumkarten nach den Stockwerken aus Home Assistant (Einstellungen → Bereiche → Stockwerke) – Räume ohne Stockwerk stehen unter „Weitere Räume“. Ausschalten stellt die bisherige Ansicht wieder her."));
    // Beta (#101): Einstellungen, Bericht, Protokoll und Energie als Panel-Ansicht (volle Breite)
    const panel = this._row(t("Volle Breite testen (Beta)"),
      `<div class="segs">${[[false, t("aus")], [true, t("volle Breite")]].map(([v, l]) => `<button class="${!!L.beta_panel === v ? "on" : ""}" data-lpanel="${v}">${l}</button>`).join("")}</div>`,
      t("Einstellungen, Bericht, Protokoll und Energie nutzen die ganze Bildschirmbreite – hilft auf Klapp-Handys und Tablets im Hochformat, wo Home Assistant sonst nur eine schmale Spalte zeigt. Gilt im generierten Dashboard nach dem Neuladen der Seite; ausschalten stellt die bisherige Ansicht wieder her."));
    return this._grp("layout", "Kacheln und Karten", "mdi:view-dashboard-outline", "air", columns + shorts + battery + look)
      + this._grp("layout", "Räume anordnen", "mdi:sort", "air", rows + foot)
      + this._grp("layout", "Zum Ausprobieren (Beta)", "mdi:flask-outline", "off", floors + panel);
  },
};
