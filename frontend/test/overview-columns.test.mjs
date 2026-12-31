// Feste Spaltenzahl der Übersicht und Ziel/Wunsch auf eigenen Zeilen.
import { test } from "node:test";
import assert from "node:assert/strict";
globalThis.window = { addEventListener() {}, matchMedia: () => ({ matches: false, addEventListener() {} }) };
globalThis.document = { addEventListener() {}, createElement: () => ({ style: {} }) };
globalThis.HTMLElement = class {};
const { rkColumns, rkTargetLines, rkTileName } = await import("../src/cards/overview.js");

test("columns: 1 bis 6, sonst automatisch", () => {
  assert.equal(rkColumns({ columns: 4 }), 4);
  assert.equal(rkColumns({ columns: "3" }), 3);
  assert.equal(rkColumns({ columns: 12 }), 6);
  for (const c of [undefined, null, "", 0, -2, "auto"]) assert.equal(rkColumns({ columns: c }), 0);
  assert.equal(rkColumns(undefined), 0);
  assert.equal(rkColumns({}, { columns: 3 }), 3); // Einstellung der Wohnung
  assert.equal(rkColumns({ columns: 4 }, { columns: 2 }), 4); // Karte geht vor
});
test("Ziel und Wunsch ohne hängenden Trennpunkt", () => {
  assert.equal(rkTargetLines("Zeitplan 23,0° · Wunsch 24,0°"), '<span class="tl1">Zeitplan 23,0°</span><span class="tl1">Wunsch 24,0°</span>');
  assert.equal(rkTargetLines("Ziel 21,0°"), '<span class="tl1">Ziel 21,0°</span>');
  assert.equal(rkTargetLines(""), "");
});

test("Änderung der Darstellung erreicht auch Karten ohne bekannte Wohnung", async () => {
  globalThis.window.dispatchEvent = () => {};
  globalThis.CustomEvent = class {};
  const { rkLayout, rkLayoutRemember, rkLayoutChanged } = await import("../src/rooms.js");
  let columns = 0;
  const hass = { callWS: async () => ({ layout: { columns } }) };
  assert.equal((await rkLayout(hass, null)).columns, 0);
  columns = 4;
  rkLayoutRemember({ columns: 4 }, "W1");
  rkLayoutChanged("W1");
  assert.equal((await rkLayout(hass, null)).columns, 4);
});

test("Kurzname: aus, immer oder nur wenn es eng ist", () => {
  assert.equal(rkTileName("Arbeitszimmer", "", "always"), '<div class="rn">Arbeitszimmer</div>');
  assert.equal(rkTileName("Arbeitszimmer", "Arb.", "off"), '<div class="rn">Arbeitszimmer</div>');
  assert.equal(rkTileName("Arbeitszimmer", "Arb.", "always"), '<div class="rn" title="Arbeitszimmer">Arb.</div>');
  for (const m of ["fit", undefined]) assert.match(rkTileName("Arbeitszimmer", "Arb.", m), /class="voll">Arbeitszimmer<.*class="kurz">Arb\.</);
});
