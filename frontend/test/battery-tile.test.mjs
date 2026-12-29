// Batterie in den Karten: Standard nur schwach, auf Wunsch immer.
import { test } from "node:test";
import assert from "node:assert/strict";
globalThis.window = { addEventListener() {}, matchMedia: () => ({ matches: false, addEventListener() {} }) };
globalThis.document = { addEventListener() {}, createElement: () => ({ style: {} }) };
const { rkBattery } = await import("../src/shared.js");
const a = (level, low, show) => ({ battery: { name: "Thermostat", level, low }, settings: show ? { show_battery: show } : {} });

test("volle Batterie nur, wenn „immer“ gewählt ist", () => {
  assert.equal(rkBattery(a(80, false)), null);
  assert.equal(rkBattery(a(80, false, "low")), null);
  assert.equal(rkBattery(a(80, false, "always")).icon, "mdi:battery-80");
  assert.equal(rkBattery(a(80, false), true).icon, "mdi:battery-80"); // show: [battery] an der Karte
});
test("schwache Batterie immer, Randwerte haben gültige Symbole, ohne Sensor nichts", () => {
  assert.equal(rkBattery(a(12, true)).low, true);
  assert.equal(rkBattery(a(100, false, "always")).icon, "mdi:battery");
  assert.equal(rkBattery(a(23, false, "always")).icon, "mdi:battery-20");
  assert.equal(rkBattery({ settings: { show_battery: "always" } }), null);
});
