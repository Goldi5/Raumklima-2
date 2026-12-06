// #97: Raumauswahl im Protokoll – Tipp zeigt nur diesen Raum, nochmal alle; Zusatz schaltet um.
import { test } from "node:test";
import assert from "node:assert/strict";

globalThis.window = { scrollY: 0, addEventListener() {}, scrollTo() {}, matchMedia: () => ({ matches: false, addEventListener() {} }) };
globalThis.document = { createElement: () => ({ style: {} }) };
globalThis.customElements = { define() {}, get() { return null; } };
globalThis.HTMLElement = class { attachShadow() { this.shadowRoot = { innerHTML: "", querySelectorAll: () => [], querySelector: () => null }; return this.shadowRoot; } };

const { rkLogRoomToggle } = await import("../src/cards/log.js");
const all = ["a", "b", "c"];

test("Tipp zeigt nur diesen Raum, zweiter Tipp wieder alle", () => {
  let sel = rkLogRoomToggle(new Set(), all, "b", false);
  assert.deepEqual([...sel], ["b"]);
  sel = rkLogRoomToggle(sel, all, "b", false);
  assert.equal(sel.size, 0);
});

test("Tipp auf anderen Raum wechselt direkt", () => {
  const sel = rkLogRoomToggle(new Set(["a"]), all, "c", false);
  assert.deepEqual([...sel], ["c"]);
});

test("Lang drücken / Strg nimmt dazu oder weg", () => {
  let sel = rkLogRoomToggle(new Set(), all, "c", true); // von „alle“: c weg
  assert.deepEqual([...sel].sort(), ["a", "b"]);
  sel = rkLogRoomToggle(sel, all, "c", true); // c wieder dazu -> alle
  assert.equal(sel.size, 0);
  sel = rkLogRoomToggle(new Set(["a"]), all, "a", true); // a weg
  assert.equal(sel.size, 0);
});