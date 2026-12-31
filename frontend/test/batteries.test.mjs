import test from "node:test";
import assert from "node:assert/strict";
import { rkShopping } from "../src/cards/settings/sections/batteries.js";

test("Einkaufsliste zählt gleiche Typen zusammen und nur auffällige Geräte", () => {
  const rows = [
    { why: ["low"], type: "2× AAA" }, { why: ["silent"], type: "2 x aaa" }, { why: ["flaky"], type: "CR2032" },
    { why: [], type: "AA" }, { why: ["low"], type: "" },
  ];
  assert.deepEqual(rkShopping(rows), ["4× AAA", "1× CR2032"]);
});
