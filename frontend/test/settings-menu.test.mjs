// ⋮-Menüs der Einstellungen: jeder frühere Knopf muss weiterhin erreichbar sein.
import { test } from "node:test";
import assert from "node:assert/strict";

globalThis.window = { addEventListener() {}, matchMedia: () => ({ matches: false, addEventListener() {} }) };
globalThis.document = { addEventListener() {}, createElement: () => ({ style: {} }) };
const { mainMenuHtml, roomMenuHtml } = await import("../src/cards/settings/menu.js");
const room = { id: "climate.bad", attrs: { settings: { entry_id: "e1" } } };
const has = (html, attrs) => attrs.filter((a) => html.includes(a));

test("Hauptmenü enthält alle früheren Knöpfe, Wiederherstellen und Beta nur für Admins", () => {
  const all = ["data-onboard", "data-bug", "data-selftest", "data-diag", "data-backup", "data-nav2", 'target="_blank"'];
  const admin = ["data-restore", 'data-lsettings="true"'];
  assert.deepEqual(has(mainMenuHtml({ _admin: true, _layout: {} }), [...all, ...admin]), [...all, ...admin]);
  assert.deepEqual(has(mainMenuHtml({ _admin: false, _layout: {} }), [...all, ...admin]), all);
});

test("Raummenü: Übernehmen und Zurücksetzen nur bei Abweichungen, Löschen zuletzt und nur für Admins", () => {
  const keys = ["data-copyroom", "data-applyall", "data-resetroom", "data-deleteroom"];
  assert.deepEqual(has(roomMenuHtml({ _admin: true }, room, 3), keys), keys);
  assert.deepEqual(has(roomMenuHtml({ _admin: true }, room, 0), keys), ["data-copyroom", "data-deleteroom"]);
  assert.deepEqual(has(roomMenuHtml({ _admin: false }, room, 3), keys), ["data-resetroom"]);
  assert.equal(roomMenuHtml({ _admin: false }, room, 0), "");
});
