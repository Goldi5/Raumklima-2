// #131: Lüft-Ergebnis auf der großen Raumkarte
import { test } from "node:test";
import assert from "node:assert/strict";
import { rkAiringEffect, setLang } from "../src/shared.js";

setLang({ language: "de", locale: { language: "de" } });
const now = Date.parse("2026-12-17T15:40:00Z");

test("Ergebnis wird gezeigt und läuft nach 6 h ab", () => {
  const a = { airing_effect: { verdict: "good", before: 10.4, after: 9.0, rh_before: 57, rh_after: 60, at: "2026-12-17T15:30:00Z" } };
  const html = rkAiringEffect(a, now);
  assert.match(html, /1,4 g\/m³ Wasser/);
  assert.match(html, /57 → 60 %/);
  assert.equal(rkAiringEffect(a, now + 7 * 3600 * 1000), "");
});

test("Wartet auf die Messung", () => {
  assert.match(rkAiringEffect({ airing_check_at: "2026-12-17T15:59:00Z" }, now), /Lüft-Ergebnis um/);
  assert.equal(rkAiringEffect({}, now), "");
});

test("Schnitt der letzten 30 Tage ab drei Messungen", () => {
  const e = { verdict: "good", before: 10.4, after: 9.0, at: "2026-12-17T15:30:00Z" };
  assert.match(rkAiringEffect({ airing_effect: e, airing_stats: { n: 5, gain: 1.2, minutes: 8, days: 30 } }, now), /im Schnitt 1,2 g\/m³ in 8 min · 5×/);
  assert.doesNotMatch(rkAiringEffect({ airing_effect: e, airing_stats: null }, now), /im Schnitt/);
});
