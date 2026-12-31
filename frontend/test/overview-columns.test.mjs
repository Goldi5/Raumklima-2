// Feste Spaltenzahl der Übersicht und Ziel/Wunsch auf eigenen Zeilen.
import { test } from "node:test";
import assert from "node:assert/strict";
globalThis.window = { addEventListener() {}, matchMedia: () => ({ matches: false, addEventListener() {} }) };
globalThis.document = { addEventListener() {}, createElement: () => ({ style: {} }) };
globalThis.HTMLElement = class {};
const { rkColumns, rkTargetLines } = await import("../src/cards/overview.js");

test("columns: 1 bis 6, sonst automatisch", () => {
  assert.equal(rkColumns({ columns: 4 }), 4);
  assert.equal(rkColumns({ columns: "3" }), 3);
  assert.equal(rkColumns({ columns: 12 }), 6);
  for (const c of [undefined, null, "", 0, -2, "auto"]) assert.equal(rkColumns({ columns: c }), 0);
  assert.equal(rkColumns(undefined), 0);
});
test("Ziel und Wunsch ohne hängenden Trennpunkt", () => {
  assert.equal(rkTargetLines("Zeitplan 23,0° · Wunsch 24,0°"), '<span class="tl1">Zeitplan 23,0°</span><span class="tl1">Wunsch 24,0°</span>');
  assert.equal(rkTargetLines("Ziel 21,0°"), '<span class="tl1">Ziel 21,0°</span>');
  assert.equal(rkTargetLines(""), "");
});
