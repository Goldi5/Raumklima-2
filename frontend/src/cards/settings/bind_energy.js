// Einstellungen-Karte – zusätzliche Wärmequellen (#113).
// Teil von _bind() (siehe bind.js); Methoden der Klasse RaumklimaSettingsCard.

const DEFAULTS = {
  gas: { factor: 10, efficiency: 0.9, basis: "input", price: 0.11 },
  oil: { factor: 10, efficiency: 0.9, basis: "input", price: 0.10 },
  electric: { factor: 1, efficiency: 1.0, basis: "input", price: 0.30 },
  heatpump: { factor: 1, efficiency: 3.5, basis: "input", price: 0.30 },
  district: { factor: 1, efficiency: 1.0, basis: "heat", price: 0.10 },
  wood: { factor: 4, efficiency: 0.85, basis: "input", price: 0.05 },
  solar: { factor: 1, efficiency: 1.0, basis: "heat", price: 0 },
  other: { factor: 1, efficiency: 1.0, basis: "input", price: 0 },
};

const NAMES = {
  gas: "Gas", oil: "Heizöl", electric: "Strom direkt", heatpump: "Wärmepumpe",
  district: "Fernwärme", wood: "Holz", solar: "Solar", other: "Sonstiges",
};

export const BindEnergyMethods = {
  _bindEnergy(k) {
    const { on } = k;
    const list = () => (this._hubOpt("energy_sources") || []).map((item) => ({ ...item }));

    on("change", "[data-esrc]", (el) => () => {
      const items = list();
      const source = items.find((item) => item.id === el.dataset.esrc);
      if (!source) return;
      const field = el.dataset.field;
      let value = el.value;
      if (["factor", "efficiency", "price"].includes(field)) value = Number.parseFloat(value) || 0;
      else if (field === "meter" || field === "heat_entity" || field === "tariff") value = value || null;
      source[field] = value;
      this._setHub({ energy_sources: items }, 300);
    });

    on("click", "[data-esrcadd]", () => () => {
      const select = this.shadowRoot.getElementById("esrcAddType");
      const kind = (select && select.value) || "gas";
      const items = list();
      const defaults = DEFAULTS[kind] || DEFAULTS.other;
      items.push({
        id: `source-${Date.now()}`,
        name: NAMES[kind] || "Wärmequelle",
        type: kind,
        ...defaults,
      });
      this._setHub({ energy_sources: items }, 300);
    });

    on("click", "[data-esrcdel]", (el) => () => {
      this._setHub({ energy_sources: list().filter((item) => item.id !== el.dataset.esrcdel) }, 300);
    });
  },
};
