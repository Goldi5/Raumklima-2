// Boost-Menü der großen Raumkarte (#88): öffnet direkt unter dem Kopf, klare Beschriftung,
// Standarddauer nicht doppelt.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

globalThis.window = { scrollY: 0, addEventListener() {}, scrollTo() {}, matchMedia: () => ({ matches: false, addEventListener() {} }) };
globalThis.document = { createElement: () => ({ style: {}, appendChild() {}, click() {}, remove() {} }), body: { appendChild() {} } };
globalThis.customElements = { define() {}, get() { return null; } };
globalThis.HTMLElement = class {
  constructor() { this.style = {}; }
  attachShadow() {
    this.shadowRoot = { innerHTML: "", querySelectorAll: () => [], querySelector: () => null };
    return this.shadowRoot;
  }
  getRootNode() { return null; }
  dispatchEvent() {}
};
globalThis.CustomEvent = class { constructor(type, options) { this.type = type; this.detail = options?.detail; } };

const { setLang } = await import("../src/shared.js");

const { RaumklimaCard } = await import("../src/cards/room.js");

const fixture = JSON.parse(readFileSync(new URL("./fixture.json", import.meta.url), "utf8"));

const extra = { entity_id: "climate.tuer", name: "Raum - Thermostat Tür", available: true, temperature: 17.4, setpoint: 5, valve: 0, sync: "ok", offset: -0.7 };

function render(sel) {
  const hass = {
    language: "de", locale: { language: "de", number_format: "language" }, user: { is_admin: true },
    states: { ...fixture.states }, entities: fixture.entities, devices: {}, areas: {}, floors: {},
    callWS: async () => ({}), callService: async () => {},
  };
  const base = hass.states["climate.bad"];
  hass.states["climate.bad"] = { ...base, attributes: { ...base.attributes, settings: { ...(base.attributes.settings || {}), extra_trvs: [extra] } } };
  setLang(hass);
  const card = new RaumklimaCard();
  card.setConfig({ entity: "climate.bad" });
  card._hass = hass;
  card._devsOpen = true;
  card._devSel = sel;
  card._render();
  return card.shadowRoot.innerHTML;
}

test("Liste bietet jedes Thermostat zum Umschalten an", () => {
  const html = render(null);
  assert.match(html, /data-devsel="main"/);
  assert.match(html, /data-devsel="climate\.tuer"/);
  assert.doesNotMatch(html, /trvnote sel/);
});

test("Auswahl zeigt Werte des Geräts, Raumregler bleibt", () => {
  const html = render("climate.tuer");
  assert.match(html, /trvnote sel/);
  assert.match(html, /17,4°/);
  assert.match(html, /-0,7°/);
  assert.match(html, /class="dial"/);
});

test("Veraltete Auswahl fällt auf den Raum zurück", () => {
  assert.doesNotMatch(render("climate.weg"), /trvnote sel/);
});

function renderWin(attrs, cfg = {}) {
  const hass = {
    language: "de", locale: { language: "de", number_format: "language" }, user: { is_admin: true },
    states: { ...fixture.states }, entities: fixture.entities, devices: {}, areas: {}, floors: {},
    callWS: async () => ({}), callService: async () => {},
  };
  const base = hass.states["climate.bad"];
  hass.states["climate.bad"] = { ...base, attributes: { ...base.attributes, window_open: false, ...attrs } };
  setLang(hass);
  const card = new RaumklimaCard();
  card.setConfig({ entity: "climate.bad", ...cfg });
  card._hass = hass;
  card._render();
  return card.shadowRoot.innerHTML;
}

test("Fenster-Knopf nur, wenn im Raum eingeschaltet (#133)", () => {
  assert.doesNotMatch(renderWin({ window_button: false }), /data-winset/);
  assert.match(renderWin({ window_button: true }), /data-winset/);
});

test("Meldet der Kontakt offen, bietet der Knopf „Kontakt defekt“ an", () => {
  assert.match(renderWin({ window_button: true, window_open: true, window_contact_open: true }), /defekt oder leer/);
  // Von Hand offen, Kontakt zu: normaler Knopf
  assert.doesNotMatch(renderWin({ window_button: true, window_open: true, window_manual: true, window_contact_open: false }), /defekt oder leer/);
  // Von Hand offen und Kontakt offen: Tipp beendet beides, also „defekt“-Hinweis
  assert.match(renderWin({ window_button: true, window_open: true, window_manual: true, window_contact_open: true }), /defekt oder leer/);
  assert.match(renderWin({ window_button: true, window_contact_open: true, window_contact_ignored: true }), /Kontakt wird ignoriert/);
});

test("#136: Geschätztes Fenster lässt sich auch ohne aktivierten Fenster-Knopf schließen", () => {
  const draw = (attrs, Card = RaumklimaCard, variant) => {
    const base = fixture.states["climate.bad"];
    const hass = {
      language: "de", locale: { language: "de", number_format: "language" }, user: { is_admin: true },
      states: { ...fixture.states, "climate.bad": { ...base, attributes: { ...base.attributes, window_button: false, ...attrs } } },
      entities: fixture.entities, devices: {}, areas: {}, floors: {}, callWS: async () => ({}), callService: async () => {},
    };
    setLang(hass);
    const card = new Card();
    card.setConfig({ entity: "climate.bad", ...(variant ? { variant } : {}) });
    card._hass = hass;
    card._render();
    return card.shadowRoot.innerHTML;
  };
  for (const variant of [undefined, "medium"]) {
    assert.match(draw({ window_open: true, window_virtual: true }, RaumklimaCard, variant), /data-winset/);
    assert.doesNotMatch(draw({ window_open: false, window_virtual: false }, RaumklimaCard, variant), /data-winset/);
  }
});
