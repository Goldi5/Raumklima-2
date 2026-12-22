// Beta „Neue Einstellungsseite“: Standard bleibt die bisherige Ansicht, der Schalter wechselt sie je Wohnung.
import { test } from "node:test";
import assert from "node:assert/strict";

const store = new Map();
globalThis.localStorage = { getItem: (k) => (store.has(k) ? store.get(k) : null), setItem: (k, v) => store.set(k, v), removeItem: (k) => store.delete(k) };
globalThis.window = { addEventListener() {}, removeEventListener() {}, dispatchEvent() {}, matchMedia: () => ({ matches: false }) };
globalThis.customElements = { define() {}, get() { return null; } };
globalThis.HTMLElement = class {};
globalThis.CustomEvent = class {};

const { RaumklimaSettingsNeuCard } = await import("../src/cards/settings_neu.js");
const card = (home, layout) => Object.assign(new RaumklimaSettingsNeuCard(), { _homeId: () => home, _layout: layout });

test("ohne Schalter bleibt die bisherige Ansicht", () => {
  assert.equal(card("a", null)._nActive(), false);
  assert.equal(card("a", { order: [] })._nActive(), false);
});

test("der Schalter gilt je Wohnung und wird bis zum Laden gemerkt", () => {
  assert.equal(card("a", { beta_settings: true })._nActive(), true);
  assert.equal(card("a", null)._nActive(), true);
  assert.equal(card("b", null)._nActive(), false);
  assert.equal(card("a", { beta_settings: false })._nActive(), false);
  assert.equal(card("a", null)._nActive(), false);
  assert.equal(card(null, null)._nActive(), false);
});

test("Darstellung einer anderen Wohnung kommt nicht verspätet an", async () => {
  const wait = {};
  const c = card("alt", null);
  c._hass = { callWS: ({ home }) => new Promise((r) => { wait[home] = r; }) };
  c._render = () => {};
  c._loadLayout();
  c._homeId = () => "neu";
  c._loadLayout();
  wait.neu({ layout: { order: ["n"] } });
  wait.alt({ layout: { order: ["a"] } });
  await new Promise((r) => setTimeout(r, 10));
  assert.deepEqual(c._layout.order, ["n"]);
});
