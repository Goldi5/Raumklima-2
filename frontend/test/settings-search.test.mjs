// #116: Freitextsuche „Büro EG Temperatur ändern“.
import test from "node:test";
import assert from "node:assert/strict";
import { rkParseSearch, rkSearchMatch } from "../src/cards/settings/const.js";

const rooms = [{ id: "a", name: "Büro" }, { id: "b", name: "Büro EG" }, { id: "c", name: "Bad" }];

test("Raumname wird erkannt, der längste gewinnt", () => {
  const p = rkParseSearch("Büro EG Temperatur ändern", rooms);
  assert.equal(p.room.id, "b");
  assert.deepEqual(p.terms, ["temperatur"]);
});

test("Füllwörter fallen weg, Alltagswörter werden übersetzt", () => {
  assert.deepEqual(rkParseSearch("wo stelle ich die Nachtabsenkung ein", rooms).terms, ["absenkung"]);
  assert.ok(rkParseSearch("Bad Heizplan", rooms).terms.includes("zeitplan"));
  assert.equal(rkParseSearch("Bad Heizplan", rooms).room.id, "c");
});

test("ohne Raumnamen bleibt alles Suchbegriff; Treffer brauchen alle Wörter", () => {
  const p = rkParseSearch("Absenkung kurz", rooms);
  assert.equal(p.room, null);
  assert.ok(rkSearchMatch("Absenkung „kurz weg“ wenn alle weg sind", p.terms));
  assert.ok(!rkSearchMatch("Absenkung „länger weg“", p.terms));
});
