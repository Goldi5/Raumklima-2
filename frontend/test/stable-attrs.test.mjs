// Einstellungsseite: Messwerte allein lösen kein sofortiges Neuzeichnen aus.
import { test } from "node:test";
import assert from "node:assert/strict";

globalThis.window = { scrollY: 0, addEventListener() {}, matchMedia: () => ({ matches: false, addEventListener() {} }) };
const { rkStableAttrs } = await import("../src/shared.js");

test("Messwerte ändern die Signatur nicht, Einstellungen schon", () => {
  const a = { current_temperature: 19.6, valve_position: 25, window_button: true, settings: { comfort_temperature: 21, rf_per_day: 14 } };
  const b = { ...a, current_temperature: 19.7, valve_position: 30, settings: { ...a.settings, rf_per_day: 15 } };
  assert.equal(JSON.stringify(rkStableAttrs(a)), JSON.stringify(rkStableAttrs(b)));
  const c = { ...a, settings: { ...a.settings, comfort_temperature: 22 } };
  assert.notEqual(JSON.stringify(rkStableAttrs(a)), JSON.stringify(rkStableAttrs(c)));
});
