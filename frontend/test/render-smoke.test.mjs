// Rauchtest: Die Raumkarte muss für jeden Zustand HTML liefern.
// Läuft ohne Browser (kleiner DOM-Ersatz) – findet Tippfehler wie ein nicht
// importiertes `esc`, durch das eine Karte komplett verschwindet.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

// --- Minimaler DOM-Ersatz, bevor die Module geladen werden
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

const { RaumklimaCard, RaumklimaMediumCard } = await import("../src/cards/room.js");
const { setLang } = await import("../src/shared.js");

const fixture = JSON.parse(readFileSync(new URL("./fixture.json", import.meta.url), "utf8"));

function render(attributes, overrides = {}, config = {}) {
  const hass = {
    language: "de",
    locale: { language: "de", number_format: "language" },
    user: { is_admin: true },
    states: { ...fixture.states },
    entities: fixture.entities,
    devices: {},
    areas: {},
    floors: {},
    callWS: async () => ({}),
    callService: async () => {},
  };
  const base = hass.states["climate.bad"];
  hass.states["climate.bad"] = { ...base, ...overrides, attributes: { ...base.attributes, ...attributes } };

  setLang(hass);
  const card = new RaumklimaCard();
  card.setConfig({ entity: "climate.bad", ...config });
  card._hass = hass;
  card._render();
  return card.shadowRoot.innerHTML;
}

test("Raumkarte rendert mit Batterie und Abgleich", () => {
  const html = render({
    battery: { name: "Bad - Temperatur und Luftfeuchte", level: 12, low: true },
    offset_auto: -2.4,
    calibration_mode: "target",
    trv_target: 15.5,
    temperature: 18.0,
  });
  assert.ok(html.length > 2000, "HTML zu kurz");
  assert.match(html, /Batterie/);
  assert.doesNotMatch(html, /konnte nicht gezeichnet/);
});

test("Raumkarte zeigt den laufenden Entfeuchter als Chip", () => {
  const on = render({ dehumidifier_entity: "switch.bad_dehumidifier", dehumidifier_state: "on", dehumidifier_active: true });
  assert.match(on, /Entfeuchter läuft/);
  assert.match(on, /mdi:air-humidifier/);
  assert.doesNotMatch(render({ dehumidifier_entity: "switch.bad_dehumidifier", dehumidifier_state: "off", dehumidifier_active: false }), /Entfeuchter läuft/);
  assert.match(render({ dehumidifier_entity: "switch.bad_dehumidifier", dehumidifier_state: "on", dehumidifier_active: true, dehumidifier_maxed: true }), /Entfeuchter läuft ohne Besserung/);
});

test("Raumkarte rendert als Überwachungsraum", () => {
  const html = render({ monitor: true, temperature: null, wish: null });
  assert.ok(html.length > 1000);
  assert.doesNotMatch(html, /konnte nicht gezeichnet/);
});

test("Raumkarte rendert mit offenem Fenster und Boost", () => {
  const html = render({ window_open: true, window_open_since: new Date().toISOString(), boost_until: null, ventilation: "please_close" });
  assert.ok(html.length > 2000);
  assert.doesNotMatch(html, /konnte nicht gezeichnet/);
});

test("Mittlere Raumkarte rendert kompakt ohne Regler und Boost-Auswahl", () => {
  const html = render({ humidity_sensor: true, current_humidity: 61, valve_position: 32, outdoor_temperature: 7.4 }, {}, { variant: "medium" });
  assert.match(html, /class="rcard medium/);
  assert.match(html, /class="mmain"/);
  assert.match(html, /data-step="0.5"/);
  assert.doesNotMatch(html, /class="dial"/);
  assert.doesNotMatch(html, /data-boostopen/);
  assert.doesNotMatch(html, /konnte nicht gezeichnet/);

  const card = new RaumklimaMediumCard();
  card.setConfig({ entity: "climate.bad" });
  assert.equal(card._config.variant, "medium");
  assert.equal(card.getCardSize(), 3);
});

test("Mittlere Karte nimmt eine Handverstellung zurück (#119)", () => {
  const html = render({ wish: 18, comfort_temperature: 22 }, {}, { variant: "medium" });
  assert.match(html, /class="mactions"/);
  assert.match(html, /data-resume/);
  assert.match(html, /Handverstellt · zurück auf 22,0 °C/);
  // Ohne Abweichung kein Knopf
  assert.doesNotMatch(render({ wish: 22, comfort_temperature: 22 }, {}, { variant: "medium" }), /data-resume/);
  // Laufende Handverstellung: „Zeitplan fortsetzen“ statt „Handverstellt“
  const settings = { ...fixture.states["climate.bad"].attributes.settings, schedules: [{}] };
  const ov = render({ wish: 20, override_until: new Date(Date.now() + 3600e3).toISOString(), settings }, {}, { variant: "medium" });
  assert.match(ov, /Zeitplan fortsetzen/);
});
