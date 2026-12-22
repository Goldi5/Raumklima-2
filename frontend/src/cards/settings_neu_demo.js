// Beispielwohnung für die Testoberfläche: vier Räume, alles bedienbar, nichts wird geschaltet.
import fx from "../../test/fixture.json";

const ROOMS = [
  ["wohnzimmer", "Wohnzimmer", "living", { current_temperature: 21.2, status: "heating", hvac_action: "heating", window_open: false }, { comfort_temperature: 21.5, setback_short: 19, setback_long: 17, schedules: [{ days: [0, 1, 2, 3, 4], start: "06:00", end: "08:00", temperature: 21 }, { days: [0, 1, 2, 3, 4], start: "16:30", end: "22:00", temperature: 21.5 }, { days: [5, 6], start: "08:00", end: "23:00", temperature: 21.5 }] }],
  ["bad", "Bad", "bathroom", { current_temperature: 19, status: "window_open", window_open: true }, { comfort_temperature: 22, setback_short: 18, setback_long: 16, schedules: [{ days: [0, 1, 2, 3, 4], start: "06:00", end: "08:00", temperature: 23 }] }],
  ["schlafzimmer", "Schlafzimmer", "bedroom", { current_temperature: 17.8, status: "idle", window_open: false }, { comfort_temperature: 18, setback_short: 17, setback_long: 16, schedules: [{ days: [], start: "21:30", end: "06:30", temperature: 17 }] }],
  ["flur", "Flur", "hallway", { current_temperature: 18.9, status: "idle", window_open: false }, { comfort_temperature: 19, setback_short: 17, setback_long: 15, schedules: [] }],
];
const copy = (x) => JSON.parse(JSON.stringify(x));

export function demoHass(real, emit) {
  const states = {}, entities = {}, cfg = copy(fx.ws["raumklima/config"]);
  const base = cfg.rooms[0], baseId = base.entry_id, mine = (id) => /\.(bad|trv_bad)(_|$)/.test(id);
  for (const id in fx.states) if (!mine(id)) states[id] = copy(fx.states[id]);
  for (const id in fx.entities) if (!mine(id)) entities[id] = copy(fx.entities[id]);
  cfg.admin = true;
  cfg.hub.options.name = "Beispielwohnung";
  cfg.rooms = [];
  for (const [slug, name, type, attrs, opts] of ROOMS) {
    const eid = `demo_${slug}`;
    const sub = (x) => JSON.parse(JSON.stringify(x).replaceAll(baseId, eid).replace(/\.(trv_)?bad(?=[_"])/g, `.$1${slug}`));
    for (const id in fx.states) if (mine(id)) { const s = sub(fx.states[id]); states[s.entity_id || id.replace(/bad/, slug)] = s; }
    for (const id in fx.entities) if (mine(id)) { const e = sub(fx.entities[id]); entities[e.entity_id] = { ...e, device_id: e.platform === "raumklima" ? `dev_${slug}` : e.device_id }; }
    const c = states[`climate.${slug}`], a = c.attributes;
    Object.assign(a, attrs, { friendly_name: name, room: eid, comfort_temperature: opts.comfort_temperature, wish: opts.comfort_temperature, temperature: opts.comfort_temperature, effective_target: opts.comfort_temperature });
    a.settings = { ...a.settings, ...opts, entry_id: eid, room_type: type, changed: ["setback_short"] };
    const r = sub(base);
    cfg.rooms.push({ ...r, entry_id: eid, title: name, ...opts, options: { ...r.options, ...opts, name, room_type: type } });
  }
  const make = () => ({
    language: (real && real.language) || "de", locale: (real && real.locale) || { language: "de" }, user: { is_admin: true }, config: (real && real.config) || {},
    states: { ...states }, entities, devices: {}, areas: {}, floors: {}, dashboards: {}, panelUrl: "",
    callService: async (domain, service, d) => { const s = states[d && d.entity_id]; if (s && domain === "switch") { states[d.entity_id] = { ...s, state: s.state === "on" ? "off" : "on" }; emit(make()); } },
    connection: { subscribeMessage: async () => () => {}, sendMessagePromise: async () => ({ ok: true }) },
    callWS: async (m) => {
      if (m.type === "raumklima/config") return copy(cfg);
      if (m.type === "raumklima/hub/update") { Object.assign(cfg.hub.options, m.changes); return {}; }
      if (m.type === "raumklima/room/update") {
        const r = cfg.rooms.find((x) => x.entry_id === m.entry_id), id = Object.keys(states).find((x) => x.startsWith("climate.") && states[x].attributes.room === m.entry_id);
        if (r && id) {
          Object.assign(r, m.changes); Object.assign(r.options, m.changes);
          const s = states[id], a = { ...s.attributes, settings: { ...s.attributes.settings, ...m.changes } };
          if (m.changes.comfort_temperature != null) Object.assign(a, { comfort_temperature: m.changes.comfort_temperature, wish: m.changes.comfort_temperature, temperature: m.changes.comfort_temperature, effective_target: m.changes.comfort_temperature });
          states[id] = { ...s, attributes: a };
          setTimeout(() => emit(make()), 0);
        }
        return {};
      }
      return copy(fx.ws[m.type] || {});
    },
  });
  return make;
}
