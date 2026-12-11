// npm test: in „Darstellung“ gewählte Raumfarben gelten in allen Karten (#125).
import { test } from "node:test";
import assert from "node:assert/strict";

globalThis.HTMLElement = class {};
globalThis.customElements = { get: () => undefined, define: () => {} };
const { rkRooms, rkLayoutRemember, RK_COLORS, ROOM_COLORS } = await import("../src/shared.js");

const hass = {
  entities: {
    a: { platform: "raumklima", entity_id: "climate.bad", device_id: "d1" },
    b: { platform: "raumklima", entity_id: "climate.buero", device_id: "d2" },
  },
  states: {
    "climate.bad": { attributes: { friendly_name: "Bad" } },
    "climate.buero": { attributes: { friendly_name: "Büro" } },
  },
};

test("ohne eigene Farbe: gleiche Standardfarben wie im Dashboard", () => {
  assert.deepEqual(RK_COLORS, ROOM_COLORS);
  const rooms = rkRooms(hass, "", "h-ohne");
  assert.equal(rooms[0].color, RK_COLORS[0]);
});

test("gewählte Farbe wird übernommen", () => {
  rkLayoutRemember({ color: { "climate.bad": "#7c6adc" } }, "h1");
  const rooms = rkRooms(hass, "", "h1");
  assert.equal(rooms.find((r) => r.id === "climate.bad").color, "#7c6adc");
  assert.equal(rooms.find((r) => r.id === "climate.buero").color, RK_COLORS[1]);
});
