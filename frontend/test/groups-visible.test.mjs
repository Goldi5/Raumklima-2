import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import { RK_GROUP_META, SETTINGS_SECTIONS } from "../src/cards/settings/const.js";

// Eine Gruppe, die in keinem Bereich steht, wird gezeichnet und sofort wieder ausgeblendet.
test("Jede allgemeine Gruppe steht in einem Bereich der Einstellungen", () => {
  const dir = new URL("../src/cards/settings/sections/", import.meta.url), listed = new Set(SETTINGS_SECTIONS.flatMap((s) => s.groups));
  for (const file of readdirSync(dir)) {
    for (const [, id] of readFileSync(new URL(file, dir), "utf8").matchAll(/this\._grp\("([a-z-]+)"/g)) {
      assert.ok(listed.has(id), `${file}: Gruppe „${id}“ fehlt in SETTINGS_SECTIONS`);
      assert.ok(RK_GROUP_META[id], `${file}: Gruppe „${id}“ ohne Namen`);
    }
  }
});
