// Gastzugang: Bereich nur für Admins, Namen maskiert, Link nur im Dialog.
import { test } from "node:test";
import assert from "node:assert/strict";
globalThis.window = { addEventListener() {}, matchMedia: () => ({ matches: false, addEventListener() {} }) };
globalThis.document = { addEventListener() {}, createElement: () => ({ style: {} }) };
globalThis.HTMLElement = class {};
const { GuestSectionMethods, rkQrSvg } = await import("../src/cards/settings/sections/guests.js");

const card = (extra) => ({ ...GuestSectionMethods, _admin: true, _homeId: () => "h", _homeMsg: () => ({}), _render() {}, _guestsFor: "h",
  _row: (a, b, c) => `[${a}|${b}|${c}]`, _grp: (_g, _t, _i, _c, rows) => rows, ...extra });

// Alle drei Reiter eines offenen Gastes hintereinander
const tabs = (props) => ["access", "alerts", "history"].map((x) => card({ ...props, _guestTab: x })._groupGuests()).join("\n");
test("ohne Adminrechte nicht sichtbar", () => assert.equal(card({ _admin: false })._groupGuests(), ""));
test("Namen werden maskiert", () => {
  const html = card({ _guests: [{ id: "a1", name: "<img src=x onerror=alert(1)>", mode: "control", until: "2027-01-05T23:00:00+00:00" }] })._groupGuests();
  assert.ok(!html.includes("<img") && html.includes("&lt;img"));
  assert.ok(html.includes("darf heizen"));
});
test("Löschen braucht zwei Tipper", () => {
  const c = card({ _flash() {} }), el = { dataset: { guestdel: "a" } };
  assert.equal(c._armed(el, "x"), false);
  assert.equal(c._armed({ dataset: { guestrenew: "a" } }, "x"), false);
  assert.equal(c._armed(el, "x"), false);
  assert.equal(c._armed(el, "x"), true);
});
test("QR-Code entsteht lokal", () => {
  const svg = rkQrSvg(`https://beispiel.ui.nabu.casa/api/rk#${"A".repeat(22)}`);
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
test("Räume wählbar, beim Anlegen und später", () => {
  const rooms = [{ id: "r1", name: "Bad" }, { id: "r2", name: "<b>Küche</b>" }];
  const g = { id: "1", name: "A", mode: "view", rooms: ["r1"], until: "2027-01-05T23:00:00+00:00" };
  const html = tabs({ _guestRooms: rooms, _guests: [g], _guestOpen: "1", _guestPick: ["r2"] });
  assert.ok(html.includes("1 von 2 Räumen") && !html.includes("<b>Küche"));
  assert.match(html, /chip2 off" data-guestrooms="1" data-groom="r2"/);
  assert.match(html, /chip2 off" data-guestroomnew data-groom="r1"/);
  assert.ok(!card({ _guestRooms: rooms.slice(0, 1) })._groupGuests().includes("data-groom")); // ein Raum: nichts zu wählen
  const ask = card({ _guestRooms: rooms, _guestAsk: { name: "X", mode: "view", until: "2027-02-28", rooms: ["r1"] } })._groupGuests();
  assert.ok(ask.includes("Nur: Bad."));
});
test("Texte des Gastes werden maskiert, Hinweis und Beginn stehen beim Gast", () => {
  const bad = "<img src=x>";
  const g = { id: "1", name: "A", mode: "view", write: true, push: ["heat"], note: bad, inbox: [{ at: "2026-12-31T12:00:00+00:00", text: bad }], from: "2099-01-01T00:00:00+00:00", until: "2099-01-05T23:00:00+00:00" };
  const html = tabs({ _guests: [g], _guestOpen: "1" });
  assert.ok(!html.includes("<img") && html.split("&lt;img").length === 3);
  assert.ok(html.includes("gilt ab") && html.includes('data-guestfrom="1"') && html.includes('data-guesttill="1"'));
  assert.match(html, /chip2 " data-guestpush="1" data-gpush="heat"/);
  assert.match(html, /chip2 off" data-guestpush="1" data-gpush="open"/);
});
test("Führung: jeder Schritt hat Text und zeigt auf etwas, das es im Formular gibt", async () => {
  const { rkGuestSteps } = await import("../src/cards/settings/sections/guests.js");
  const asked = [], steps = rkGuestSteps({ querySelector: (sel) => { asked.push(sel); return null; } });
  steps.forEach((x) => { assert.ok(x.title && x.text); x.find(); });
  const html = card({ _guestRooms: [{ id: "r1", name: "Bad" }, { id: "r2", name: "Flur" }], _guests: [{ id: "1", name: "A", mode: "view", until: "2099-01-05T23:00:00+00:00" }] })._groupGuests();
  for (const sel of asked.filter((x) => x !== "[data-guestbase]")) for (const part of sel.split(" ")) assert.ok(html.includes(part.replace(/[[\].#]/g, "")), sel);
});
test("Geräteliste nur, wenn sie eingeschaltet ist", () => {
  const devices = [{ kind: "iphone", browser: "safari", count: 12, first: "2026-12-30T10:00:00+00:00", last: "2026-12-31T19:12:00+00:00" }, { kind: "<b>", browser: "<i>x", count: "<u>", first: "", last: "" }];
  const g = { id: "1", name: "A", mode: "view", until: "2099-01-05T23:00:00+00:00", devices };
  const on = tabs({ _guests: [{ ...g, track: true }], _guestOpen: "1" });
  assert.match(on, /iPhone, Safari<small>12-mal geöffnet · zuletzt /);
  assert.ok(on.includes("unbekanntes Gerät") && !on.includes("<i>x") && !on.includes("<u>"));
  assert.ok(!tabs({ _guests: [g], _guestOpen: "1" }).includes("iPhone"));
});
test("Geht gerade nicht: Text des Gastes maskiert, Ortsangaben je Raum", () => {
  const bad = "<img src=x>";
  const g = { id: "1", name: "A", mode: "view", until: "2099-01-05T23:00:00+00:00", stuck: [{ id: "t", room: bad, type: "sensor", device: "", at: "2026-12-31T19:12:00+00:00", text: bad }] };
  const html = tabs({ _guests: [g], _guestOpen: "1", _guestRooms: [{ id: "r1", name: "Bad", hint: bad }] });
  assert.ok(html.includes("geht gerade nicht") && html.includes('data-guesthint="r1"') && !html.includes("<img"));
});
test("Bitte um Verlängerung und Checkliste stehen maskiert beim Gast", () => {
  const bad = "<img src=x>";
  const g = { id: "1", name: bad, mode: "view", until: "2099-01-05T23:00:00+00:00", wants: "2026-12-31T19:12:00+00:00", check: true, checked: [{ text: "Müll", done: true }, { text: bad, done: false }] };
  const shut = card({ _guests: [g] })._groupGuests();
  assert.ok(shut.includes("möchte verlängern") && !shut.includes("data-guestlonger"));
  const html = tabs({ _guests: [g], _guestOpen: "1", _guestChecks: [bad], _guestRooms: [{ id: "r1", name: "Bad", photo: true }] });
  assert.ok(!html.includes("<img") && html.includes("Checkliste: 1 von 2 erledigt") && html.includes('data-days="30"') && html.includes('data-guestphotodel="r1"'));
});
test("Empfänger: ohne Auswahl gelten die mit Gesundheits-Meldungen", () => {
  const people = [{ id: "notify.a", name: "Handy A", health: true }, { id: "notify.b", name: "<b>B", health: false }];
  const g = { id: "1", name: "A", mode: "view", until: "2099-01-05T23:00:00+00:00" };
  const usual = card({ _guests: [g], _guestOpen: "1", _guestTab: "alerts", _guestPeople: people })._groupGuests();
  assert.match(usual, /chip2 " data-guestto="1" data-gto="notify.a"/);
  assert.match(usual, /chip2 off" data-guestto="1" data-gto="notify.b"/);
  assert.ok(!usual.includes("<b>B"));
  const own = card({ _guests: [{ ...g, to: ["notify.b"] }], _guestOpen: "1", _guestTab: "alerts", _guestPeople: people })._groupGuests();
  assert.match(own, /chip2 off" data-guestto="1" data-gto="notify.a"/);
});
test("Verlauf nennt das Gerät; leere Geräteliste behauptet nicht „nicht geöffnet“", () => {
  const g = { id: "1", name: "A", mode: "view", until: "2099-01-05T23:00:00+00:00", log: true, track: true, devices: [], seen: [{ at: "2026-12-31T19:12:00+00:00", what: "open", device: { kind: "iphone", browser: "safari" } }, { at: "2026-12-31T18:12:00+00:00", what: "open" }] };
  const html = card({ _guests: [g], _guestOpen: "1", _guestTab: "history" })._groupGuests();
  assert.ok(html.includes("geöffnet · iPhone, Safari</span>") && html.includes("geöffnet</span>"));
  assert.ok(html.includes("Noch kein Gerät festgehalten") && !html.includes("noch nicht geöffnet"));
});
test("Alle sperren ab zwei offenen Links", () => {
  const g = { name: "A", mode: "view", until: "2027-01-05T23:00:00+00:00" };
  const all = (...guests) => card({ _guests: guests })._groupGuests().includes('data-guestblock="all"');
  assert.ok(!all({ ...g, id: "1" }));
  assert.ok(all({ ...g, id: "1" }, { ...g, id: "2" }));
  assert.ok(!all({ ...g, id: "1" }, { ...g, id: "2", blocked: true }));
});
test("Schalter erst nach dem Aufklappen, Sperren und Löschen getrennt", () => {
  const g = { id: "1", name: "A", mode: "view", until: "2027-01-05T23:00:00+00:00" };
  const shut = card({ _guests: [g] })._groupGuests();
  assert.ok(shut.includes('data-guestopen="1"') && !shut.includes("data-guestdel") && !shut.includes("data-guestset"));
  const open = tabs({ _guests: [g], _guestOpen: "1" });
  for (const k of ["guestblock", "guestdel", "guestset", "guestshow", "guestrenew"]) assert.ok(open.includes(`data-${k}="1"`), k);
  assert.ok(!open.includes("data-guestlink") && open.includes("älteren Version"));
  assert.ok(tabs({ _guests: [{ ...g, shown: true }], _guestOpen: "1" }).includes('data-guestlink="1"'));
  const off = tabs({ _guests: [{ ...g, blocked: true }], _guestOpen: "1" });
  assert.ok(off.includes("Freigeben") && off.includes("gesperrt") && !off.includes("data-guestrenew"));
});
test("Ohne Adresse von außen steht ein Hinweis da", () => {
  assert.ok(card({ _guestAddress: { url: "http://192.168.1.5:8123", source: "local" } })._groupGuests().includes("von außen noch nicht erreichbar"));
  const ok = card({ _guestAddress: { url: "https://abc.ui.nabu.casa", source: "cloud" } })._groupGuests();
  assert.ok(ok.includes("Nabu Casa") && !ok.includes("noch nicht erreichbar"));
});
test("Name und Link landen nicht in der Diagnose-Spur", async () => {
  const { SheetMethods } = await import("../src/cards/settings/sheet.js");
  const seen = [];
  const c = card({ ...SheetMethods, _render() {}, _trace: (...a) => seen.push(JSON.stringify(a)) });
  c._showGuestLink("Geheimname", { url: "https://x.example/api/rk#SCHLUESSEL", local: false });
  assert.equal(seen.length, 1);
  assert.ok(!/Geheimname|SCHLUESSEL|x\.example/.test(seen.join()));
  assert.ok(c._sheet.intro.includes("Geheimname"));
});
test("Verschicken geht ohne Teilen-Menü des Geräts und ohne fremde Webseite", async () => {
  const { SheetMethods } = await import("../src/cards/settings/sheet.js");
  const { rkGuestSend } = await import("../src/cards/settings/sections/guests.js");
  const url = "https://x.example/api/rk#AbC-_123";
  for (const w of rkGuestSend("A & B", url, "2027-03-31T12:00:00")) {
    assert.match(w.href, /^(whatsapp|mailto|sms):/); // nie http: der Schlüssel darf nicht an einen Dritten
    assert.ok(decodeURIComponent(w.href).includes(url) && decodeURIComponent(w.href).includes("A & B"));
  }
  const c = card({ ...SheetMethods, _render() {}, _trace() {} });
  c._showGuestLink("Kim", { url, local: false }, "2027-03-31T12:00:00");
  const html = c._sheetHtml();
  for (const x of ["WhatsApp", "mailto:", "sms:", "data-sheet-copy"]) assert.ok(html.includes(x), x);
  assert.ok(!html.includes("data-sheet-share")); // hier gibt es kein navigator.share
});
