// Batterien aller Wohnungen: was schwach ist, welcher Typ hineingehört und was man einkaufen muss.
import { esc, t } from "../../../shared.js";

const WHY = { silent: "meldet sich nicht", flaky: "fällt immer wieder aus", low: "schwach", soon: "bald leer" };

/** „2× AAA“, „2 x AAA“ oder „AAA“ → { AAA: 2 }; gleiche Typen werden zusammengezählt. */
export function rkShopping(rows) {
  const sum = new Map();
  for (const r of rows) {
    if (!(r.why || []).length || !r.type) continue;
    const m = /^(\d{1,2})\s*[x×*]\s*(.+)$/i.exec(r.type.trim());
    const kind = (m ? m[2] : r.type).trim().toUpperCase();
    sum.set(kind, (sum.get(kind) || 0) + (m ? Number(m[1]) : 1));
  }
  return [...sum].sort((a, b) => a[0].localeCompare(b[0])).map(([kind, n]) => `${n}× ${kind}`);
}

export const BatterySectionMethods = {
  _groupBatteries() {
    if (!this._admin || this._rowFilter) return "";
    if (!this._batLoaded) { this._batLoaded = true; this._loadBatteries(); }
    const rows = this._batteries || [];
    if (!rows.length) return "";
    const bad = rows.filter((r) => r.why.length), buy = rkShopping(rows), open = bad.filter((r) => !r.type).length;
    const many = new Set(rows.map((r) => r.home)).size > 1;
    const show = this._batAll ? rows : bad;
    // Empfang nur, wo er etwas erklärt: bei auffälligen Geräten
    const radio = { good: "Funk gut", fair: "Funk mittel", weak: "Funk schwach" };
    const signal = (r) => {
      if (!r.why.some((w) => w === "silent" || w === "flaky")) return "";
      if (!r.signal) return t("Funk: meldet das Gerät nicht");
      return r.signal.off ? t("Funkwert ist in Home Assistant ausgeschaltet") : `${t(radio[r.signal.level] || "Funk mittel")} (${Number(r.signal.value)} ${r.signal.unit === "LQI" ? "LQI" : "dBm"})`;
    };
    const line = (r) => `<div class="batrow"><span><b>${esc(r.room)}</b><small>${[many ? esc(r.home) : "", esc(r.name)].filter(Boolean).join(" · ")}</small></span>
      <span>${r.level == null ? "–" : `${Number(r.level)} %`}${r.why.length ? `<small class="batwhy">${r.why.map((w) => t(WHY[w] || w)).join(", ")}</small>${signal(r) ? `<small>${signal(r)}</small>` : ""}` : r.days != null ? `<small>${t("ca. {d} Tage", { d: Number(r.days) })}</small>` : ""}</span>
      <input class="inp" list="battypes" data-battype="${esc(r.entity)}" maxlength="40" autocomplete="off" value="${esc(r.type)}" aria-label="${t("Batterietyp")}" placeholder="${t("Typ, z. B. 2× AAA")}"></div>`;
    const list = !bad.length ? `<p class="batok">${t("Alle Batterien sind in Ordnung.")}</p>`
      : `<div class="batbuy"><b>${t("Einkaufen")}</b><span>${buy.length ? buy.map(esc).join(", ") : t("Trage unten den Batterietyp ein.")}${buy.length && open ? ` · ${t("bei {n} fehlt der Typ", { n: open })}` : ""}</span>${buy.length ? `<button class="btn" data-batcopy style="--c:var(--rk-air)"><ha-icon icon="mdi:share-variant-outline"></ha-icon>${t("Liste zeigen")}</button>` : ""}</div>`;
    const extra = `<span class="chip" style="--tone:var(--rk-${bad.length ? "warn" : "ok"})">${bad.length ? t("{n} prüfen", { n: bad.length }) : "ok"}</span>`;
    return this._grp("batteries", "Batterien", "mdi:battery-alert-variant-outline", bad.length ? "warn" : "ok",
      `${list}${show.map(line).join("")}<datalist id="battypes">${["AAA", "2× AAA", "AA", "2× AA", "CR2032", "CR2450", "CR123A", "CR2"].map((x) => `<option value="${x}">`).join("")}</datalist>
      <div class="chips gacts"><button class="btn" data-batall style="--c:var(--rk-off)">${this._batAll ? t("Nur auffällige zeigen") : t("Alle {n} Geräte zeigen", { n: rows.length })}</button></div>
      <div class="hint">${t("Zeigt alle Wohnungen. Auffällig ist ein Gerät, wenn die Batterie unter 20 % liegt, bald leer ist, oder wenn es sich nicht meldet. Den Typ trägst du einmal je Gerät ein.")}</div>`, "span", extra);
  },

  async _loadBatteries() {
    if (!this._hass || !this._hass.callWS) return;
    try { this._batteries = ((await this._hass.callWS({ type: "raumklima/batteries" })) || {}).batteries || []; } catch (e) { this._batteries = []; }
    this._sig = null;
    this._render();
  },

};

export const BindBatteryMethods = {
  _bindBatteries(on) {
    on("click", "[data-batall]", () => () => { this._batAll = !this._batAll; this._sig = null; this._render(); });
    on("change", "[data-battype]", (el) => async () => {
      try {
        await this._hass.callWS({ type: "raumklima/batteries/type", entity: el.dataset.battype, text: el.value.trim() });
        this._flash(t("Gespeichert"));
      } catch (e) { this._flash(t("Fehler: {e}", { e: e.message || e })); }
      this._loadBatteries();
    });
    on("click", "[data-batcopy]", () => () => {
      const bad = (this._batteries || []).filter((r) => r.why.length);
      this._openSheet({
        title: t("Batterien einkaufen"),
        intro: t("Zum Kopieren oder Verschicken."),
        text: [...rkShopping(bad), "", ...bad.map((r) => `${r.home}, ${r.room}: ${r.name}${r.type ? ` (${r.type})` : ""}`)].join("\n"),
      });
    });
  },
};
