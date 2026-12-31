// Gastzugang: Bereich nur für Admins, Namen maskiert, Link nur im Dialog.
import { test } from "node:test";
import assert from "node:assert/strict";
globalThis.window = { addEventListener() {}, matchMedia: () => ({ matches: false, addEventListener() {} }) };
globalThis.document = { addEventListener() {}, createElement: () => ({ style: {} }) };
globalThis.HTMLElement = class {};
const { GuestSectionMethods, rkQrSvg } = await import("../src/cards/settings/sections/guests.js");

const card = (extra) => ({ ...GuestSectionMethods, _admin: true, _homeId: () => "h", _homeMsg: () => ({}), _render() {}, _guestsFor: "h",
  _row: (a, b, c) => `[${a}|${b}|${c}]`, _grp: (_g, _t, _i, _c, rows) => rows, ...extra });

test("ohne Adminrechte nicht sichtbar", () => assert.equal(card({ _admin: false })._groupGuests(), ""));
test("Namen werden maskiert", () => {
  const html = card({ _guests: [{ id: "a1", name: "<img src=x onerror=alert(1)>", mode: "control", until: "2027-01-05T23:00:00+00:00" }] })._groupGuests();
  assert.ok(!html.includes("<img") && html.includes("&lt;img"));
  assert.ok(html.includes("darf heizen"));
});
test("Sperren braucht zwei Tipper", () => {
  const c = card({ _flash() {} }), el = { dataset: { guestdel: "a" } };
  assert.equal(c._armed(el, "x"), false);
  assert.equal(c._armed({ dataset: { guestrenew: "a" } }, "x"), false);
  assert.equal(c._armed(el, "x"), false);
  assert.equal(c._armed(el, "x"), true);
});
test("QR-Code entsteht lokal", () => {
  const svg = rkQrSvg(`https://beispiel.ui.nabu.casa/api/raumklima/guest#${"A".repeat(43)}`);
  assert.match(svg, /^<svg/);
  assert.ok(!/href|https?:/.test(svg));
});
test("Warnung vor dem Anlegen, danach erst der Link", () => {
  const c = card({ _guestAsk: { name: "<i>X</i>", mode: "control", until: "2027-02-28" } });
  const html = c._groupGuests();
  assert.ok(html.includes("data-guestok") && html.includes("data-guestno") && !html.includes("data-guestadd"));
  assert.ok(!html.includes("<i>X") && html.includes("28. Feb. 2027"));
  assert.ok(!card()._groupGuests().includes("data-guestok"));
});
test("Alle sperren ab zwei offenen Links", () => {
  const g = { name: "A", mode: "view", until: "2027-01-05T23:00:00+00:00" };
  assert.ok(!card({ _guests: [{ ...g, id: "1" }] })._groupGuests().includes('data-guestdel="all"'));
  assert.ok(card({ _guests: [{ ...g, id: "1" }, { ...g, id: "2" }] })._groupGuests().includes('data-guestdel="all"'));
});
