// Zeitplan-Overlay der Raumkarte (#138): Rechte, Tage, Balken über Mitternacht, Uhr-Symbol.
import { test } from "node:test";
import assert from "node:assert/strict";

globalThis.window = { scrollY: 0, addEventListener() {}, matchMedia: () => ({ matches: false, addEventListener() {} }) };
globalThis.customElements = { define() {}, get() { return null; } };
globalThis.HTMLElement = class { attachShadow() { return {}; } };
globalThis.CustomEvent = class {};
const { schedBars, schedDraft, schedLock, schedToggleDay } = await import("../src/cards/room_schedule.js");
const { RaumklimaMediumCard, RaumklimaCard } = await import("../src/cards/room.js");

test("Ändern nur mit Recht und nur am eigenen Zeitplan", () => {
  const admin = { user: { is_admin: true } }, normal = { user: { is_admin: false } };
  assert.equal(schedLock(admin, { settings: { schedule_source: "own" } }), "");
  assert.match(schedLock(normal, { settings: { schedule_source: "own" } }), /Administrator/);
  assert.equal(schedLock(normal, { settings: { schedule_source: "own", schedule_users: true } }), "");
  assert.match(schedLock(admin, { settings: { schedule_source: "helper" } }), /Helfer/);
  assert.match(schedLock(admin, { settings: { schedule_source: "room:Küche" } }), /von Küche/);
});

test("Tage: leer heißt täglich, der letzte Tag bleibt", () => {
  assert.deepEqual(schedToggleDay([], 6), [0, 1, 2, 3, 4, 5]);
  assert.deepEqual(schedToggleDay([0, 1, 2, 3, 4, 5], 6), []);
  assert.deepEqual(schedToggleDay([2], 2), [2]);
});

test("Fenster über Mitternacht laufen am Folgetag weiter", () => {
  const list = schedDraft([{ days: [6], start: "22:00", end: "06:30", temperature: 17, always: true, sources: ["x"] }]);
  assert.deepEqual(schedBars(list, 6), [[0, 1320, 1440]]);
  assert.deepEqual(schedBars(list, 0), [[0, 0, 390]]);
  assert.deepEqual(schedBars(list, 3), []);
  assert.deepEqual([list[0].always, list[0].sources], [true, ["x"]]);
});

test("Uhr-Symbol ist ab Werk aus", () => {
  const w = (config, s, mon) => RaumklimaCard.prototype._schedWanted.call({ _config: config }, { settings: s }, mon);
  assert.equal(w({}, {}), false);
  assert.equal(w({ show: ["schedule"] }, {}), true);
  assert.equal(w({}, { schedule_button: true }), true);
  assert.equal(w({ show: ["schedule"] }, {}, true), false);
  assert.ok(RaumklimaMediumCard.getConfigForm().schema.at(-1).selector.select.options.some((o) => o.value === "schedule"));
});
