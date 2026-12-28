// Einstellungen-Karte – Reiter eines Raums (Temperatur, Fenster, Lüften, Geräte, Heizquellen, Präsenz, Licht).
// Methoden der Klasse RaumklimaSettingsCard (angehängt in ../settings.js).
import { HISTORY_STYLES, ISSUE_STYLES, PRESENCE, RK_BUILDING, RK_VERSION, RK_CAL, RK_DEFAULT_PUSH, RK_HOMESENS, RK_KINDS, RK_LIGHT_SIGNALS, RK_MAIL_PROVIDERS, RK_MODES, RK_MOLD, RK_NIGHT, RK_PREHEAT, RK_QUIET, RK_SCHED_FALLBACK, RK_OFF, RK_PKIND, RK_WALL, RK_ROOM_TYPES, RK_SYNC, SEASON, SETTINGS_STYLES, STYLES, esc, fmt, loc, planText, rkBusy, rkHomeId, rkHub, rkIssueList, rkLater, rkLayout, rkLayoutApply, rkLayoutChanged, rkLayoutRemember, rkBugReportUrl, rkManualUrl, rkNeedsDashboard, rkPaint, rkPretty, rkRooms, rkRoomsOrdered, rkSchedSortKey, rkScrolling, rkTimeValue, rkWindowOpen, schedDayName, schedDaysLabel, setLang, t, toneVar } from "../../shared.js";
import { HELP } from "../../help.js";
import { rkRelevantPersons, rkSensorReading } from "../../util.js";
import { RK_NUM } from "../../fields.js";
import { getLang } from "../../i18n.js";
import { RK_GROUP_META, RK_IMPLICIT, RK_LAYOUT_COLORS, RK_GROUP_ORDER, RK_FACADES, RK_SHADE, RK_VALVE, rkFacadeName, ROOM_TABS, ROOM_TAB_DEFAULT } from "./const.js";
import { RoomOverviewMethods } from "./room/overview.js";

export const RoomMethods = {
  // Gruppen einer Raum-Unterseite zuordnen, ohne die gewachsenen Gruppen-Bausteine
  // doppelt zu pflegen. _filter() blendet anschließend alles außer der aktiven Seite aus.
  _roomSub(tab, html) {
    if (this._rowFilter) return String(html || ""); // „nur geänderte“: alle Unterseiten zusammen
    return String(html || "").replace('<div class="grp ', `<div data-room="${tab}" class="grp `);
  },

  // „Nur geänderte“ (2.0.4b20): zeigt alle vom Standard abweichenden Einstellungen des Raums auf
  // einer Seite, jede mit Zurücksetzen-Knopf.
  _room(r) {
    const id = ((r.attrs && r.attrs.settings) || {}).entry_id;
    this._rowFilter = this._onlyChanged ? `room:${id}` : null;
    try {
      const html = this._roomBody(r);
      if (this._rowFilter && !/class="row"/.test(html.split('<div class="groups">').slice(1).join(""))) {
        return html.replace('<div class="groups">', `<div class="groups"><div class="hint span">${t("Alle Einstellungen dieses Raums stehen auf Standard.")}</div>`);
      }
      return html;
    } finally {
      this._rowFilter = null;
    }
  },

  _roomBody(r) {
    const a = r.attrs, s = a.settings || {}, sib = r.sib;
    // Überwachungsraum: kein Thermostat, also nichts anzeigen, was einen Sollwert regelt.
    const mon = a.monitor === true;
    const cfgRoom = this._cfgRoom(r);
    const id = s.entry_id;
    const scope = `room:${id}`;
    const sync = RK_SYNC[a.sync] || ["–", "off"];
    const contacts = (a.window_entities || []).map((w) => { const st = this._st(w); const open = !!(st && rkWindowOpen(this._hass, w)); return `<span class="chip2" style="--c:${open ? "var(--rk-air)" : "var(--rk-off)"}"><i></i>${esc(this._name(w).replace(/^.*?(fenster|window)/i, (m, x) => x))} · ${open ? t("offen") : t("zu")}</span>`; }).join("") || `<span class="v mute">${t("keine")}</span>`;
    const comfort = this._roomOpt(r, "comfort_temperature") ?? a.comfort_temperature;
    const roomType = this._roomOpt(r, "room_type") ?? s.room_type;
    const sbShort = this._roomOpt(r, "setback_short") ?? s.setback_short;
    const sbLong = this._roomOpt(r, "setback_long") ?? s.setback_long;
    const frost = this._roomOpt(r, "frost_temperature") ?? s.frost_temperature ?? 5;
    const co2 = this._roomOpt(r, "co2_limit") ?? 1000;
    const notifyCap = this._roomOpt(r, "notify_cap") ?? 3;
    const trvInterval = this._roomOpt(r, "trv_interval") ?? s.trv_interval ?? 0;
    // Hilfetexte je Modus – mit dem Vergleich, wann man welchen nimmt (#71)
    const calHelp = {
      offset: t("Raumklima schreibt die Abweichung zwischen Raumfühler und Thermostat als Korrekturwert ins Gerät – nur bei Geräten mit Kalibrier-Entität. Regelt am genauesten, der Sollwert bleibt unverändert"),
      target: t("Raumklima verschiebt den Sollwert am Thermostat um die Abweichung zwischen Raumfühler und Thermostat-Fühler – für Geräte ohne Korrekturwert (z. B. FRITZ!DECT). Regelt genau, das Ventil bewegt sich dafür öfter. Einen Korrekturwert am Gerät selbst auf 0 lassen"),
      none: t("Raumklima schreibt den Sollwert 1:1 – richtig ohne Raumfühler oder wenn Thermostat und Raumfühler sauber übereinstimmen. Mit Raumfühler am Heizkörper-Thermostat meist zu kalt, weil das Thermostat am warmen Heizkörper misst"),
      hysteresis: t("Raumklima öffnet das Ventil ganz unter Ziel − ½ Hysterese und schließt es ganz über Ziel + ½ – nach dem Raumfühler, nicht nach dem Thermostat. Wählen, wenn ein Thermostat trotz Ausgleich zu früh schließt oder dauernd nachregelt: weniger Ventilbewegungen und Batterie, dafür etwas mehr Schwankung. Braucht einen Raumfühler"),
    };
    const wOpen = this._roomOpt(r, "window_open_delay") ?? s.window_open_delay;
    const wClose = this._roomOpt(r, "window_close_delay") ?? s.window_close_delay;
    const nightMode = this._roomOpt(r, "night_airing") ?? s.night_airing ?? "auto";
    const cooling = this._roomOpt(r, "cooling") ?? s.cooling ?? false;
    const coolSet = this._roomOpt(r, "cool_setpoint") ?? s.cool_setpoint ?? 26;
    const acCount = (a.ac_sources || []).length;
    const moldMode = this._roomOpt(r, "mold_mode") ?? s.mold_mode ?? "strict";
    const deh = this._roomOpt(r, "dehumidifier_entity") ?? s.dehumidifier_entity ?? "";
    const dehChoices = (this._cfg && this._cfg.choices && this._cfg.choices.dehumidifier) || [];
    const ventLimit = a.humidity_limit ?? (sib.humidity_limit ? this._st(sib.humidity_limit)?.state : null);
    const dehOn = this._roomOpt(r, "dehumidifier_on") ?? s.dehumidifier_on ?? ventLimit ?? null;
    const dehOff = this._roomOpt(r, "dehumidifier_off") ?? s.dehumidifier_off ?? (dehOn != null ? Math.max(0, Number(dehOn) - 5) : null);
    const dehDelay = this._roomOpt(r, "dehumidifier_delay") ?? s.dehumidifier_delay ?? 0;
    const dehPower = this._roomOpt(r, "dehumidifier_power") ?? s.dehumidifier_power ?? "";
    const dehEnergy = this._roomOpt(r, "dehumidifier_energy") ?? s.dehumidifier_energy ?? "";
    const dehPowerChoices = (this._cfg && this._cfg.choices && this._cfg.choices.dehumidifier_power) || [];
    const dehEnergyChoices = (this._cfg && this._cfg.choices && this._cfg.choices.dehumidifier_energy) || [];
    const dehPrice = this._cfg && this._cfg.hub && this._cfg.hub.options ? this._cfg.hub.options.electric_price : null;
    const dehCost = dehPrice != null && a.dehumidifier_energy != null ? a.dehumidifier_energy * Number(dehPrice) : null;
        const virtMode = this._roomOpt(r, "virtual_window") ?? s.virtual_window ?? "auto";
    const editable = this._admin && cfgRoom;
    const push = Object.keys((this._cfg && this._cfg.hub && this._cfg.hub.options.recipients) || {});
    const plan = a.plan_reason && a.plan_reason !== "normal" ? planText(a, false) : null;
    const rIssues = ((this._cfg && this._cfg.hub && this._cfg.hub.state && this._cfg.hub.state.issues) || []).filter((i) => i.entry_id === id);
    const sub = (tab, html) => this._roomSub(tab, html);
    const tabBar = this._nav2 ? `<div class="tabs roomsub">${ROOM_TABS.map((x) => `<button class="tab ${x.id === (this._roomTab || ROOM_TAB_DEFAULT) ? "on" : ""}" data-roomtab="${x.id}"><ha-icon icon="${x.icon}"></ha-icon>${t(x.label)}</button>`).join("")}</div>` : "";
    const home = a.home_name || ((this._cfg && this._cfg.homes) || []).find((h) => h.entry_id === a.home)?.name || "";
    const roomHead = `<div class="roomhead" style="--c:${r.color || "var(--rk-heat)"}"><span class="dot"></span><div><small>${t("Raum")}</small><b>${esc(r.name)}</b></div>${home ? `<span class="rhome">${esc(home)}</span>` : ""}${mon ? "" : `<button class="chip2 onlychg ${this._onlyChanged ? "on" : ""}" data-onlychg style="--c:var(--rk-warn)" aria-pressed="${!!this._onlyChanged}"><i></i>${t("Nur geänderte")}</button>`}</div>`;
    return `${roomHead}${tabBar}<div class="groups">
      ${sub("overview", rIssues.length ? this._grp("heating", "Gesundheit", "mdi:heart-pulse", rIssues.some((i) => i.severity === "alert") ? "cold" : "warn", rkIssueList(rIssues, false), "span") : "")}
      ${sub("overview", this._roomOverviewGroup(r))}
      ${sub("overview", a.monitor ? this._grp("room", "Überwachung", "mdi:eye-outline", "eco", [
        this._row("Kein Thermostat", this._v("nur Messen und Hinweise", true), "Temperatur, Feuchte, CO₂ und Lüftungshinweise – ohne Heizungsregelung. Ein Thermostat lässt sich später in der Integration nachtragen."),
      ].join(""), "span") : "")}
      ${sub("control", a.monitor ? "" : this._grp("room", "Temperatur", "mdi:thermometer", "heat", [
        plan ? `<div class="status"><span class="chip" style="--tone:var(--rk-eco)"><ha-icon icon="mdi:information-outline"></ha-icon>${plan}</span></div>` : "",
        this._row("Wunschtemperatur", editable ? this._num(scope, "comfort_temperature", comfort) : this._v(`${fmt(comfort)} °C`), "beim Einschalten und als Grundwert", this._srcBadge(r, "comfort_temperature")),
        this._row("Raumtyp", editable ? this._select(scope, "room_type", Object.entries(RK_ROOM_TYPES).map(([k, v]) => ({ id: k, name: v })), roomType) : this._v(RK_ROOM_TYPES[roomType] || "–"),
          t("jederzeit änderbar – Standardwerte des neuen Typs werden übernommen, eigene Werte bleiben")),
        this._row("Gespeicherte Werte", `<div class="chips"><span class="chip2">CO₂ ${fmt(co2, 0)} ppm</span><span class="chip2">${notifyCap === 0 ? t("unbegrenzt") : t("{n} je Tag", { n: notifyCap })}</span><span class="chip2">${trvInterval === 0 ? t("automatisch") : t("{n} min", { n: trvInterval })}</span></div>`, "CO₂-Grenze · Hinweise pro Tag · Meldetakt des Thermostats"),
        ((this._cfg && this._cfg.homes) || []).length > 1 ? this._row("Wohnung", editable ? this._select(scope, "home", this._cfg.homes.map((h) => ({ id: h.entry_id, name: h.name })), a.home || "") : this._v(esc(a.home_name || "–")), "Raum gehört zu dieser Wohnung (Bewohner, Zone, Empfänger)") : "",
        this._row("Absenkung „kurz weg“", editable ? this._num(scope, "setback_short", sbShort) : this._v(`${fmt(sbShort)} °C`), "wenn alle weg sind", this._srcBadge(r, "setback_short")),
        this._row("Absenkung „länger weg“", editable ? this._num(scope, "setback_long", sbLong) : this._v(`${fmt(sbLong)} °C`), "ab 24 h oder Urlaub – Schimmelschutz hält feuchte Räume wärmer", this._srcBadge(r, "setback_long")),
        this._row("Frostschutz", editable ? this._num(scope, "frost_temperature", frost) : this._v(`${fmt(frost)} °C`), "unter diesem Wert heizt der Raum immer – wie am Gerät", this._srcBadge(r, "frost_temperature")),
        this._row("Aufheizen", this._v(s.heatup && s.heatup.minutes_2k != null ? t("~{m} min für +2 °C", { m: s.heatup.minutes_2k }) : t("lernt noch ({n}/3)", { n: (s.heatup && s.heatup.episodes) || 0 }), !(s.heatup && s.heatup.minutes_2k != null)),
          s.heatup && s.heatup.rate ? t("{r} °C/h bei aktuellem Wetter · aus {n} Aufheizvorgängen · steuert, wann vorgeheizt wird", { r: fmt(s.heatup.rate, 1), n: s.heatup.episodes }) : "danach heizt die Wohnung rechtzeitig vor, bevor jemand ankommt"),
        this._more("temp-more", "Weitere Einstellungen", [
        (() => {
          const pm = this._roomOpt(r, "preheat_mode") ?? "auto";
          const rows = [this._row("Vorheizen", editable ? this._segs(scope, "preheat_mode", RK_PREHEAT, pm) : this._v(RK_PREHEAT[pm] || "–"),
            pm === "off" ? t("heizt erst zum Beginn des Zeitfensters – der Raum ist dann noch kalt") : pm === "auto" ? t("startet so früh, wie die gelernte Aufheizzeit es verlangt") : pm === "clock" ? t("startet nicht vor der eingestellten Uhrzeit – zum Beginn evtl. noch nicht ganz warm") : t("startet höchstens so viele Minuten vor dem Zeitfenster"), this._srcBadge(r, "preheat_mode"))];
          if (pm === "clock") {
            const cur = this._roomOpt(r, "preheat_not_before") ?? "05:00";
            const items = Array.from({ length: 24 }, (_x, h) => ({ id: `${String(h).padStart(2, "0")}:00`, name: t("ab {h}:00", { h }) }));
            rows.push(this._row("… nicht vor", editable ? this._select(scope, "preheat_not_before", items, cur) : this._v(cur)));
          }
          if (pm === "lead") {
            const lead = this._roomOpt(r, "preheat_lead_min") ?? 90;
            rows.push(this._row("… höchstens", editable ? this._num(scope, "preheat_lead_min", lead) : this._v(`${lead} min`), t("so viele Minuten vor dem Zeitfenster")));
          }
          return rows.join("");
        })(),
        (() => {
          const qm = this._roomOpt(r, "quiet_mode") ?? "auto";
          return this._row("Nachtabsenkung", editable ? this._segs(scope, "quiet_mode", RK_QUIET, qm) : this._v(RK_QUIET[qm] || "–"),
            qm === "off" ? t("wird nachts nicht abgesenkt") : qm === "on" ? t("wird abgesenkt, sobald Ruhezeit ist oder der Schalter „Nachtruhe“ an ist") : t("wie bisher: nur Schlafzimmer und selten genutzte Räume"), this._srcBadge(r, "quiet_mode"));
        })(),
        this._row("Sonnenseite", editable ? this._optToggle(scope, "solar_gain", !!(this._roomOpt(r, "solar_gain") ?? s.solar_gain)) : this._v(s.solar_gain ? "ja" : "nein"),
          a.plan_reason === "solar" ? "gerade: Sonne erwartet – 1 °C weniger" : t("bei Sonne 1 °C weniger heizen – die Sonne wärmt mit"), this._srcBadge(r, "solar_gain")),
        acCount ? this._row("Kühlen", editable ? this._optToggle(scope, "cooling", cooling) : this._v(cooling ? t("ja") : t("nein")),
          t("Klimaanlage kühlt, wenn der Raum über der Kühlgrenze liegt"), this._srcBadge(r, "cooling"))
          : this._row("Kühlen", this._v(t("keine Klimaanlage"), true),
            t("Klimaanlage im Reiter „Heizquellen“ mit „Quelle hinzufügen“ eintragen – dann kann der Raum kühlen und mit der Klimaanlage heizen")),
        acCount && cooling ? this._row("Kühlgrenze", editable ? this._num(scope, "cool_setpoint", coolSet) : this._v(`${fmt(coolSet)} °C`),
          t("oberhalb dieser Temperatur kühlt die Klimaanlage"), this._srcBadge(r, "cool_setpoint")) : "",
        acCount && cooling ? this._row("Mindestlaufzeit", editable ? this._num(scope, "ac_min_on", this._roomOpt(r, "ac_min_on") ?? s.ac_min_on ?? 10) : this._v(`${this._roomOpt(r, "ac_min_on") ?? s.ac_min_on ?? 10} min`),
          t("so lange bleibt die Klimaanlage mindestens an – gegen Takten"), this._srcBadge(r, "ac_min_on")) : "",
        acCount && cooling ? this._row("Mindestpause", editable ? this._num(scope, "ac_min_off", this._roomOpt(r, "ac_min_off") ?? s.ac_min_off ?? 10) : this._v(`${this._roomOpt(r, "ac_min_off") ?? s.ac_min_off ?? 10} min`),
          t("so lange bleibt sie nach dem Ausgehen mindestens aus"), this._srcBadge(r, "ac_min_off")) : "",
        acCount ? this._row("Klimaanlage zum Heizen", editable ? this._optToggle(scope, "ac_heat", !!(this._roomOpt(r, "ac_heat") ?? s.ac_heat)) : this._v((this._roomOpt(r, "ac_heat") ?? s.ac_heat) ? t("ja") : t("nein")),
          s.ac_heat_active ? t("gerade aktiv – günstiger als Gas") : t("nutzt die Klimaanlage nur, wenn COP und Gaspreis günstiger sind"), this._srcBadge(r, "ac_heat")) : "",
        (() => {
          const fac = this._roomOpt(r, "solar_facade") ?? s.solar_facade ?? "";
          return this._row("Sonne kommt aus",
            editable ? this._select(scope, "solar_facade", RK_FACADES(), fac) : this._v(rkFacadeName(fac)),
            t("Richtung, in die die Fenster dieses Raums zeigen – vereinfacht, freie Sicht vorausgesetzt. Haus, Baum, Balkon oder ein tiefes Gewände davor zählt nicht mit; dann lieber leer lassen (nur Vorhersage). Bei zwei Fensterseiten: die mit der größeren Glasfläche."), this._srcBadge(r, "solar_facade"),
          );
        })(),
        (() => {
          const ch = (this._cfg && this._cfg.choices) || {};
          const groups = [
            // #103: nur die Bewohner der Wohnung (bereits gewählte bleiben sichtbar)
            [t("Personen"), rkRelevantPersons(ch.persons || [], this._hubOpt("residents") || [], this._roomOpt(r, "room_persons") ?? s.room_persons ?? [])],
            [t("Schalter"), ch.room_switches || []],
          ].filter(([, items]) => items.length);
          if (!groups.some(([, items]) => items.length)) return "";
          const all = groups.flatMap(([, items]) => items);
          const cur = this._roomOpt(r, "room_persons") ?? s.room_persons ?? [];
          const selected = cur.map((pid) => {
            const p = all.find((x) => x.id === pid);
            return `<span class="chip2" style="--c:var(--rk-ok)"><i></i>${esc(p ? p.name : pid)}${editable ? `<button class="mini x" data-roomperson="${esc(pid)}" data-entry="${esc(id)}" title="${esc(t("entfernen"))}" aria-label="${esc(t("entfernen"))}">✕</button>` : ""}</span>`;
          }).join("");
          const rest = all.filter((p) => !cur.includes(p.id));
          const options = groups.map(([label, items]) => {
            const free = items.filter((p) => !cur.includes(p.id));
            return free.length ? `<optgroup label="${esc(label)}">${free.map((p) => `<option value="${esc(p.id)}">${esc(p.name)}</option>`).join("")}</optgroup>` : "";
          }).join("");
          const add = editable && rest.length
            ? `<select class="sel" data-roompersonadd="${esc(id)}" aria-label="${esc(t("Person oder Schalter hinzufügen …"))}"><option value="">${esc(t("Person oder Schalter hinzufügen …"))}</option>${options}</select>`
            : "";
          return this._row("Gilt für Personen",
            `<div class="chips">${selected}${add}</div>`,
            cur.length ? t("nur wenn eine dieser Personen zu Hause ist oder ein gewählter Schalter an – sonst wird der Raum abgesenkt") : t("keine Auswahl = der Raum gilt allen Bewohnern; auch Schalter (z. B. Gast) und Präsenz-Sensoren wählbar"), this._srcBadge(r, "room_persons"));
        })(),
        ].join(""), r, ["preheat_mode", "quiet_mode", "solar_gain", "solar_facade", "room_persons"]),
      ].join("")))}
      ${sub("control", mon ? "" : this._floorGroup(r))}
      ${sub("schedule", mon ? "" : this._scheduleGroup(r, id, editable))}
      ${sub("windows", this._grp("air", "Lüften & Feuchte", "mdi:water-percent", "air", [
        sib.humidity_limit ? this._row("Feuchtegrenze", this._numStepper(sib.humidity_limit, " %", 0), "ab hier: „Bitte lüften“") : this._row("Feuchtefühler", this._v("keiner", true)),
        this._row("Entfeuchter",
          editable ? this._select(scope, "dehumidifier_entity", dehChoices, deh, "– keiner –") : this._v(a.dehumidifier_entity ? esc(this._name(a.dehumidifier_entity)) : "keiner", !a.dehumidifier_entity),
          a.dehumidifier_active
            ? t("läuft gerade")
            : a.dehumidifier_entity && a.dehumidifier_state === "unavailable"
              ? t("nicht erreichbar")
              : a.dehumidifier_maxed
                ? t("läuft zu lange ohne Besserung – Heizung schützt weiter")
                : t("schaltet nach den eigenen Schwellen – nicht bei offenem Fenster"),
          this._srcBadge(r, "dehumidifier_entity"),
        ),
        deh && dehOn != null ? this._row("Entfeuchter an ab",
          editable ? this._num(scope, "dehumidifier_on", dehOn) : this._v(`${fmt(dehOn, 0)} %`),
          "eigene Schwelle – unabhängig vom Lüfthinweis „Bitte lüften“",
          this._srcBadge(r, "dehumidifier_on")) : "",
        deh && dehOff != null ? this._row("Entfeuchter aus unter",
          editable ? this._num(scope, "dehumidifier_off", dehOff) : this._v(`${fmt(dehOff, 0)} %`),
          "darunter wieder aus – muss mindestens 1 % unter dem Einschalten liegen",
          this._srcBadge(r, "dehumidifier_off")) : "",
        deh ? this._row("Einschaltverzögerung",
          editable ? this._num(scope, "dehumidifier_delay", dehDelay) : this._v(dehDelay ? `${fmt(dehDelay, 0)} min` : t("sofort")),
          "0 = sofort; so lange muss die Feuchte dauerhaft über der Einschaltschwelle bleiben – gegen kurze Duschspitzen",
          this._srcBadge(r, "dehumidifier_delay")) : "",
        deh ? this._row("Strommessung (W)",
          editable ? this._select(scope, "dehumidifier_power", dehPowerChoices, dehPower, "– keine –") : this._v(dehPower ? esc(this._name(dehPower)) : "–", !dehPower),
          "optionaler Leistungssensor der schaltbaren Steckdose",
          this._srcBadge(r, "dehumidifier_power")) : "",
        deh ? this._row("Stromzähler (kWh)",
          editable ? this._select(scope, "dehumidifier_energy", dehEnergyChoices, dehEnergy, "– keiner –") : this._v(dehEnergy ? esc(this._name(dehEnergy)) : "–", !dehEnergy),
          "optionaler kWh-Zähler für Verbrauch und Kosten",
          this._srcBadge(r, "dehumidifier_energy")) : "",
        deh && a.dehumidifier_power != null ? this._row("Leistung gerade", this._v(`${fmt(a.dehumidifier_power, 0)} W`), "aktueller Verbrauch des Entfeuchters") : "",
        deh && a.dehumidifier_energy != null ? this._row("Verbrauch gesamt",
          this._v(`${fmt(a.dehumidifier_energy, 2)} kWh${dehCost != null ? ` · ca. ${fmt(dehCost, 2)} €` : ""}`),
          dehCost != null ? "gerechnet mit dem Strompreis der Wohnung" : "Strompreis unter Heizung & Energie → Energie & Tarife hinterlegen") : "",
        deh && a.dehumidifier_runs ? this._row("Starts", this._v(`${a.dehumidifier_runs}`), "wie oft der Entfeuchter seit dem Speichern eingeschaltet wurde") : "",
        deh && a.dehumidifier_runtime_min != null ? this._row("Laufzeit gesamt", this._v(`${fmt(a.dehumidifier_runtime_min, 0)} min`), "Summe aller Laufphasen") : "",
        this._row("Mindesttemperatur beim Lüften", this._numStepper(sib.min_temp, " °C", 1), "darunter: „Raum kühlt aus“"),
        this._row("Jetzt", this._v(a.current_humidity != null ? t("{h} % · Taupunkt {d} °C", { h: fmt(a.current_humidity, 0), d: fmt(a.dew_point) }) : "–")),
        this._row("Empfohlene Lüftdauer", this._v(a.recommended_minutes ? `${a.recommended_minutes} min` : "–"), a.outdoor_temperature != null ? t("bei {v} °C draußen", { v: fmt(a.outdoor_temperature) }) : ""),
        this._more("air-more", "Weitere Einstellungen", [
        this._row("Max. Abkühlung beim Lüften", this._numStepper(sib.max_drop, " °C", 1)),
        s.co2_sensor ? this._row(
          "CO₂-Grenze",
          editable
            ? this._select(
                scope,
                "co2_limit",
                [800, 1000, 1200, 1500].map((v) => ({ id: String(v), name: `${v} ppm` })),
                String(this._roomOpt(r, "co2_limit") ?? 1000)
              )
            : this._v(`${this._roomOpt(r, "co2_limit") ?? 1000} ppm`),
          t("1000 ppm ist der klassische Richtwert – in einem Wohnzimmer mit mehreren Personen liegt man abends dauerhaft darüber, 1200 ppm sind dort realistischer"), this._srcBadge(r, "co2_limit")
        ) : "",
        ].join(""), r, ["co2_limit"]),
      ].join("")))}
      ${sub("mold", mon ? "" : this._grp("air", "Schimmelschutz", "mdi:shield-home-outline", "ok", [
        this._row(
          "Schimmelschutz",
          editable ? this._segs(scope, "mold_mode", RK_MOLD, moldMode) : this._v(RK_MOLD[moldMode] || "–"),
          moldMode === "strict"
            ? t("hebt den Sollwert so weit an, dass die kälteste Wandstelle unter 80 % Feuchte bleibt (DIN 4108-2) – begrenzt durch den Zuschlag darunter")
            : moldMode === "wish"
              ? t("hebt nur bis zur Wunschtemperatur an – tiefer wird nicht abgesenkt, aber auch nicht darüber geheizt")
              : t("kein Feuchte-Boden: der Raum fährt genau den eingestellten Wert – bei hoher Feuchte droht Schimmel an kalten Wänden"), this._srcBadge(r, "mold_mode"),
        ),
        this._more("mold-more", "Weitere Einstellungen", [
        moldMode !== "off"
          ? this._row(
              "Höchstens anheben um",
              editable
                ? this._num(scope, "mold_cap", this._roomOpt(r, "mold_cap") ?? s.mold_cap ?? 1.5)
                : this._v(`${fmt(this._roomOpt(r, "mold_cap") ?? s.mold_cap ?? 1.5)} K`),
              t("Heizen löst kein Feuchteproblem: über diesem Zuschlag wird nicht weiter geheizt, sondern zum Lüften geraten (nachts 1,5 K)"), this._srcBadge(r, "mold_cap"),
            )
          : "",
        this._row(
          "Bauart",
          editable
            ? this._select(scope, "wall", Object.entries(RK_WALL).map(([k, v]) => ({ id: k, name: v })), this._roomOpt(r, "wall") ?? "auto")
            : this._v(RK_WALL[this._roomOpt(r, "wall") ?? "auto"]),
          t("bestimmt, wie kalt die kälteste Wandstelle wird: eine Außenecke braucht mehr Schutz als eine Innenwand"), this._srcBadge(r, "wall"),
        ),
        ].join(""), r, ["mold_cap", "wall"]),
      ].join("")))}
      ${sub("sources", a.monitor ? "" : this._sourceGroup(r, id, editable))}
      ${sub("windows", this._grp("air", "Fenster", "mdi:window-open-variant", "ok", [
        mon ? "" : this._row("Heizung bei offenem Fenster pausieren", this._toggle(sib.window_logic)),
        this._row("Kontakte", `<div class="chips">${contacts}</div>`),
        this._more("win-more", "Weitere Einstellungen", [
        mon ? "" : this._row("Pause nach", editable ? this._num(scope, "window_open_delay", wOpen) : this._v(`${wOpen ?? "–"} s`), "", this._srcBadge(r, "window_open_delay")),
        mon ? "" : this._row("Weiter nach", editable ? this._num(scope, "window_close_delay", wClose) : this._v(`${wClose ?? "–"} s`), "", this._srcBadge(r, "window_close_delay")),
        this._row("Schlafen bei offenem Fenster", editable ? this._segs(scope, "night_airing", RK_NIGHT, nightMode) : this._v(RK_NIGHT[nightMode] || "–"),
          nightMode === "auto" ? (["bedroom", "rarely_used"].includes(roomType) ? "Automatisch: ja, weil Schlafraum" : "Automatisch: nein, kein Schlafraum") : "abends geöffnet = Nachtlüften: keine Lüft-Hinweise, Heizung wartet", this._srcBadge(r, "night_airing")),
        mon ? "" : this._row("Offenes Fenster an Temperatursturz erkennen", editable ? this._segs(scope, "virtual_window", RK_NIGHT, virtMode) : this._v(RK_NIGHT[virtMode] || "–"),
          (a.window_virtual ? t("gerade: Fenster vermutlich offen · ") : "") + t(virtMode === "auto" ? (s.virtual_active ? "Automatisch: aktiv (kein Kontakt erreichbar)" : "Automatisch: aus, der Kontakt meldet zuverlässig") : "fällt es in 6 min um 1 °C, pausiert die Heizung bis es wieder wärmer wird"), this._srcBadge(r, "virtual_window")),
        // #133: Fenster von Hand melden – Knopf nur in den Karten dieses Raums, wenn hier eingeschaltet
        mon ? "" : this._row("Fenster-Knopf in den Karten",
          editable ? this._optToggle(scope, "window_button", !!(this._roomOpt(r, "window_button") ?? s.window_button)) : this._v(s.window_button ? t("ja") : t("nein")),
          t("Zeigt in den Karten dieses Raums das Fenstersymbol als Knopf. Damit meldest du von Hand „Fenster offen“ (die Heizung pausiert, nach höchstens 2 Stunden endet es von selbst) und wieder „zu“. Gedacht für Räume, in denen das Thermostat ein offenes Fenster nicht erkennt.")),
        // #135: Thermostat-Temperatur in den Karten ausblenden (nur Anzeige)
        mon || !a.temperature_sensor ? "" : this._row("Thermostat-Fühler ausblenden",
          editable ? this._optToggle(scope, "hide_trv_sensor", !!(this._roomOpt(r, "hide_trv_sensor") ?? s.hide_trv_sensor)) : this._v(s.hide_trv_sensor ? t("ja") : t("nein")),
          t("Blendet die Temperatur des Thermostats in den Karten aus: die Kachel „Heizkörper“, den Abgleich und den Hinweis „Thermostat …°“. Gedacht für Räume mit eigenem Raumfühler, wenn dir der Wert des Thermostats nur Verwirrung bringt. Das ist nur die Anzeige: Die Regelung und der Abgleich arbeiten unverändert.")),
        // Beta (#102): grobe Fühler (0,5/1-K-Stufen) – ein Rundungssprung ist kein offenes Fenster
        mon || virtMode === "off" ? "" : this._row("Grobe Fühler berücksichtigen (Beta)",
          editable ? this._optToggle(scope, "virtual_coarse", !!(this._roomOpt(r, "virtual_coarse") ?? s.virtual_coarse)) : this._v(s.virtual_coarse ? t("ja") : t("nein")),
          t("Meldet der Fühler nur in 0,5- oder 1-K-Schritten (z. B. der im Thermostat), muss die Temperatur über mindestens zwei Messungen fallen, bevor ein offenes Fenster angenommen wird. Ein einzelner Rundungssprung löst nicht mehr aus.")),
        ].join(""), r, ["window_open_delay", "window_close_delay", "night_airing", "virtual_window"]),
      ].join("")))}
      ${sub("windows", this._airingGroup(r, id, editable))}
      ${sub("windows", (() => {
        const shade = s.shading || {};
        const mode = this._roomOpt(r, "shading_mode") ?? shade.mode ?? "off";
        const pos = this._roomOpt(r, "shading_position") ?? shade.position ?? 20;
        const minT = this._roomOpt(r, "shading_min_temp") ?? shade.min_temp ?? 22;
        const outT = this._roomOpt(r, "shading_outdoor_min") ?? shade.outdoor_min ?? 18;
        const night = this._roomOpt(r, "shading_night") ?? shade.night ?? false;
        const manual = this._roomOpt(r, "shading_manual_minutes") ?? shade.manual_minutes ?? 120;
        const covers = shade.covers || [];
        const states = {
          off: t("Aus"),
          unconfigured: t("keine Rollläden gewählt"),
          manual: t("Handbedienung – pausiert"),
          open: t("offen"),
          closed: t("geschlossen"),
          advise_open: t("Empfehlung: öffnen"),
          advise_close: t("Empfehlung: schließen"),
          error: t("Gerät antwortet nicht"),
        };
        const reasons = {
          off: "", no_covers: "", manual: "",
          night: t("Nacht"), night_open: t("Nacht vorbei"),
          sun: t("Sonne auf der Fassade"), no_sun: t("keine Sonne erwartet"),
          cool: t("zu kühl für Schatten"), no_data: t("keine Temperaturdaten"),
          window_open: t("Fenster/Tür offen – fährt nicht zu"),
        };
        const status = [states[shade.state] || "–", reasons[shade.reason] || ""].filter(Boolean).join(" · ");
        return this._grp("shade", "Verschattung", "mdi:blinds", "ok", [
          this._row("Verschattung", editable ? this._segs(scope, "shading_mode", RK_SHADE(), mode) : this._v(t("Aus")),
            mode === "off" ? t("Rollläden bleiben, wie sie sind") : mode === "advise" ? t("die Karte empfiehlt, fährt aber nicht selbst") : t("fährt bei Sonne und nachts – Handbedienung pausiert die Automatik"), this._srcBadge(r, "shading_mode")),
          this._row("Rollläden", covers.length
            ? `<div class="chips">${covers.map((x) => `<span class="chip2" style="--c:${x.available === false ? "var(--rk-cold)" : "var(--rk-ok)"}" title="${esc(x.entity_id)}"><i></i>${esc(x.name)}${x.position != null ? ` · ${fmt(x.position, 0)} %` : ""}</span>`).join("")}</div>`
            : this._v(t("keine – unter „Geräte & Technik ändern“ wählen"), true),
            t("nur diese Rollläden oder Jalousien werden gefahren – Fensterkontakte bleiben getrennt")),
          this._row("Jetzt", this._v(status || "–", shade.active === false), reasons[shade.reason] || ""),
          mode !== "off" ? this._row("Schließen ab innen", editable ? this._num(scope, "shading_min_temp", minT) : this._v(`${fmt(minT)} °C`),
            t("ab dieser Raumtemperatur hält die Sonne den Raum warm – dann Schatten"), this._srcBadge(r, "shading_min_temp")) : "",
          mode !== "off" ? this._row("oder ab außen", editable ? this._num(scope, "shading_outdoor_min", outT) : this._v(`${fmt(outT)} °C`),
            t("ab dieser Außentemperatur wird es auch ohne warmen Raum zu warm"), this._srcBadge(r, "shading_outdoor_min")) : "",
          mode !== "off" ? this._row("Schließposition", editable ? this._num(scope, "shading_position", pos) : this._v(`${fmt(pos, 0)} %`),
            t("0 % = ganz zu, 100 % = ganz offen – Rollläden ohne Positionsfahrt schließen ganz"), this._srcBadge(r, "shading_position")) : "",
          mode !== "off" ? this._row("Nachts schließen", editable ? this._optToggle(scope, "shading_night", !!night) : this._v(night ? t("ja") : t("nein")),
            t("nach Sonnenuntergang zu, morgens wieder auf – schützt vor Wärmeverlust und Licht"), this._srcBadge(r, "shading_night")) : "",
          this._more("shade-more", "Weitere Einstellungen", [
            this._row("Handbedienung pausiert", editable ? this._num(scope, "shading_manual_minutes", manual) : this._v(`${manual} min`),
              t("so lange bleibt die Automatik aus, wenn jemand selbst am Rollladen zieht – 0 = sofort wieder automatisch"), this._srcBadge(r, "shading_manual_minutes")),
          ].join(""), r, ["shading_manual_minutes"]),
        ].join(""));
      })())}
      ${sub("presence", this._presenceGroup(r, id, editable))}
      ${sub("learn", this._learnRoom(r))}
      ${sub("notify", this._lightGroup(r, id, editable))}
      ${sub("notify", this._grp("notify", "Benachrichtigungen", "mdi:bell-outline", "warn", [
        this._row("Hinweise für diesen Raum", this._toggle(sib.notifications)),
        this._row(
          "Höchstens je Tag",
          editable
            ? this._select(
                scope,
                "notify_cap",
                [0, 2, 3, 5, 10].map((v) => ({ id: String(v), name: v === 0 ? t("unbegrenzt") : t("{n} je Tag", { n: v }) })),
                String(this._roomOpt(r, "notify_cap") ?? 3)
              )
            : this._v(this._roomOpt(r, "notify_cap") === 0 ? t("unbegrenzt") : t("{n} je Tag", { n: this._roomOpt(r, "notify_cap") ?? 3 })),
          t("gilt für wiederkehrende Hinweise (Bitte lüften, Fenster bleibt offen) – Fenster schließen und Luft ausgetauscht bleiben frei")
        ),
        this._row("Empfänger", push.length ? `<div class="chips">${push.map((tg) => `<span class="chip2"><i></i>${esc(rkPretty(tg))}</span>`).join("")}</div>` : this._v("niemand", true), "zentral unter Benachrichtigungen → Wer bekommt was"),
      ].join("")))}
      ${sub("devices", this._grp("heating", mon ? "Fühler & Sensoren" : "Thermostat & Fühler", mon ? "mdi:thermometer-lines" : "mdi:radiator", "off", [
        mon ? "" : this._row("Thermostat", this._v(esc(this._name(s.trv))), [((s.extra_trvs || []).length ? "Haupt-Thermostat" : ""), s.valve_reported === false ? t("meldet keine Ventilöffnung") : ""].filter(Boolean).join(" · ")),
        !mon && (s.extra_trvs || []).length ? this._row("Weitere Thermostate", `<div class="chips">${s.extra_trvs.map((x) => `<span class="chip2" style="--c:${!x.available ? "var(--rk-cold)" : x.sync === "ok" ? "var(--rk-ok)" : "var(--rk-warn)"}" title="${esc(x.entity_id)}${x.setpoint_expected != null ? ` · ${t("erwartet {v}°", { v: fmt(x.setpoint_expected) })}` : ""}"><i></i>${esc(x.name)} · ${x.available ? `${fmt(x.temperature)}° → ${fmt(x.setpoint)}°${x.valve != null ? ` · ${fmt(x.valve, 0)} %` : ""}` : t("nicht erreichbar")}</span>`).join("")}</div>`, "bekommen dieselben Befehle, jedes mit eigener Prüfung und eigenem Korrekturwert – Offset für einen einzelnen Heizkörper unter „Heizquellen“ setzen") : "",
        this._row("Temperaturfühler", this._v(esc(this._name(a.temperature_sensor)))),
        a.temperature_sensor ? this._zoneRows(r, id, editable) : "",
        a.temperature_sensor && this._zoneList(id).length ? this._zoneOffsets(r, id, editable) : (a.temperature_sensor || !mon) ? this._row("Korrektur Raumfühler",
          editable ? this._num(scope, "sensor_offset", this._roomOpt(r, "sensor_offset") ?? s.sensor_offset ?? 0) : this._v(`${fmt(this._roomOpt(r, "sensor_offset") ?? s.sensor_offset ?? 0, 1)} K`),
          [!a.temperature_sensor ? t("Ohne eigenen Temperaturfühler misst das Thermostat die Raumtemperatur. Zeigt es zu viel an (Wärmestau unter dem Tisch, Heizkörper in der Nähe), gleichst du das hier aus, zum Beispiel mit −2 K.") : "", (() => {
            if (!a.temperature_sensor) return "";
            const rd = rkSensorReading(this._st(a.temperature_sensor)?.state, this._roomOpt(r, "sensor_offset") ?? s.sensor_offset ?? 0);
            return rd ? t("misst gerade {raw} °C → mit Korrektur {cor} °C", { raw: fmt(rd.raw, 1), cor: fmt(rd.corrected, 1) }) : "";
          })(), t("Zeigt der Fühler zu wenig oder zu viel an, hier ausgleichen: zeigt er 21,5 °C, sind es aber 22,2 °C, dann +0,7 K. Raumklima rechnet überall mit dem korrigierten Wert.")].filter(Boolean).join(" · ")) : "",
        this._row("Feuchtefühler", this._v(a.humidity_entity ? esc(this._name(a.humidity_entity)) : "keiner", !a.humidity_entity)),
        this._row("CO₂-Sensor", this._v(s.co2_sensor ? esc(this._name(s.co2_sensor)) : "keiner", !s.co2_sensor), s.co2_sensor ? t("Grenze unter Lüften & Feuchte") : ""),
        this._row("Feinstaubfühler", this._v(s.pm25_sensor ? esc(this._name(s.pm25_sensor)) : "keiner", !s.pm25_sensor), s.pm25_sensor ? "PM2,5 – ab 35 µg/m³: „Bitte lüften“" : ""),
        mon ? "" : this._row("Ventilsteuerung", editable ? this._segs(scope, "valve_control", RK_VALVE(), (s.valve || {}).mode || "off") : this._v(RK_VALVE()[(s.valve || {}).mode] || "–"),
          (s.valve || {}).direct ? t("direkt über {e}", { e: esc(this._name((s.valve || {}).actuator || "")) }) : t("Sollwert am Thermostat – kein Ventilstellglied gefunden"), this._srcBadge(r, "valve_control")),
        mon ? "" : this._row("Übertragung", `<span class="v" style="color:${toneVar(sync[1])}">● ${sync[0]}</span>`, t("prüft nach {s} s · bis zu {n} Wiederholungen", { s: s.sync_verify_delay ?? "–", n: s.sync_max_retries ?? "–" })),
        ...(s.battery_forecast || []).map((b) => this._row(t("Batterie: {n}", { n: b.name }),
          this._v(b.days_left == null ? t("Prognose ab 7 Tagen Verlauf") : t("hält noch etwa {d} Tage", { d: b.days_left }), b.days_left == null || b.days_left < 30),
          s.rf_per_day != null ? t("{n} Funkbefehle am Tag (Mittel 7 Tage)", { n: s.rf_per_day }) : "")),
        this._more("dev-more", "Technik", [
        mon ? "" : this._row(
          "Schnellere Abfrage",
          editable ? this._optToggle(scope, "fast_poll", !!(this._roomOpt(r, "fast_poll") ?? s.fast_poll)) : this._v(this._roomOpt(r, "fast_poll") ?? s.fast_poll ? t("an") : t("aus")),
          t("fragt das Thermostat alle 2 Minuten aktiv ab – für träge Geräte (Homematic & Co.), kostet Funk und Batterie")
        ),
        mon ? "" : this._row(
          "Antwortzeit des Geräts",
          editable
            ? this._select(
                scope,
                "trv_interval",
                [
                  { id: "0", name: t("automatisch lernen") },
                  { id: "1", name: t("1 Minute") },
                  { id: "5", name: t("5 Minuten") },
                  { id: "15", name: t("15 Minuten") },
                  { id: "30", name: t("30 Minuten") },
                ],
                String(this._roomOpt(r, "trv_interval") ?? s.trv_interval ?? 0)
              )
            : this._v(this._roomOpt(r, "trv_interval") || t("automatisch")),
          t("wie lange das Gerät schweigen darf, ohne als ausgefallen zu gelten – automatisch lernt es aus den Funkpausen (FRITZ!DECT braucht ~15 Minuten)")
        ),
        mon ? "" : this._row("Kalibrierung", editable
          ? this._segs(scope, "calibration_mode", s.calibration_entity
              ? RK_CAL
              : { target: RK_CAL.target, none: RK_CAL.none, hysteresis: RK_CAL.hysteresis }, s.calibration_mode || "target")
          : this._v(RK_CAL[s.calibration_mode] || "–"),
        (calHelp[s.calibration_mode || "target"] || calHelp.target) + (s.calibration_entity ? "" : " · " + t("„Offset am Thermostat“ erscheint nur bei Geräten mit Kalibrier-Entität"))),
        // Beta (#28): Offset im eingeschwungenen Zustand aus einem Mittelwert nachführen
        !mon && s.calibration_mode === "offset" ? this._row("Offset ruhig nachführen (Beta)",
          editable ? this._optToggle(scope, "offset_steady", !!(this._roomOpt(r, "offset_steady") ?? s.offset_steady)) : this._v(s.offset_steady ? t("ja") : t("nein")),
          t("Offset erst anpassen, wenn das Thermostat 30 min gleichmäßig heizt oder ruht – aus dem Mittel statt eines Einzelwerts. Verhindert, dass der Offset jedem Heizzyklus hinterherläuft und das Thermostat beim Anlaufen gleich wieder ausbremst.")) : "",
        !mon && s.calibration_mode === "hysteresis" ? this._row("Hysterese",
          editable ? this._num(scope, "hysteresis_k", this._roomOpt(r, "hysteresis_k") ?? s.hysteresis_k ?? 0.5) : this._v(`${fmt(this._roomOpt(r, "hysteresis_k") ?? s.hysteresis_k ?? 0.5, 1)} K`),
          t("Breite des Schaltbereichs – 0,5 K heißt: auf bei Ziel −0,25 K, zu bei Ziel +0,25 K")) : "",
        mon ? "" : this._row("Einschalten mit", this._v(s.on_preset === "auto_detect" || !s.on_preset ? t("Automatisch") : t("Preset „{p}“", { p: esc(s.on_preset) }))),
        mon ? "" : this._row("Ausschalten über",
          editable ? this._select(scope, "off_method", Object.entries(RK_OFF).map(([k, v]) => ({ id: k, name: v })), s.off_method || "auto") : this._v(RK_OFF[s.off_method] || s.off_method || "–"),
          s.off_method === "auto" && s.off_method_active ? t("gerade: {m}", { m: RK_OFF[s.off_method_active] || s.off_method_active }) : ""),
        !mon && (s.off_method === "setpoint" || s.off_method_active === "setpoint") ? this._row("Aus-Sollwert",
          editable ? this._num(scope, "off_temperature", this._roomOpt(r, "off_temperature") ?? s.off_temperature ?? 16) : this._v(`${fmt(s.off_temperature ?? 16)} °C`),
          t("Dieser Sollwert gilt, wenn der Raum aus ist – z. B. 16 °C für eine ganze Heizanlage statt der Gerätegrenze")) : "",
        mon ? "" : this._row("Betriebsart nie umschalten",
          editable ? this._optToggle(scope, "keep_mode", !!(this._roomOpt(r, "keep_mode") ?? s.keep_mode)) : this._v(s.keep_mode ? t("ja") : t("nein")),
          t("Raumklima schreibt nur noch Sollwerte und stellt nie Modus oder Preset um – für eine Anlage, die das ganze Haus heizt (z. B. ViCare). Ausschalten dann über Minimaltemperatur oder festen Sollwert.")),
        mon ? "" : this._row("Drehen am Thermostat übernehmen", this._v(s.follow_trv ? t("ja") : t("nein"))),
        ].join(""), r, ["fast_poll", "trv_interval"]),
      ].join(""), `span cols`))}
    </div>
    <div class="foot">
      ${sib.calibrate ? `<button class="btn" data-press="${sib.calibrate}" style="--c:var(--rk-heat)"><ha-icon icon="mdi:tune-vertical"></ha-icon>${t("Jetzt kalibrieren")}</button>` : ""}
      <button class="btn primary" data-nav="/config/integrations/integration/raumklima"><ha-icon icon="mdi:cog"></ha-icon>${t("Geräte & Technik ändern")}</button>
    </div>
    <div class="hint">${t("Werte mit + / − werden nach kurzer Pause gespeichert; der Raum übernimmt sie sofort. Geräte (Thermostat, Fühler, Kontakte) und Technik änderst du unter „Geräte & Technik ändern“ → Zahnrad beim Raum „{r}“.", { r: esc(r.name) })}</div>`;
  },

  _floorGroup(r) {
    const s = r.attrs.settings || {};
    const f = s.floor || {};
    const id = s.entry_id;
    const scope = `room:${id}`;
    const editable = this._admin && this._cfgRoom(r);
    const enabled = !!(this._roomOpt(r, "floor_heating") ?? f.enabled);
    const rows = [
      this._row("Fußbodenheizung", editable ? this._optToggle(scope, "floor_heating", enabled) : this._v(enabled ? t("ja") : t("nein")),
        t("eigene Regelcharakteristik: träge, mit Vor-/Rücklauf und größerem Band"), this._srcBadge(r, "floor_heating")),
    ];
    if (!enabled) return this._grp("heating", "Fußbodenheizung", "mdi:heating-coil", "heat", rows.join(""), "span");
    const state = f.state || "no_sensors";
    const stateText = { off: t("aus"), ok: t("Durchfluss in Ordnung"), no_sensors: t("Vor-/Rücklauf nicht verbunden"), low_flow: t("Spreizung zu klein – Pumpe/Abgleich prüfen") }[state] || state;
    const tone = state === "low_flow" ? "warn" : state === "ok" ? "ok" : "off";
    rows.push(this._row("Jetzt", this._v(`${fmt(f.supply)} / ${fmt(f.return)} °C${f.delta != null ? ` · Δ ${fmt(f.delta, 1)} K` : ""}`, state !== "ok"), stateText));
    rows.push(this._row("Sollwert am Gerät", this._v(f.setpoint != null ? `${fmt(f.setpoint, 1)} °C` : "–"), t("durch die Fußboden-Charakteristik begrenzt und im Takt nachgezogen")));
    if (editable) {
      rows.push(this._row("Max. Vorlauf", this._num(scope, "floor_max_temp", this._roomOpt(r, "floor_max_temp") ?? f.max_temp ?? 27), t("harte Obergrenze – schützt Boden und Heizkreis"), this._srcBadge(r, "floor_max_temp")));
      rows.push(this._row("Min. Raumtemperatur", this._num(scope, "floor_min_temp", this._roomOpt(r, "floor_min_temp") ?? f.min_temp ?? 18), t("darunter heizt die Fußbodenheizung nicht"), this._srcBadge(r, "floor_min_temp")));
      rows.push(this._row("Regelband", this._num(scope, "floor_band", this._roomOpt(r, "floor_band") ?? f.band ?? 1), t("innerhalb des Bandes bleibt der Sollwert stehen – gegen Überschwingen"), this._srcBadge(r, "floor_band")));
      rows.push(this._row("Mindest-Taktzeit", this._num(scope, "floor_cycle_min", this._roomOpt(r, "floor_cycle_min") ?? f.cycle_min ?? 30), t("so oft darf der Sollwert höchstens nachgezogen werden"), this._srcBadge(r, "floor_cycle_min")));
      rows.push(this._row("Vorlauf vor Zeitfenster", this._num(scope, "floor_lead_min", this._roomOpt(r, "floor_lead_min") ?? f.lead_min ?? 60), t("früher starten, damit der träge Boden zum Fenster warm ist"), this._srcBadge(r, "floor_lead_min")));
      rows.push(this._row("Durchfluss-Grenze", this._num(scope, "floor_flow_min", this._roomOpt(r, "floor_flow_min") ?? f.flow_min ?? 5), t("Vorlauf minus Rücklauf unter diesem Wert: Durchfluss prüfen"), this._srcBadge(r, "floor_flow_min")));
    }
    return this._grp("heating", "Fußbodenheizung", "mdi:heating-coil", tone, rows.join(""), "span");
  },

  _srcList(id) {
    const room = (this._rooms || []).find((x) => (x.attrs.settings || {}).entry_id === id);
    const cur = (room && (this._roomOpt(room, "heat_sources") ?? (room.attrs.settings || {}).heat_sources)) || [];
    return cur.map((x) => ({ ...x }));
  },

  // #137: weitere Raumfühler – jeder kann einem Thermostat zugeordnet werden, das dann nach ihm regelt
  _zoneList(id) {
    const room = (this._rooms || []).find((x) => (x.attrs.settings || {}).entry_id === id);
    const cur = (room && (this._roomOpt(room, "room_sensors") ?? (room.attrs.settings || {}).room_sensors)) || [];
    return cur.map((x) => ({ entity: x.entity, trv: x.trv || "", offset: Number(x.offset) || 0 }));
  },

  // Korrektur je Fühler: einmal Überschrift und Hinweis, darunter kompakt eine Zeile pro Fühler (Hauptfühler zuerst)
  _zoneOffsets(r, id, editable) {
    const a = r.attrs, s = a.settings || {};
    const main = Number(this._roomOpt(r, "sensor_offset") ?? s.sensor_offset ?? 0) || 0;
    const line = (entity, offset, control, extra) => {
      const rd = rkSensorReading(this._st(entity)?.state, offset);
      return this._row(`${esc(this._name(entity))}${extra}`, editable ? control : this._v(`${fmt(offset, 1)} K`),
        rd ? t("{raw} °C → {cor} °C", { raw: fmt(rd.raw, 1), cor: fmt(rd.corrected, 1) }) : t("liefert gerade keine Werte"));
    };
    const f = RK_NUM.sensor_offset;
    const rows = this._zoneList(id).map((z, i) => line(z.entity, z.offset,
      `<div class="stepper"><button data-zonestep="${id}|${i}|${-f.step}" aria-label="${t("weniger")}">−</button><span class="v">${fmt(z.offset, 1)} K</span><button data-zonestep="${id}|${i}|${f.step}" aria-label="${t("mehr")}">+</button></div>`, ""));
    return this._row("Korrektur Raumfühler", "", t("Zeigt ein Fühler zu wenig oder zu viel an, hier ausgleichen: zeigt er 21,5 °C, sind es aber 22,2 °C, dann +0,7 K. Raumklima rechnet überall mit dem korrigierten Wert."))
      + line(a.temperature_sensor, main, this._num(`room:${id}`, "sensor_offset", main), ` (${t("Haupt")})`) + rows.join("");
  },

  _zoneRows(r, id, editable) {
    const a = r.attrs, s = a.settings || {};
    const list = this._zoneList(id);
    if (!editable && !list.length) return "";
    const live = Object.fromEntries((s.room_sensors || []).map((x) => [x.entity, x.value == null ? null : x.value - (x.offset || 0)]));
    const trvs = a.monitor ? [] : [
      { id: s.trv, name: `${this._name(s.trv)} (${t("Haupt")})` },
      ...(s.extra_trvs || []).map((x) => ({ id: x.entity_id, name: x.name })),
    ].filter((x) => x.id);
    const rows = list.map((z, i) => {
      const value = live[z.entity];
      const now = value == null ? t("liefert gerade keine Werte") : t("misst gerade {v} °C", { v: fmt(value, 1) });
      const pick = trvs.length
        ? `<select class="sel" data-zonetrv="${id}|${i}" aria-label="${t("regelt dieses Thermostat")}" ${editable ? "" : "disabled"}><option value="">${t("– nur im Mittelwert –")}</option>${trvs.map((x) => `<option value="${esc(x.id)}"${x.id === z.trv ? " selected" : ""}>${esc(x.name)}</option>`).join("")}</select>`
        : "";
      return this._row(esc(this._name(z.entity)),
        `<div class="chips">${pick}${editable ? `<button class="mini x" data-zonedel="${id}|${i}" title="${t("entfernen")}">✕</button>` : ""}</div>`, now);
    });
    const warn = list.some((z) => z.trv) && a.calibration_mode === "none"
      ? t("Kalibrierart „keine“: Der zugeordnete Fühler wirkt erst mit Offset, Sollwert-Ausgleich oder Hysterese.") : "";
    const used = new Set([a.temperature_sensor, ...list.map((z) => z.entity)]);
    const avail = ((this._cfg && this._cfg.choices && this._cfg.choices.outdoor) || []).filter((x) => !used.has(x.id));
    const add = editable && avail.length && list.length < 6
      ? `<div class="row"><div class="l"><span class="lbl"></span></div><div class="addrow"><select class="sel" id="addZone-${id}">${avail.map((x) => `<option value="${esc(x.id)}">${esc(x.name)}</option>`).join("")}</select><button class="btn" data-zoneadd="${id}" style="--c:var(--rk-eco)"><ha-icon icon="mdi:plus"></ha-icon>${t("Fühler hinzufügen")}</button></div></div>` : "";
    return this._row("Weitere Raumfühler (Beta)", this._v(list.length ? String(list.length) : t("keine"), !list.length),
      [t("Für große oder offen verbundene Räume. Ordnest du einen Fühler einem Thermostat zu, regelt es nach ihm, die anderen Fühler zählen schwach mit. Angezeigt wird der Mittelwert. Der Fühler oben bleibt der Hauptfühler für Fenster-Erkennung, Lernen und Schimmelschutz."), warn].filter(Boolean).join(" "))
      + rows.join("") + add;
  },

  _sourceGroup(r, id, editable) {
    const s = r.attrs.settings || {};
    const scope = `room:${id}`;
    const all = (this._cfg && this._cfg.choices && this._cfg.choices.climate) || [];
    const sigs = (this._cfg && this._cfg.choices && this._cfg.choices.signals) || [];
    const list = ((this._roomOpt(r, "heat_sources") ?? s.heat_sources ?? [])).map((x) => ({ ...x }));
    const used = new Set([s.trv, ...list.map((x) => x.entity)].filter(Boolean));
    const avail = all.filter((x) => !used.has(x.id));
    const rows = [
      this._row("Haupt-Thermostat", this._v(esc(this._name(s.trv || "")), true), t("führt den Raum; die anderen Quellen folgen der Auswahl")),
    ];
    list.forEach((src, idx) => {
      // #67: Das zweite Feld war unbeschriftet – es ist ein Einschalter, kein Fühler.
      const trigOpts = [{ id: "", name: t("– kein Einschalter –") }, ...sigs];
      const off = src.untouched ? "" : " off";
      rows.push(this._row(
        esc(src.name || src.entity),
        `<div class="chips">
          <select class="sel" data-srcfield="${id}|${idx}|type">
            <option value="trv"${src.type !== "ac" ? " selected" : ""}>${t("Thermostat")}</option>
            <option value="ac"${src.type === "ac" ? " selected" : ""}>${t("Klimaanlage")}</option>
          </select>
          <span class="srclbl">${t("läuft zusätzlich, wenn an:")}</span>
          <select class="sel" data-srcfield="${id}|${idx}|trigger" title="${t("läuft zusätzlich, wenn an:")}">
            ${trigOpts.map((o) => `<option value="${esc(o.id)}"${(src.trigger || "") === o.id ? " selected" : ""}>${esc(o.name)}</option>`).join("")}
          </select>
          <button class="chip2${off}" data-srcuntouched="${id}|${idx}"><i></i>${t("unangetastet")}</button>
          <button class="mini x" data-srcdel="${id}|${idx}" title="${t("entfernen")}">✕</button>
        </div>`,
        `${esc(src.entity)} · ${t("Offset")} ${src.offset > 0 ? "+" : ""}${fmt(src.offset, 1)} K · ${t("Einschalter: Ist die gewählte Lampe, der Schalter oder Helfer an, heizt diese Quelle mit – auch wenn sie sonst nicht dran wäre. „unangetastet“: Raumklima schickt ihr gar keine Befehle.")}`
      ));
      rows.push(this._row("… Offset", editable
        ? `<div class="stepper"><button data-srcstep="${id}|${idx}|-0.5" aria-label="${t("weniger")}">−</button><span class="v">${src.offset > 0 ? "+" : ""}${fmt(src.offset, 1)} K</span><button data-srcstep="${id}|${idx}|0.5" aria-label="${t("mehr")}">+</button></div>`
        : this._v(`${src.offset > 0 ? "+" : ""}${fmt(src.offset, 1)} K`),
        t("fest für diese Quelle – z. B. +0,5 K, damit sie früher anläuft")));
    });
    if (!list.length) rows.push(this._row("Weitere Quellen", this._v(t("keine"), true), t("Thermostate oder Klimaanlagen, die mit dem Raum laufen")));
    // Fremdwärme (#83): Kamin/Holzofen – Thermostate bleiben zu, solange er brennt
    const extItems = (this._cfg && this._cfg.choices && this._cfg.choices.external_heat) || [];
    const extCur = this._roomOpt(r, "external_heat_entity") ?? s.external_heat_entity ?? "";
    rows.push(this._row("Fremdwärme (Kamin/Holzofen)",
      editable ? this._select(scope, "external_heat_entity", extItems, extCur, t("– keine –")) : this._v(extCur ? this._name(extCur) : t("keine"), !extCur),
      t("Schalter, Helfer oder Binärsensor „Ofen brennt“ – solange er an ist, bleiben die Thermostate in diesem Raum zu, Raumklima meldet nichts zu „zu warm“ und lernt nicht")));
    if (extCur) rows.push(this._row("… Nachlauf", this._num(scope, "external_heat_after", this._roomOpt(r, "external_heat_after") ?? s.external_heat_after ?? 30), t("so lange nach dem Ausgehen gilt der Ofen noch – er wärmt nach")));
    if (editable && avail.length) {
      rows.push(`<div class="row"><div class="l"><span class="lbl"></span></div><div class="addrow"><select class="sel" id="addSrc-${id}">${avail.map((x) => `<option value="${esc(x.id)}">${esc(x.name)}</option>`).join("")}</select><button class="btn" data-srcadd="${id}" style="--c:var(--rk-eco)"><ha-icon icon="mdi:plus"></ha-icon>${t("Quelle hinzufügen")}</button></div></div>`);
    }
    return this._grp("heating", "Heizquellen", "mdi:radiator", "heat", rows.join(""), "span");
  },

  _presenceGroup(r, id, editable) {
    const a = r.attrs, s = a.settings || {};
    const scope = `room:${id}`;
    const homeOfficeChoices = (this._cfg && this._cfg.choices && this._cfg.choices.home_office) || [];
    const homeOfficeEntity = this._roomOpt(r, "home_office_entity") ?? s.home_office_entity ?? "";
    const kinds = s.presence_sensors || {};
    const list = this._roomOpt(r, "presence_sensors") ?? Object.keys(kinds);
    const all = [...new Map([
      ...((this._cfg && this._cfg.choices && this._cfg.choices.presence) || []),
      ...((this._cfg && this._cfg.choices && this._cfg.choices.presence_devices) || []),
    ].map((x) => [x.id, x])).values()];
    const info = Object.fromEntries(all.map((x) => [x.id, x]));
    const pk = this._roomOpt(r, "presence_kind") ?? s.presence_kind ?? "auto";
    const kindOf = (e) => (pk === "mmwave" || pk === "pir" ? pk : kinds[e] || (info[e] && info[e].kind) || "pir");
    const badge = (k) => `<b class="kb">${k === "mmwave" ? "mmWave" : "PIR"}</b>`;
    const chips = list.map((e) => { const on = this._st(e) && this._st(e).state === "on"; return `<span class="chip2" style="--c:${on ? "var(--rk-ok)" : "var(--rk-off)"}"><i></i>${esc((info[e] && info[e].name) || this._name(e))} ${badge(kindOf(e))}${editable ? ` <button class="mini x" data-presrm="${esc(e)}" data-entry="${id}" title="${t("entfernen")}">✕</button>` : ""}</span>`; }).join("");
    const avail = all.filter((x) => !list.includes(x.id)).sort((a, b) => {
      // Echte Melder (binary_sensor) zuerst, Schalter/Helfer zuletzt – so ist der Default
      // nie ein Schalter und die Auswahl springt nicht ungewollt auf einen Internet-Schalter.
      const sw = (x) => (/^(switch|input_boolean)\./.test(x.id) ? 1 : 0);
      return sw(a) - sw(b) || a.name.localeCompare(b.name);
    });
    const optLabel = (x) => (/^(switch|input_boolean)\./.test(x.id)
      ? `${x.name} (${t("Schalter als Präsenz (PIR)")})`
      : `${x.name} (${x.kind === "mmwave" ? "mmWave" : "PIR"})`);
    const addRow = editable && avail.length ? `<div class="addrow"><select class="sel" id="addPres-${id}">${avail.map((x) => `<option value="${esc(x.id)}">${esc(optLabel(x))}</option>`).join("")}</select><button class="btn" data-presadd="${id}" style="--c:var(--rk-ok)"><ha-icon icon="mdi:plus"></ha-icon>${t("Melder/Gerät hinzufügen")}</button></div>` : "";
    const lights = this._roomOpt(r, "presence_lights") ?? [];
    const allLights = (this._cfg && this._cfg.choices && (this._cfg.choices.presence_lights || this._cfg.choices.lights)) || [];
    const lightName = (e) => (allLights.find((x) => x.id === e) || {}).name || this._name(e);
    const lightChips = lights.map((e) => { const on = this._st(e) && this._st(e).state === "on"; return `<span class="chip2" style="--c:${on ? "var(--rk-warn)" : "var(--rk-off)"}"><i></i>${esc(lightName(e))}${editable ? ` <button class="mini x" data-plightrm="${esc(e)}" data-entry="${id}" title="${t("entfernen")}">✕</button>` : ""}</span>`; }).join("");
    const lightAvail = allLights.filter((x) => !lights.includes(x.id));
    const lightAdd = editable && lightAvail.length ? `<div class="addrow"><select class="sel" id="addPLight-${id}">${lightAvail.map((x) => `<option value="${esc(x.id)}">${esc(x.name)}</option>`).join("")}</select><button class="btn" data-plightadd="${id}" style="--c:var(--rk-warn)"><ha-icon icon="mdi:lightbulb-on-outline"></ha-icon>${t("Lampe/Steckdose hinzufügen")}</button></div>` : "";
    const lightRow = this._row("Lampen und Steckdosen zählen als Anwesenheit", lights.length ? `<div class="chips">${lightChips}</div>` : this._v("keine", true), "eingeschaltet heißt: jemand ist im Raum (z. B. Schreibtischlampe, PC-Steckdose) – zählt nur für diesen Raum, nie für „jemand zu Hause“");
    const homeOfficeRow = this._row(
      "Eigener Homeoffice-Schalter",
      editable
        ? this._select(scope, "home_office_entity", homeOfficeChoices, homeOfficeEntity, "– keiner –")
        : this._v(homeOfficeEntity ? esc(this._name(homeOfficeEntity)) : t("keiner"), !homeOfficeEntity),
      "Schalter oder Helfer (z. B. input_boolean „Büro Anna“) – ist er an, heizt dieser Raum wie im Homeoffice. Der Raum folgt dann nicht mehr dem allgemeinen Homeoffice. Für „jemand ist im Raum“ (z. B. „Gast belegt“) passt besser „Melder/Gerät hinzufügen“ oben."
    );
    if (!list.length) {
      return this._grp("presence", "Präsenzmelder", "mdi:motion-sensor", "ok", [
        this._row("Melder", this._v("keine", true), "Melder oder Gerät hinzufügen (z. B. PC/Lampe) – dann kann der Raum bei Anwesenheit wärmer werden"),
        addRow,
        lightRow,
        lightAdd,
        homeOfficeRow,
      ].join(""));
    }
    const eco = this._roomOpt(r, "room_eco") ?? s.room_eco ?? "auto";
    const after = this._roomOpt(r, "room_eco_after") ?? s.room_eco_after ?? 30;
    const drop = this._roomOpt(r, "room_eco_drop") ?? s.room_eco_drop ?? 1.5;
    const pt = Number(this._roomOpt(r, "presence_target") || 0);
    const pd = Number(this._roomOpt(r, "presence_delay_min") ?? 5);
    const pr = Number(this._roomOpt(r, "presence_release_min") ?? 5);
    const pir = !!this._roomOpt(r, "presence_pir");
    const wish = Number(this._roomOpt(r, "comfort_temperature") ?? a.comfort_temperature ?? 20);
    const learn = this._roomOpt(r, "presence_learn") ?? true;
    const counting = [...list.filter((e) => kindOf(e) === "mmwave" || pir), ...lights];
    const hasPir = list.some((e) => kindOf(e) === "pir");

    // Zustand: belegt / leer – und was die Anwesenheits-Temperatur gerade macht
    const since = a.presence_since ? Math.max(0, Math.floor((Date.now() - Date.parse(a.presence_since)) / 60000)) : null;
    let state = a.occupied === true ? t("jemand im Raum") : a.occupied === false ? (a.room_eco ? t("leer – abgesenkt") : t("leer")) : t("unbekannt");
    let tone = a.occupied ? "var(--rk-ok)" : "var(--rk-off)";
    if (pt && a.presence_heat) {
      state = t("heizt auf {t} – jemand im Raum", { t: `${fmt(pt)} °C` });
      tone = "var(--rk-heat)";
    } else if (pt && since != null) {
      state = t("jemand da seit {m} min – ab {d} min {t}", { m: since, d: pd, t: `${fmt(pt)} °C` });
    }
    const warn = [];
    if (pt && !counting.length) warn.push(t("Nur Bewegungsmelder (PIR) gewählt – für die Anwesenheits-Temperatur unten „auch Bewegungsmelder“ einschalten oder einen mmWave-Melder hinzufügen."));
    if (pt && pt <= wish) warn.push(t("„Bei Anwesenheit“ liegt nicht über der Wunschtemperatur ({w}) – dann ändert sich nichts. Die Wunschtemperatur ist der Wert, wenn niemand im Raum ist.", { w: `${fmt(wish)} °C` }));

    const ptCtl = !editable
      ? this._v(pt ? `${fmt(pt)} °C` : t("aus"), !pt)
      : pt
        ? `<span class="inline">${this._num(scope, "presence_target", pt)} <button class="mini x" data-setopt="${scope}" data-key="presence_target" data-v="0" title="${t("ausschalten")}">${t("aus")}</button></span>`
        : `<button class="btn" data-setopt="${scope}" data-key="presence_target" data-v="${Math.min(30, wish + 2)}" style="--c:var(--rk-heat)"><ha-icon icon="mdi:account-arrow-up-outline"></ha-icon>${t("Einschalten ({t})", { t: `${fmt(Math.min(30, wish + 2))} °C` })}</button>`;
    const rows = [
      `<div class="status"><span class="chip" style="--tone:${tone}"><ha-icon icon="${a.occupied ? "mdi:account" : "mdi:account-off-outline"}"></ha-icon>${state}</span></div>`,
      ...warn.map((w) => `<div class="hint warn">${w}</div>`),
      this._row("Melder", `<div class="chips">${chips}</div>`, "mmWave (Radar) sieht auch Stillsitzende · PIR nur Bewegung"),
      addRow,
      // Lampen/Steckdosen gut sichtbar direkt unter den Meldern (#72) – vorher unter „Weitere Einstellungen“
      lightRow,
      lightAdd,
      homeOfficeRow,
      this._row("Bei Anwesenheit", ptCtl,
        pt ? t("so warm, solange jemand im Raum ist – danach wieder die Temperatur von vorher") : t("aus – der Raum heizt nach Wunsch und Zeitplan")),
      pt ? this._row("… wenn belegt seit", editable ? this._num(scope, "presence_delay_min", pd) : this._v(`${pd} min`), t("so lange muss jemand im Raum sein – kurz Durchgehen zählt nicht (0 = sofort)")) : "",
      pt ? this._row("… zurück nach", editable ? this._num(scope, "presence_release_min", pr) : this._v(`${pr} min`), t("so lange ohne Belegung, dann gilt wieder die Temperatur von vorher – kurz rausgehen unterbricht nicht")) : "",
      pt ? this._row("Vorwärmen nach gelernten Zeiten", editable ? this._optToggle(scope, "presence_learn", learn) : this._v(learn ? t("ja") : t("nein")),
        a.usage ? t("meist belegt: {u} – so früh vorwärmen, dass es dann warm ist; kommt 30 min niemand, gilt wieder der Wert von vorher", { u: a.usage })
          : t("lernt noch: ein Zeitraum gilt als typisch, wenn der Raum an 3 der letzten 4 gleichen Wochentage belegt war")) : "",
    ];
    const more = [
      this._row("Art", editable ? this._segs(scope, "presence_kind", RK_PKIND, pk) : this._v(RK_PKIND[pk]), "Automatisch: Bewegung = PIR, Anwesenheit/Belegung = mmWave. Für „Raum leer“: 3 min (mmWave) bzw. 20 min (PIR) ohne Meldung"),
      pt && hasPir ? this._row("… auch Bewegungsmelder", editable ? this._optToggle(scope, "presence_pir", pir) : this._v(pir ? t("ja") : t("nein")), t("PIR sieht auch Haustiere und nach ein paar Minuten Stillsitzen niemanden mehr – dann „zurück nach“ eher 20 min")) : "",
      this._row("Leeren Raum absenken", editable ? this._segs(scope, "room_eco", RK_NIGHT, eco) : this._v(RK_NIGHT[eco]),
        eco === "auto" ? (pt ? t("Automatisch: nein – „Bei Anwesenheit“ ist eingestellt, die Wunschtemperatur ist schon der Wert für den leeren Raum") : s.room_eco_enabled ? "Automatisch: ja (mmWave, passender Raumtyp)" : "Automatisch: nein – nur Wohnraum, Küche, selten genutzt und nur mit mmWave") : ""),
      eco === "on" || (eco === "auto" && s.room_eco_enabled) ? this._row("… wenn leer seit", editable ? this._num(scope, "room_eco_after", after) : this._v(`${after} min`)) : "",
      eco === "on" || (eco === "auto" && s.room_eco_enabled) ? this._row("… um", editable ? this._num(scope, "room_eco_drop", drop) : this._v(`${fmt(drop)} °C`), "nie unter „kurz weg“ und den Schimmelschutz; kommt jemand rein, sofort zurück") : "",
    ];
    rows.push(this._more("pres-more", "Weitere Einstellungen", more.join(""), r, ["presence_kind", "presence_pir", "room_eco", "room_eco_after", "room_eco_drop"]));
    return this._grp("presence", "Präsenzmelder", "mdi:motion-sensor", "ok", rows.join(""));
  },

  _lightGroup(r, id, editable) {
    const s = r.attrs.settings || {};
    const lights = this._roomOpt(r, "signal_lights") ?? s.signal_lights ?? [];
    const sigs = this._roomOpt(r, "light_signals") ?? s.light_signals ?? ["open", "close"];
    const all = (this._cfg && this._cfg.choices && this._cfg.choices.lights) || [];
    const names = Object.fromEntries(all.map((x) => [x.id, x.name]));
    const chips = lights.map((e) => `<span class="chip2" style="--c:var(--rk-air)"><i></i>${esc(names[e] || this._name(e))}${editable ? ` <button class="mini x" data-lightrm="${esc(e)}" data-entry="${id}" title="${t("entfernen")}">✕</button>` : ""}</span>`).join("");
    const avail = all.filter((x) => !lights.includes(x.id));
    const sigChips = Object.entries(RK_LIGHT_SIGNALS).map(([k, [c, l]]) => `<button class="chip2 ${sigs.includes(k) ? "" : "off"}" style="--c:${c}" data-lsig="${k}" data-entry="${id}" ${editable ? "" : "disabled"}><i></i>${l}</button>`).join("");
    return this._grp("notify", "Lichtsignal", "mdi:lightbulb-on-outline", "air", [
      this._row("Lampen", `<div class="chips">${chips || this._v("keine", true)}</div>`, "blinken 3× in der Farbe des Hinweises, danach wie vorher"),
      editable && avail.length ? `<div class="addrow"><select class="sel" id="addLight-${id}">${avail.map((x) => `<option value="${esc(x.id)}">${esc(x.name)}</option>`).join("")}</select><button class="btn" data-lightadd="${id}" style="--c:var(--rk-air)"><ha-icon icon="mdi:lightbulb-on-outline"></ha-icon>${t("Lampe hinzufügen")}</button></div>` : "",
      this._row("Blinken bei", `<div class="chips">${sigChips}</div>`, "Blau = lüften · Orange = schließen · Grün = fertig · Rot = Problem"),
      lights.length && this._admin ? this._row("Ausprobieren", `<button class="btn" data-lighttest="${id}" style="--c:var(--rk-air)"><ha-icon icon="mdi:play"></ha-icon>${t("Test")}</button>`) : "",
      `<div class="hint">${t("Nicht in der Ruhezeit, nicht beim Schlafen mit offenem Fenster und nicht, wenn niemand zu Hause ist. Lampen ohne Farbe blinken einfach hell.")}</div>`,
    ].join(""));
  },

  // 24-h-Balken: 96 Viertelstunden, Höhe = Anteil der Tage mit Anwesenheit
  _presenceBars(arr) {
    if (!Array.isArray(arr) || !arr.length) return this._v("–", true);
    const cells = arr.map((v) => `<i style="height:${Math.max(8, Math.round(v * 100))}%;opacity:${(0.18 + v * 0.82).toFixed(2)}"></i>`).join("");
    return `<div class="pbars" title="${t("Anteil der Tage mit jemand zu Hause")}">${cells}</div>`;
  },

  _presenceText(arr) {
    if (!Array.isArray(arr) || !arr.length) return "";
    const on = arr.map((v, i) => (v >= 0.5 ? i : -1)).filter((i) => i >= 0);
    if (!on.length) return t("keine klare Zeit – meist niemand zu Hause");
    const lab = (i) => `${String(Math.floor(i / 4) % 24).padStart(2, "0")}:${String((i % 4) * 15).padStart(2, "0")}`;
    const a = lab(on[0]);
    const b = lab((on[on.length - 1] + 1) % 96);
    return t("meist {a}–{b} jemand zu Hause", { a, b });
  },
};
