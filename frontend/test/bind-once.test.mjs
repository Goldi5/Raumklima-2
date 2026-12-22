// Karten lassen Knöpfe beim Zeichnen stehen: jeder Klick darf trotzdem nur einmal ankommen.
import { test } from "node:test";
import assert from "node:assert/strict";

globalThis.window = { scrollY: 0, scrollTo() {}, addEventListener() {} };
globalThis.document = { createElement: () => ({ style: {} }) };
const { rkBind } = await import("../src/shared.js");

const button = () => {
  const l = [];
  return { addEventListener: (type, fn) => l.push([type, fn]), fire: (type) => l.filter((x) => x[0] === type).forEach((x) => x[1]({ type })), count: () => l.length };
};

test("Neu anbinden ersetzt die alte Bindung", () => {
  const host = { _rkGen: 1 };
  const b = button();
  const got = [];
  rkBind(host, b, "click", () => got.push("alt"));
  host._rkGen = 2;
  rkBind(host, b, "click", () => got.push("neu"));
  b.fire("click");
  assert.deepEqual(got, ["neu"]);
  assert.equal(b.count(), 1);
});

test("Nach dem Zeichnen nicht mehr angebunden = keine Wirkung", () => {
  const host = { _rkGen: 1 };
  const b = button();
  let n = 0;
  rkBind(host, b, "click", () => { n += 1; });
  host._rkGen = 2;
  b.fire("click");
  assert.equal(n, 0);
});

test("Mehrere Bindungen am selben Knopf laufen alle", () => {
  const host = { _rkGen: 1 };
  const b = button();
  const got = [];
  rkBind(host, b, "click", () => got.push(1));
  rkBind(host, b, "click", () => got.push(2));
  b.fire("click");
  assert.deepEqual(got, [1, 2]);
});
