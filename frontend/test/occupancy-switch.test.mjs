// npm test: Belegt-Symbol folgt dem Raum-Schalter, wenn einer steuert (#123).
import { test } from "node:test";
import assert from "node:assert/strict";

globalThis.HTMLElement = class {};
globalThis.customElements = { get: () => undefined, define: () => {} };
const { rkOccupancy } = await import("../src/shared.js");

test("Schalter aus schlägt „belegt“ vom PC/Melder", () => {
  const o = rkOccupancy({ occupied: true, room_switches: [{ id: "input_boolean.x", name: "Büro belegt", on: false }] });
  assert.equal(o.in, false);
  assert.equal(o.switch, true);
});

test("Schalter an → belegt", () => {
  assert.equal(rkOccupancy({ occupied: false, room_switches: [{ name: "Büro belegt", on: true }] }).in, true);
});

test("ohne Schalter zählt der Melder", () => {
  assert.equal(rkOccupancy({ occupied: true }).in, true);
  assert.equal(rkOccupancy({}), null);
});
