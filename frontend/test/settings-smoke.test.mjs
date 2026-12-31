import { readFileSync } from "node:fs";
// Rauchtest für die Einstellungen-Karte: Sie muss ohne Browser HTML liefern.
// Der DOM-Ersatz gibt bei querySelectorAll eine Liste zurück (wie im Browser) –
// so fliegt auf, wenn ein einzelnes Element über $() geholt wird: `$("#x").addEventListener`
// wirft dann, und die Karte bricht im Browser mit „Konfigurationsfehler" ab.
import { test } from "node:test";
import assert from "node:assert/strict";

const fakeEl = () => ({
  style: {},
  dataset: {},
  files: [],
  value: "",
  classList: { add() {}, remove() {}, toggle() {}, contains: () => false },
  addEventListener() {},
  removeEventListener() {},
  appendChild() {},
  remove() {},
  click() {},
  setAttribute() {},
  getAttribute: () => null,
  focus() {},
});

globalThis.window = {
  scrollY: 0,
  addEventListener() {},
  scrollTo() {},
  location: { pathname: "/", origin: "http://localhost" },
  history: { pushState() {} },
  matchMedia: () => ({ matches: false, addEventListener() {} }),
};
globalThis.document = {
  createElement: () => fakeEl(),
  body: fakeEl(),
  documentElement: { style: {} },
  addEventListener() {},
};
globalThis.localStorage = { getItem: () => null, setItem() {}, removeItem() {} };
globalThis.history = window.history;
globalThis.customElements = { define() {}, get() { return null; } };
globalThis.HTMLElement = class {
  constructor() { this.style = {}; }
  attachShadow() {
    this.shadowRoot = {
      innerHTML: "",
      // Wichtig: Listen, keine Einzelelemente
      querySelectorAll: () => [],
      querySelector: () => null,
      getElementById: () => null,
      addEventListener() {},
    };
    return this.shadowRoot;
  }
  getRootNode() { return document; }
  dispatchEvent() {}
  addEventListener() {}
};
globalThis.CustomEvent = class {
  constructor(type, options) { this.type = type; this.detail = options?.detail; }
};

const { RaumklimaSettingsCard } = await import("../src/cards/settings.js");
const { BindMethods } = await import("../src/cards/settings/bind.js");
const { setLang, rkRooms, rkIssueList } = await import("../src/shared.js");

const config = {
  hub: { entry_id: "hub1", options: {}, state: { stage: "home", persons: [], issues: [], sleep: {} } },
  rooms: [
    {
      entry_id: "room1",
      title: "Testraum",
      options: { name: "Testraum", trv: "climate.test", windows: [], schedules: [], presence_sensors: [] },
      setback_short: 18,
      setback_long: 16,
      comfort_temperature: 20,
    },
  ],
  homes: [{ entry_id: "hub1", name: "Test", default: true, dashboard: "raumklima", rooms: ["room1"] }],
  dashboards: [],
  kinds: [],
  choices: { notify: [], persons: [], zones: [], weather: [], calendars: [], signals: [], lights: [], mail: [], presence: [], states: [] },
  admin: true,
};

const hass = {
  language: "de",
  locale: { language: "de", number_format: "language" },
  user: { is_admin: true },
  states: {
    "climate.test": {
      entity_id: "climate.test",
      state: "heat",
      attributes: {
        current_temperature: 20.5,
        temperature: 21,
        settings: { name: "Testraum", trv: "climate.test", windows: [], schedules: [] },
        plan: {},
      },
      last_changed: new Date().toISOString(),
      last_updated: new Date().toISOString(),
    },
  },
  entities: {},
  devices: {},
  areas: {},
  floors: {},
  callWS: async (msg) => (msg.type === "raumklima/config" ? config : {}),
  callService: async () => {},
  formatEntityState: () => "x",
};

test("Einstellungen-Karte rendert", () => {
  setLang(hass);
  const card = new RaumklimaSettingsCard();
  card.setConfig({ type: "custom:raumklima-settings-card" });
  card._hass = hass;
  card._cfg = config;
  card._rooms = rkRooms(hass, "", null);
  card._render();
  const html = card.shadowRoot.innerHTML;
  assert.ok(html.length > 2000, "HTML zu kurz");
  assert.match(html, /Allgemein|Erste Schritte/);
});

const fixture = JSON.parse(readFileSync(new URL("./fixture.json", import.meta.url), "utf8"));
const STYLES_SRC = readFileSync(new URL("../src/styles.js", import.meta.url), "utf8");

function makeRoom(change = () => {}, general = false, nav2 = false) {
  const fhass = { ...hass, states: fixture.states, entities: fixture.entities, config: {} };
  setLang(fhass);
  const card = new RaumklimaSettingsCard();
  card.setConfig({ type: "custom:raumklima-settings-card" });
  card._hass = fhass;
  card._cfg = structuredClone(fixture.ws["raumklima/config"]);
  card._cfg.hub.defaults = { cold_snap_temp: card._cfg.hub.options.cold_snap_temp, frost_floor: card._cfg.hub.options.frost_floor };
  const ro = card._cfg.rooms[0].options;
  card._cfg.room_defaults = { window_open_delay: ro.window_open_delay, window_close_delay: ro.window_close_delay };
  card._rooms = rkRooms(fhass, "", null);
  card._nav2 = nav2;
  if (nav2) card._section = general ? "home" : "rooms";
  card._tab = general ? "general" : nav2 ? "general" : card._rooms[0].id;
  change(card);
  card._render();
  return card;
}

function renderRoom(change = () => {}, general = false, nav2 = false) {
  return makeRoom(change, general, nav2).shadowRoot.innerHTML;
}

test("Zeitplan: aufgeklappte Zeitfenster bleiben beim Neuzeichnen offen", () => {
  const card = makeRoom((c) => {
    c._cfg.rooms[0].options.schedules = [
      { days: [], start: "06:00", end: "08:00", temperature: 21 },
      { days: [], start: "12:00", end: "14:00", temperature: 20 },
      { days: [], start: "17:00", end: "19:00", temperature: 22 },
      { days: [], start: "21:00", end: "23:00", temperature: 19 },
    ];
  });
  assert.match(card.shadowRoot.innerHTML, /<details class="sched-collapse"[^>]*>/);
  assert.doesNotMatch(card.shadowRoot.innerHTML, /<details class="sched-collapse"[^>]* open/);
  card._schedOpen.set(card._rooms[0].attrs.settings.entry_id, true);
  card._render();
  assert.match(card.shadowRoot.innerHTML, /<details class="sched-collapse"[^>]* open/);
  card._render();
  assert.match(card.shadowRoot.innerHTML, /<details class="sched-collapse"[^>]* open/);
});

test("Übersicht warnt, wenn die Anwesenheits-Temperatur nur PIR-Melder hat (#120)", () => {
  const patch = (c, pir) => {
    const o = c._cfg.rooms[0].options;
    o.presence_target = 23;
    o.presence_pir = pir;
    c._hass.states["climate.bad"].attributes.settings.presence_sensors = { "input_boolean.buero": "pir" };
    c._hass.states["climate.bad"].attributes.occupied = true;
  };
  const html = renderRoom((c) => patch(c, false));
  assert.match(html, /Präsenzstatus/);
  assert.match(html, /greift nicht: Die eingetragenen Melder zählen nur als Bewegung/);
  // Mit „auch Bewegungsmelder“ zählt der PIR und der Hinweis verschwindet.
  assert.doesNotMatch(renderRoom((c) => patch(c, true)), /greift nicht: Die eingetragenen Melder/);
});

test("Raum-Regelung zeigt Frostschutz", () => {
  const html = renderRoom();
  assert.match(html, /Frostschutz/);
  assert.match(html, /data-key="frost_temperature"/);
});

test("Raum-Einstellungen: jeder Stepper hat Schritt > 0 und Minimum < Maximum", () => {
  const html = renderRoom();
  const steppers = [...html.matchAll(/data-key="([a-z_0-9]+)" data-step="([^"]*)" data-min="([^"]*)" data-max="([^"]*)"/g)];
  assert.ok(steppers.length > 6, "zu wenige Stepper gefunden");
  for (const [, key, step, min, max] of steppers) {
    assert.ok(parseFloat(step) > 0, `${key}: Schritt ${step}`);
    assert.ok(parseFloat(min) < parseFloat(max), `${key}: ${min} … ${max}`);
  }
  const cap = steppers.find((s) => s[1] === "mold_cap");
  assert.deepEqual(cap.slice(2), ["0.5", "0", "6"]);
});

test("Raum-Einstellungen: keine Zeile steckt im Kleingedruckten einer anderen", () => {
  const html = renderRoom();
  assert.doesNotMatch(html, /<small>(?:(?!<\/small>)[\s\S])*class="row"/);
  assert.match(html, /Nachtabsenkung/);
  assert.doesNotMatch(html, /Nachtabsendung/);
});

test("Boost-Zeilen stehen zusammen", () => {
  const html = renderRoom();
  const pos = ["Wärmer für kurze Zeit (Boost)", "Dauer des Boosts", "Zeitplan überschreiben", "Boost für"].map((x) => html.indexOf(x));
  assert.ok(pos.every((p) => p > 0), "Zeile fehlt");
  assert.deepEqual([...pos].sort((a, b) => a - b), pos);
});

const folds = (html) => [...html.matchAll(/<details class="adv more" data-more="([^"]+)" data-open="(\d)"( open)?>/g)].map((m) => ({ id: m[1], open: m[2] === "1" && !!m[3] }));

test("Aufklapper: zu im Standard, auf bei Abweichung, alle auf in der Profi-Ansicht", () => {
  const plain = folds(renderRoom());
  assert.ok(plain.length >= 6, `nur ${plain.length} Aufklapper im Raum`);
  assert.ok(plain.every((f) => !f.open), "im Standard muss alles zu sein: " + JSON.stringify(plain.filter((f) => f.open)));

  const changed = folds(renderRoom((card) => { card._cfg.rooms[0].options.mold_cap = 4; }));
  assert.ok(changed.find((f) => f.id.startsWith("mold-more")).open, "abweichender Deckel muss sichtbar sein");
  assert.ok(!changed.find((f) => f.id.startsWith("win-more")).open);

  const pro = folds(renderRoom((card) => { card._pro = true; }));
  assert.ok(pro.every((f) => f.open), "Profi-Ansicht klappt alles auf");

  const user = folds(renderRoom((card) => { card._pro = false; card._moreOpen = new Map([[`win-more:${card._tab}`, true]]); }));
  assert.ok(user.find((f) => f.id.startsWith("win-more")).open, "vom Nutzer geöffnet bleibt offen");
});

test("Aufklapper Allgemein: Abweichung vom Standard öffnet nur die betroffene Gruppe", () => {
  const plain = folds(renderRoom(() => {}, true));
  assert.ok(plain.length >= 6, `nur ${plain.length} Aufklapper in Allgemein`);
  const open = folds(renderRoom((card) => { card._cfg.hub.options.frost_floor = 9; }, true)).filter((f) => f.open).map((f) => f.id);
  assert.ok(open.includes("seas-more:hub"), JSON.stringify(open));
});

test("Jede Einstellung bleibt vorhanden (nichts ging beim Umsortieren verloren)", () => {
  const room = renderRoom((card) => { card._pro = true; });
  for (const label of ["Wunschtemperatur", "Vorheizen", "Nachtabsenkung", "Sonnenseite", "Sonne kommt aus", "Schimmelschutz", "Höchstens anheben um", "Bauart",
    "Pause nach", "Weiter nach", "Schlafen bei offenem Fenster", "Kontakte", "Max. Abkühlung beim Lüften", "Mindestdauer Lüften", "Dauerlüftung ab",
    "Gewohntes Lüften erkennen", "Zeitplan von", "Außerhalb der Zeitfenster", "Boost für", "Schnellere Abfrage", "Antwortzeit des Geräts", "Kalibrierung", "Übertragung", "Höchstens je Tag"]) {
    assert.ok(room.includes(`>${label}`), `Raum: „${label}" fehlt`);
  }
  const general = renderRoom((card) => { card._pro = true; }, true);
  for (const label of ["Wer wohnt hier?", "Anwesenheit aus", "Arbeitsplätze", "Urlaub automatisch ab", "Präsenzmelder zählen", "Homeoffice-Fenster", "Kalender", "Nachtruhe über Entität",
    "Betriebsart", "Heizgrenze", "Heizsaison", "Kälteeinbruch unter", "Sicherung", "Sommerpflege Ventile", "Ruhezeit", "Wochenende bis", "Nachtlüften", "Zeiten lernen", "Schichtdienst",
    "Feiertage", "Schlaf-Signale", "Absenkwert nachts", "Name der Wohnung", "Bauart", "Wetterquelle", "Dashboard", "Standort der Wohnung", "PDF-Berichte", "PDF per E-Mail",
    "Wärmemenge im Bericht", "Heizkosten pro Jahr", "Lüfthinweise von", "Sturm- und Regenwarnung", "… Böen ab", "Erinnern alle", "Fehler auch in der HA-Glocke"]) {
    assert.ok(general.includes(`>${label}`), `Allgemein: „${label}" fehlt`);
  }
});

test("Neue Navigation: Bereiche, Räume-Liste und Raumdetails", () => {
  const list = renderRoom(() => {}, false, true);
  for (const id of ["home", "rooms", "presence", "energy", "notify", "display", "system"]) {
    assert.match(list, new RegExp(`data-section="${id}"`), `Bereich ${id} fehlt`);
  }
  assert.match(list, /class="roomgrid"/);
  assert.match(list, /Bad/);

  const detail = renderRoom((card) => { card._tab = card._rooms[0].id; }, false, true);
  assert.match(detail, /Wunschtemperatur/);
  assert.match(detail, /data-section="rooms"/);
  assert.match(detail, /class="roomhead"/);
  assert.match(detail, /<small>Raum<\/small><b>Bad<\/b>/);

  const home = renderRoom(() => {}, true, true);
  assert.match(home, /Erste Schritte/);
  assert.match(home, /Wohnung/);

  const presence = renderRoom((card) => { card._section = "presence"; }, true, true);
  assert.match(presence, /Wer wohnt hier\?/);
});

test("Bereiche enthalten genau ihre Gruppen", () => {
  const energy = renderRoom((card) => { card._section = "energy"; }, true, true);
  assert.match(energy, /Energie & Tarife/);
  assert.match(energy, /Wetter/);
  assert.match(energy, /Heizsaison & Heizgrenze/);
  assert.doesNotMatch(energy, /Gesundheit der Heizung/);

  const system = renderRoom((card) => { card._section = "system"; }, true, true);
  assert.match(system, /Gesundheit der Heizung/);
  assert.match(system, /Erweitert/);
  assert.doesNotMatch(system, /Heizsaison & Heizgrenze/);

  const display = renderRoom((card) => { card._section = "display"; card._layout = { order: [], hidden: [], size: {}, color: {}, short: { [card._rooms[0].id]: "Bd" }, columns: 4 }; }, true, true);
  assert.match(display, /class="on" data-lcolumns="4"/);
  assert.match(display, /data-lshort="[^"]+" value="Bd"/);
  assert.doesNotMatch(display, /Gesundheit der Heizung/);

  const home = renderRoom((card) => { card._section = "home"; }, true, true);
  assert.match(home, /Erste Schritte/);
  assert.match(home, /Lernen & Warum/);

  const notify = renderRoom((card) => { card._section = "notify"; }, true, true);
  assert.match(notify, /Wer bekommt was/);
  assert.match(notify, /Benachrichtigungen allgemein/);

  const classic = renderRoom(() => {}, true, false);
  assert.doesNotMatch(classic, />Alle Räume auf einen Blick</);
});

test("Wohnungen je Empfänger: pro Wohnung wählbar", () => {
  const html = renderRoom((card) => {
    const berlin = card._cfg.homes[0];
    card._cfg.hub.entry_id = "hub1";
    card._cfg.homes = [
      { ...berlin, entry_id: "hub1", name: "Berlin", recipients: { "notify.handy_a": ["health"], "notify.handy_c": ["vent_open"] } },
      { entry_id: "hub2", name: "Musterstadt", default: false, dashboard: "", rooms: [], recipients: { "notify.handy_a": ["health"], "notify.handy_b": ["health"] } },
    ];
    card._cfg.hub.options.recipients = card._cfg.homes[0].recipients;
    card._section = "notify";
  }, true, true);
  assert.match(html, /Wohnungen je Empfänger/);
  assert.match(html, /data-recipient-home="notify\.handy_c" data-home-id="hub1"/);
  assert.match(html, /data-recipient-home="notify\.handy_c" data-home-id="hub2"/);
  assert.match(html, /data-recipient-home="notify\.handy_b" data-home-id="hub1"/);
  assert.match(html, /alle Wohnungen/);
  assert.match(html, /1 von 2 Wohnungen/);
});

test("Wohnungen je Empfänger: Klick schreibt in die gewählte Wohnung", async () => {
  const card = makeRoom((c) => {
    const berlin = c._cfg.homes[0];
    c._cfg.homes = [
      { ...berlin, name: "Berlin", recipients: { "notify.handy_c": ["vent_open"] } },
      { entry_id: "hub2", name: "Musterstadt", default: false, dashboard: "", rooms: [], recipients: {} },
    ];
    c._cfg.hub.options.recipients = c._cfg.homes[0].recipients;
  }, true, true);
  let saved = null;
  card._setHubAt = async (home, changes) => { saved = { home, changes }; };
  BindMethods._bind.call(card);
  const handler = card._handlers.find((h) => h.type === "click" && h.sel === "[data-recipient-home]");
  await handler.make({ dataset: { homeId: "hub2", recipientHome: "notify.handy_c" } })();
  assert.equal(saved.home, "hub2");
  assert.deepEqual(saved.changes.recipients["notify.handy_c"], ["vent_open"]);
});

test("Quelle hinzufügen: liest die Auswahl neben dem Knopf und löst den Fokus", () => {
  let saved = null;
  let blurred = false;
  const select = { value: "climate.ac", blur() { blurred = true; } };
  const row = { querySelector: (sel) => (sel === "select" ? select : null) };
  const button = { dataset: { srcadd: "room1" }, closest: (sel) => (sel === ".addrow" ? row : null) };
  const card = {
    shadowRoot: { querySelectorAll: () => [], querySelector: () => null, getElementById: () => null, addEventListener() {} },
    _handlers: [],
    _delegate() {},
    _addSelect: BindMethods._addSelect,
    _addPick: BindMethods._addPick,
    _hass: { callWS: async () => ({}) },
    _cfg: { choices: { climate: [{ id: "climate.ac", name: "Klima" }] } },
    _flash() { throw new Error("kein Fehler erwartet"); },
    _st: () => ({ attributes: { hvac_modes: ["heat", "cool"] } }),
    _name: () => "Klima",
    _srcList: () => [],
    _setRoom(id, changes, delay) { saved = { id, changes, delay }; },
  };
  BindMethods._bind.call(card);
  const handler = card._handlers.find((h) => h.type === "click" && h.sel === "[data-srcadd]");
  handler.make(button)();
  assert.equal(blurred, true, "Auswahl muss den Fokus abgeben");
  assert.equal(saved.id, "room1");
  assert.equal(saved.changes.heat_sources[0].entity, "climate.ac");
  assert.equal(saved.changes.heat_sources[0].type, "ac");
  assert.equal(saved.delay, 700);
});

test("#114: Gemerkte Hinzufügen-Auswahl wird nach dem Neuzeichnen wieder angezeigt", () => {
  const sel = { id: "addPres-room1", value: "" };
  const card = {
    _picks: { "addPres-room1": "binary_sensor.fp400" },
    shadowRoot: { querySelectorAll: (s) => (s === ".addrow select" ? [sel] : []) },
    _restorePicks: BindMethods._restorePicks,
  };
  card._restorePicks();
  assert.equal(sel.value, "binary_sensor.fp400");
});

test("Entfeuchter: eigene Ein- und Ausschaltschwelle in den Raumeinstellungen", () => {
  const html = renderRoom((card) => {
    card._cfg.rooms[0].options.dehumidifier_entity = "switch.bad_dehumidifier";
  });
  assert.match(html, /Entfeuchter an ab/);
  assert.match(html, /data-key="dehumidifier_on"/);
  assert.match(html, /data-key="dehumidifier_on" data-step="1" data-min="30" data-max="90" data-val="75"/);
  assert.match(html, /Entfeuchter aus unter/);
  assert.match(html, /data-key="dehumidifier_off" data-step="1" data-min="20" data-max="90" data-val="70"/);
});

test("Gilt für Personen: Auswahl per Dropdown statt aller Chips", () => {
  const card = makeRoom((c) => {
    c._cfg.choices.persons = [{ id: "person.anna", name: "Anna" }, { id: "person.ben", name: "Ben" }];
    c._cfg.choices.room_switches = [{ id: "input_boolean.tv_zdf", name: "TV ZDF" }];
    c._cfg.rooms[0].options.room_persons = ["person.anna"];
  });
  const html = card.shadowRoot.innerHTML;
  assert.match(html, /data-roomperson="person.anna"/, "ausgewählte Person muss entfernbar sein");
  assert.doesNotMatch(html, /data-roomperson="person.ben"/, "nicht ausgewählte Personen dürfen keinen Chip bekommen");
  assert.match(html, /data-roompersonadd=/, "Dropdown zum Hinzufügen fehlt");
  assert.match(html, /TV ZDF/, "Schalter müssen im Dropdown wählbar sein");
  assert.match(html, /optgroup label="Schalter"/, "Schalter brauchen eine eigene Gruppe");
});

test("Entfeuchter: Verzögerung und Strommessung sind einstellbar", () => {
  const card = makeRoom((c) => {
    c._cfg.rooms[0].options.dehumidifier_entity = "switch.bad_dehumidifier";
    c._cfg.rooms[0].options.dehumidifier_delay = 10;
    c._cfg.choices.dehumidifier_power = [{ id: "sensor.bad_power", name: "Bad Strom" }];
    c._cfg.choices.dehumidifier_energy = [{ id: "sensor.bad_energy", name: "Bad Zähler" }];
  });
  const html = card.shadowRoot.innerHTML;
  assert.match(html, /Einschaltverzögerung/);
  assert.match(html, /data-key="dehumidifier_delay" data-step="1" data-min="0" data-max="120" data-val="10"/);
  assert.match(html, /Strommessung \(W\)/);
  assert.match(html, /data-key="dehumidifier_power"/);
  assert.match(html, /Stromzähler \(kWh\)/);
  assert.match(html, /data-key="dehumidifier_energy"/);
});

test("Raum-Unterseiten: Leiste zeigt die Bereiche und blendet die Gruppen passend aus", () => {
  const card = makeRoom(() => {});
  card._nav2 = true;
  card._section = "rooms";
  card._render();
  for (const id of ["overview", "control", "schedule", "windows", "presence", "sources", "devices", "notify", "mold", "learn"]) {
    assert.match(card.shadowRoot.innerHTML, new RegExp(`data-roomtab="${id}"`), `Unterseite ${id} fehlt`);
  }
  const html = card.shadowRoot.innerHTML;
  for (const id of ["overview", "control", "schedule", "windows", "presence", "sources", "devices", "notify", "mold", "learn"]) {
    assert.match(html, new RegExp(`data-room="${id}"`), `Gruppe für ${id} fehlt`);
  }
  assert.match(html, /data-roomtab="overview" class="tab on"|class="tab on" data-roomtab="overview"/);
  assert.match(html, /Wunschtemperatur/);

  card._roomTab = "control";
  card._render();
  assert.match(card.shadowRoot.innerHTML, /data-roomtab="control" class="tab on"|class="tab on" data-roomtab="control"/);
});

test("Raum-Unterseiten: ungespeicherte Werte überleben den Wechsel", () => {
  const card = makeRoom(() => {});
  const id = card._rooms.find((r) => r.id === card._tab).attrs.settings.entry_id;
  card._local[`room:${id}:setback_short`] = 12.5;
  card._roomTab = "control";
  card._render();
  assert.match(card.shadowRoot.innerHTML, /12,5/);
});

test("Raumliste: Warnung und Override-Kennzeichen sind sichtbar", () => {
  const card = makeRoom((c) => {
    c._rooms[0].attrs.settings.changed = ["setback_short"];
    c._cfg.hub.state.issues = [{ entry_id: c._rooms[0].attrs.settings.entry_id, severity: "warn", title: "Test" }];
  }, false, true);
  const html = card.shadowRoot.innerHTML;
  assert.match(html, /class="rchg"/);
  assert.match(html, /mdi:alert-circle/);
});

test("Einstellungs-Herkunft: Raum und Gerät bekommen ein Badge", () => {
  const card = makeRoom((c) => {
    c._rooms[0].attrs.settings.sources = { comfort_temperature: "room", temperature_sensor: "device" };
  });
  const html = card.shadowRoot.innerHTML;
  assert.match(html, /class="src src-room"[^>]*>Raum/);
  assert.match(html, /class="src src-device"[^>]*>Gerät/);
});

test("Für alle Räume: nur sichere Werte wandern", async () => {
  const sent = [];
  const card = new RaumklimaSettingsCard();
  card._rooms = [
    { id: "a", entry_id: "room-a", attrs: { settings: { entry_id: "room-a", sources: { comfort_temperature: "room", trv: "device" } } } },
    { id: "b", entry_id: "room-b", attrs: { settings: { entry_id: "room-b" } } },
    { id: "c", entry_id: "room-c", attrs: { home: "other", settings: { entry_id: "room-c" } } },
  ];
  card._local = {};
  card._cfg = { rooms: [{ entry_id: "room-a", comfort_temperature: 21, options: { trv: "climate.x" } }] };
  card._hass = { callWS: async (m) => { sent.push(m); return {}; } };
  card._flash = () => {};
  card._render = () => {};
  await card._applyToAllRooms("a");
  assert.equal(sent.length, 1);
  assert.equal(sent[0].entry_id, "room-b");
  assert.deepEqual(sent[0].changes, { comfort_temperature: 21 });
});


test("Suche: global über Bereiche und aktuellen Raum", () => {
  const card = makeRoom(() => {});
  const html = card._searchBody("Wunschtemperatur");
  assert.match(html, /class="groups searching"/);
  assert.match(html, /data-g="home"/);
  assert.match(html, /data-g="presence"/);
  assert.match(html, /data-room="control"/);
  card._nav2 = true;
  card._section = "rooms";
  card._tab = card._rooms[0].id;
  card._search = "Wunschtemperatur";
  assert.match(card._bodyHtml(), /class="groups searching"/);
});

test("Suche: Treffer in anderen Räumen werden als Reiter gemeldet", () => {
  const card = makeRoom(() => {});
  card._tab = "nicht-der-aktuelle-raum";
  const old = globalThis.document.createElement;
  globalThis.document.createElement = () => ({
    set innerHTML(value) { this._html = String(value); },
    querySelectorAll() {
      return this._html.includes("Wunschtemperatur")
        ? [{ textContent: "Wunschtemperatur", dataset: { room: "control" } }]
        : [];
    },
  });
  try {
    const hits = card._roomSettingHits("Wunschtemperatur");
    assert.ok(hits.length >= 1);
    assert.equal(hits[0].tab, "control");
  } finally {
    globalThis.document.createElement = old;
  }
});

test("Lange Auswahllisten bekommen ein Suchfeld", () => {
  const card = makeRoom(() => {});
  const items = Array.from({ length: 12 }, (_, i) => ({ id: `entity.${i}`, name: `Entity ${i}` }));
  const html = card._select("hub", "energy_meter", items, "", "– wählen –");
  assert.match(html, /data-selwrap/);
  assert.match(html, /data-selsearch/);
  assert.match(html, /<select/);
});

test("Deep-Link: roomtab springt in Raum und Unterseite", () => {
  const card = makeRoom(() => {});
  const room = card._rooms[0];
  card._goto(`roomtab:${room.id}:windows`);
  assert.equal(card._section, "rooms");
  assert.equal(card._tab, room.id);
  assert.equal(card._roomTab, "windows");
  assert.equal(card._search, "");
});

test("Checkliste: offene Punkte haben einen Deep-Link", () => {
  const card = makeRoom(() => {}, true, true);
  assert.match(card.shadowRoot.innerHTML, /data-goto="group:presence:presence"/);
});

test("Meldung: Issue führt per Klick in den Raum", () => {
  const html = rkIssueList([{ severity: "warn", title: "Test", message: "Bitte prüfen", entry_id: "room1", room: "Testraum" }], false);
  assert.match(html, /data-goto-room="room1"/);
});

test("Suche: Raumbegriff findet alle Räume mit passender Unterseite", () => {
  const card = makeRoom(() => {});
  const html = card._roomSearchBlock("Wunschtemperatur");
  assert.match(html, /data-goto="roomtab:[^"]+:control"/);
  assert.match(html, /Regelung/);
});

test("Raum kopieren: nur sichere Werte wandern in den Zielraum", async () => {
  const sent = [];
  const card = makeRoom(() => {});
  const from = card._rooms[0];
  from.attrs.settings.sources = { comfort_temperature: "room" };
  const target = { id: "ziel", entry_id: "room-ziel", name: "Zielraum", attrs: { home: from.attrs.home, settings: { entry_id: "room-ziel" } }, color: "#4f9dff" };
  card._rooms.push(target);
  card._cfg.rooms.push({ entry_id: "room-ziel", options: {} });
  card._hass.callWS = async (m) => { sent.push(m); return {}; };
  card._flash = () => {};
  card._render = () => {};
  card._copyRoom = from.id;
  assert.match(card._copyRoomHtml(), /data-copyroom-go="[^"]+"/);
  card.shadowRoot = { querySelector: (sel) => (sel === "#copyTarget" ? { value: target.id } : null) };
  sent.length = 0;
  await card._copyRoomGo(from.id);
  const updates = sent.filter((m) => m.type === "raumklima/room/update");
  assert.equal(updates.length, 1);
  assert.equal(updates[0].entry_id, "room-ziel");
  assert.equal(updates[0].changes.comfort_temperature, 22);
  assert.equal(updates[0].changes.trv, undefined);
});

test("Schnell-Override: 2/4/8 Stunden, Party und Pause", () => {
  const card = makeRoom(() => {});
  const html = card._roomOverviewGroup(card._rooms[0]);
  assert.match(html, /data-roomboost="2h"/);
  assert.match(html, /data-roomboost="4h"/);
  assert.match(html, /data-roomboost="8h"/);
  assert.match(html, /data-roomboost="party"/);
  assert.match(html, /data-roomboost="off"/);
});

test("Selbsttest-Knopf ist erreichbar", () => {
  const html = makeRoom(() => {}).shadowRoot.innerHTML;
  assert.match(html, /data-selftest/);
});

test("Raum-Vorlage: Liste und Speichern-Knopf im Dialog", () => {
  const card = makeRoom(() => {});
  card._copyRoom = card._rooms[0].id;
  card._cfg.hub.options.room_templates = [{ name: "Grundlage" }];
  const html = card._copyRoomHtml();
  assert.match(html, /data-template-apply="Grundlage"/);
  assert.match(html, /data-template-save="[^"]+"/);
});

test("#90: Reiter im offenen Einrichtungsassistenten schließt ihn", () => {
  let rendered = 0;
  const card = {
    shadowRoot: { querySelectorAll: () => [], querySelector: () => null, getElementById: () => null, addEventListener() {} },
    _handlers: [],
    _delegate() {},
    _hass: { callWS: async () => ({}) },
    _onboardOpen: true,
    _onboard: { step: 0, roomOnly: true, data: {} },
    _onboardLeave: RaumklimaSettingsCard.prototype._onboardLeave,
    _render() { rendered += 1; },
  };
  BindMethods._bind.call(card);
  for (const [sel, ds] of [["[data-tab]", { tab: "general" }], ["[data-section]", { section: "system" }], ["[data-roomtab]", { roomtab: "overview" }]]) {
    card._onboardOpen = true;
    card._onboard = { step: 0, roomOnly: true, data: {} };
    const h = card._handlers.find((x) => x.type === "click" && x.sel === sel);
    h.make({ dataset: ds })();
    assert.equal(card._onboardOpen, false, `${sel} muss den Assistenten schließen`);
    assert.equal(card._onboard, null);
  }
  assert.ok(rendered >= 3);
});

test("#106: Schnellzugriff springt in der klassischen Ansicht zur passenden Gruppe", () => {
  const card = {
    shadowRoot: { querySelectorAll: () => [], querySelector: (s) => (s === '.grp[data-room="schedule"]' ? { dataset: { g: "heating" } } : null), getElementById: () => null, addEventListener() {} },
    _handlers: [],
    _delegate() {},
    _hass: { callWS: async () => ({}) },
    _nav2: false,
    _group: "room",
    _onboardLeave() {},
    _render() {},
  };
  BindMethods._bind.call(card);
  const h = card._handlers.find((x) => x.type === "click" && x.sel === "[data-roomtab]");
  h.make({ dataset: { roomtab: "schedule" } })();
  assert.equal(card._group, "heating");
  card._nav2 = true;
  card._group = "room";
  h.make({ dataset: { roomtab: "schedule" } })();
  assert.equal(card._group, "room", "neue Ansicht wechselt nur die Unterseite");
  assert.equal(card._roomTab, "schedule");
});

test("#101: Standort und Heizsaison gelten auf dem Handy als breite Werte", () => {
  assert.match(STYLES_SRC, /\.v:not\(\.wide\)/);
});

test("#90: Einrichtungsassistent hat oben ein ×", () => {
  const html = RaumklimaSettingsCard.prototype._onboardHtml.call({
    _onboardOpen: true,
    _onboard: { step: 0, roomOnly: true, data: {} },
    _onboardVisible: RaumklimaSettingsCard.prototype._onboardVisible,
    _onboardField: () => "",
    _rooms: [{}],
  });
  assert.match(html, /class="onbx" data-onbclose/);
});

test("Nur geänderte: zeigt abweichende Werte mit Zurücksetzen-Knopf (2.0.4b20)", () => {
  const all = makeRoom((c) => {
    const ro = c._cfg.rooms[0].options;
    c._cfg.room_defaults = { window_open_delay: (ro.window_open_delay ?? 30) + 10, window_close_delay: ro.window_close_delay };
    c._cfg.rooms[0].options.window_open_delay = ro.window_open_delay ?? 30;
  }).shadowRoot.innerHTML;
  assert.match(all, /data-onlychg/);
  assert.match(all, /data-resetopt="room:[^"]+" data-key="window_open_delay"/);
  assert.doesNotMatch(all, /data-resetopt="room:[^"]+" data-key="window_close_delay"/, "Standardwert: kein Knopf");
  const only = makeRoom((c) => {
    const ro = c._cfg.rooms[0].options;
    c._cfg.room_defaults = { window_open_delay: (ro.window_open_delay ?? 30) + 10, window_close_delay: ro.window_close_delay };
    c._cfg.rooms[0].options.window_open_delay = ro.window_open_delay ?? 30;
    c._onlyChanged = true;
  }).shadowRoot.innerHTML;
  assert.match(only, /data-key="window_open_delay"/);
  assert.doesNotMatch(only, /data-key="window_close_delay"/, "unveränderte Zeile ausgeblendet");
  assert.ok((only.match(/class="row"/g) || []).length < (all.match(/class="row"/g) || []).length);
});

test("Nur geänderte: auch in den allgemeinen Einstellungen (2.0.4b22)", () => {
  const prep = (c) => {
    const ho = c._cfg.hub.options;
    c._cfg.hub.defaults = { cold_snap_temp: (ho.cold_snap_temp ?? 0) + 2, frost_floor: ho.frost_floor };
  };
  for (const nav2 of [false, true]) {
    const all = renderRoom(prep, true, nav2);
    assert.match(all, /data-onlychg/);
    const only = renderRoom((c) => { prep(c); c._onlyChanged = true; }, true, nav2);
    assert.match(only, /data-resetopt="hub" data-key="cold_snap_temp"/);
    assert.doesNotMatch(only, /data-key="frost_floor"/);
  }
});

test("Wartung: Thermostat-Übersicht im System-Bereich (2.0.4b23)", () => {
  const html = renderRoom((c) => { c._section = "system"; }, true, true);
  assert.match(html, /class="devtab"/);
  assert.match(html, /class="devrow"/);
});
