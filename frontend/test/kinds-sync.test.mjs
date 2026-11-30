// #112: Jede Nachrichtenart des Backends braucht ein Etikett in der Karte,
// sonst stürzt der Einstellungen-Tab mit „Konfigurationsfehler“ ab.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { RK_KINDS } from "../src/labels.js";

const CONST = readFileSync(new URL("../../custom_components/raumklima/const.py", import.meta.url), "utf8");
const KIND_VALUES = Object.fromEntries([...CONST.matchAll(/^(KIND_\w+): Final = "(\w+)"/gm)].map((m) => [m[1], m[2]]));
const KINDS_BLOCK = CONST.match(/^KINDS: Final = \[([\s\S]*?)\]/m)[1];
const KINDS = [...KINDS_BLOCK.matchAll(/KIND_\w+/g)].map((m) => KIND_VALUES[m[0]]);

test("alle Backend-Nachrichtenarten haben ein Etikett in der Karte", () => {
  assert.ok(KINDS.length >= 10);
  for (const k of KINDS) assert.ok(RK_KINDS[k], `RK_KINDS fehlt: ${k}`);
});

test("Auswahl im Optionsdialog kennt alle Nachrichtenarten", () => {
  for (const lang of ["de", "en", "fr"]) {
    const tr = JSON.parse(readFileSync(new URL(`../../custom_components/raumklima/translations/${lang}.json`, import.meta.url), "utf8"));
    for (const k of KINDS) assert.ok(tr.selector.kind.options[k], `${lang}: selector.kind.options.${k} fehlt`);
  }
});
