"""Energie im Heizbericht: Tarife, Zähler, Kosten, Heizöl-Tank (Teil von Insights)."""

from __future__ import annotations

from datetime import date, datetime, timedelta
import logging
from typing import Any

from homeassistant.util import dt as dt_util

from .const import (
    CONF_ENERGY_BASE,
    CONF_ENERGY_BASE_SHARE,
    CONF_ENERGY_BATT_IN,
    CONF_ENERGY_BATT_OUT,
    CONF_ENERGY_BUFFER_CAPACITY,
    CONF_ENERGY_BUFFER_ENTITY,
    CONF_ENERGY_CHEAP_PRICE,
    CONF_ENERGY_CMP_GAS,
    CONF_ENERGY_CMP_OIL,
    CONF_ENERGY_CMP_POWER,
    CONF_ENERGY_EFFICIENCY,
    CONF_ENERGY_ENABLED,
    CONF_ENERGY_EXTRA_FEE,
    CONF_ENERGY_FACTOR,
    CONF_ENERGY_FEED,
    CONF_ENERGY_FEED_PRICE,
    CONF_ENERGY_GRID,
    CONF_ENERGY_HEAT_ELEC,
    CONF_ENERGY_HEAT_ENTITY,
    CONF_ENERGY_HOUSE,
    CONF_ENERGY_METER,
    CONF_ENERGY_METER_SCOPE,
    CONF_ENERGY_OIL_FACTOR,
    CONF_ENERGY_OIL_MARKET,
    CONF_ENERGY_OIL_PRICE,
    CONF_ENERGY_OIL_PRICE_HISTORY,
    CONF_ENERGY_OIL_WINTER_DAYS,
    CONF_ENERGY_OIL_WINTER_LITERS,
    CONF_ENERGY_PREHEAT_CHEAP,
    CONF_ENERGY_PRICE,
    CONF_ENERGY_PRICE_BASIS,
    CONF_ENERGY_SOURCE,
    CONF_ENERGY_SOURCES,
    CONF_ENERGY_TANK_CAPACITY,
    CONF_ENERGY_TANK_ENTITY,
    CONF_ENERGY_TANK_MIN,
    CONF_ENERGY_TARIFF,
    CONF_ENERGY_TARIFF_DYNAMIC,
    CONF_ENERGY_TARIFF_FALLBACKS,
    CONF_ENERGY_VAT,
    CONF_ENERGY_WW_HEAT,
    CONF_ENERGY_WW_METER,
    CONF_PV_ENTITY,
    CONF_PV_SELF_USE,
)
from .energy_calc import (
    battery_shares,
    computed_house,
    heat_prices,
    heating_curve,
    hourly_cost,
    house_bill,
    normalize_source,
    parse_forecast,
    ratio,
    self_share,
    shift_potential,
    short_label,
    source_cost,
    source_heat_kwh,
    split_total,
    step_means,
    suggest_from_ha_energy,
    tariff_to_kwh,
    week_grid,
)
from .oil_tank import price_per_litre, tank_summary
from .report_extra import energy_kwh, metric_value, money, pv_split
from .stats import summarize

_LOGGER = logging.getLogger(__name__.rsplit(".", 1)[0] + ".insights")


class EnergyInsightsMixin:
    """Energie im Heizbericht: Tarife, Zähler, Kosten, Heizöl-Tank (Teil von Insights)."""

    def _source_configs(self) -> list[dict[str, Any]]:
        """Hauptquelle + weitere Wärmequellen als eine Liste (#113)."""
        if self.hub is None:
            return []
        primary_type = self.hub.energy_source()
        source = normalize_source(
            {
                "id": "primary",
                "name": primary_type,
                "type": primary_type,
                "meter": self.hub.opt(CONF_ENERGY_METER),
                "heat_entity": self.hub.opt(CONF_ENERGY_HEAT_ENTITY),
                "factor": self.hub.opt(CONF_ENERGY_OIL_FACTOR)
                if primary_type == "oil"
                else self.hub.opt(CONF_ENERGY_FACTOR),
                "efficiency": self.hub.opt(CONF_ENERGY_EFFICIENCY),
                "price": self.hub.energy_price_now(),
            },
            0,
        )
        source["id"] = "primary"
        source["name"] = primary_type.title()
        source["primary"] = True
        source["price_now"] = self.hub.energy_price_now()
        out = [source]
        for index, raw in enumerate(self.hub.opt(CONF_ENERGY_SOURCES) or []):
            if not isinstance(raw, dict):
                continue
            item = normalize_source(raw, index + 1)
            item["price_now"] = self._source_price(item)
            out.append(item)
        return out

    def _source_price(self, source: dict[str, Any]) -> float:
        """Preis einer Quelle in €/kWh Einsatz – Sensor, sonst fester Preis."""
        tariff = source.get("tariff")
        if tariff:
            state = self.hass.states.get(tariff)
            if state is not None:
                try:
                    value = float(state.state)
                except (TypeError, ValueError):
                    value = None
                if value is not None:
                    price = self._normalize_tariff(
                        value, state.attributes.get("unit_of_measurement"), float(source.get("factor") or 1)
                    )
                    if price:
                        return price
        return float(source.get("price") or 0.0)

    def _buffer_summary(self) -> dict[str, Any] | None:
        """Pufferspeicher nur anzeigen – er ist keine Wärmequelle."""
        entity = self.hub.opt(CONF_ENERGY_BUFFER_ENTITY) if self.hub is not None else None
        if not entity:
            return None
        state = self.hass.states.get(entity)
        if state is None:
            return {"entity": entity, "value": None, "unit": None}
        try:
            value = float(state.state)
        except (TypeError, ValueError):
            value = None
        unit = state.attributes.get("unit_of_measurement")
        capacity = float(self.hub.opt(CONF_ENERGY_BUFFER_CAPACITY) or 0)
        kwh = None
        if value is not None:
            u = str(unit or "").lower().replace("³", "3")
            if u == "kwh":
                kwh = value
            elif u in ("mwh",):
                kwh = value * 1000
            elif u in ("%", "percent") and capacity > 0:
                kwh = capacity * value / 100
        return {
            "entity": entity,
            "value": value,
            "unit": unit,
            "capacity_kwh": capacity or None,
            "kwh": round(kwh, 2) if kwh is not None else None,
        }

    def energy_config(self) -> dict[str, Any]:
        """Energie-Einstellungen der Wohnung – ohne Messwerte, für die Anzeige und den Bericht."""
        if self.hub is None:
            return {"enabled": False}
        meter = self.hub.opt(CONF_ENERGY_METER)
        state = self.hass.states.get(meter) if meter else None
        attrs = state.attributes if state is not None else {}
        unit = str(attrs.get("unit_of_measurement") or "").strip().lower().replace("³", "3")
        source = str(self.hub.opt(CONF_ENERGY_SOURCE) or "auto")
        if source == "auto":
            if attrs.get("device_class") == "gas":
                source = "gas"
            elif unit in ("l", "liter", "liters", "litre", "litres"):
                source = "oil"
            else:
                source = "electric"
        sources = self._source_configs()
        active_sources = [item for item in sources if item.get("meter") or item.get("heat_entity")]
        mixed = len(active_sources) > 1 or (bool(active_sources) and not active_sources[0].get("primary"))
        tank = self.hub.opt(CONF_ENERGY_TANK_ENTITY)
        tank_state = self.hass.states.get(tank) if tank else None
        market = self.hub.opt(CONF_ENERGY_OIL_MARKET)
        market_state = self.hass.states.get(market) if market else None
        winter_liters = float(self.hub.opt(CONF_ENERGY_OIL_WINTER_LITERS) or 0)
        winter_days = int(self.hub.opt(CONF_ENERGY_OIL_WINTER_DAYS) or 0)
        price_history = list(self.hub.opt(CONF_ENERGY_OIL_PRICE_HISTORY) or [])
        prices = [float(item.get("price") or 0) for item in price_history if isinstance(item, dict)]
        return {
            "enabled": bool(self.hub.opt(CONF_ENERGY_ENABLED)),
            "source": "mixed" if mixed else source,
            "primary_source": source,
            "source_name": " + ".join(item["name"] for item in active_sources) if mixed else source.title(),
            "mixed": mixed,
            "sources": sources,
            "extra_sources": list(self.hub.opt(CONF_ENERGY_SOURCES) or []),
            "buffer_entity": self.hub.opt(CONF_ENERGY_BUFFER_ENTITY),
            "buffer_capacity": float(self.hub.opt(CONF_ENERGY_BUFFER_CAPACITY) or 0),
            "buffer": self._buffer_summary(),
            "meter": meter,
            "meter_unit": attrs.get("unit_of_measurement"),
            "tariff": self.hub.opt(CONF_ENERGY_TARIFF),
            "tariff_dynamic": bool(self.hub.opt(CONF_ENERGY_TARIFF_DYNAMIC)),
            "price_basis": str(self.hub.opt(CONF_ENERGY_PRICE_BASIS) or "gross"),
            "vat": float(self.hub.opt(CONF_ENERGY_VAT) or 0),
            "extra_fee": float(self.hub.opt(CONF_ENERGY_EXTRA_FEE) or 0),
            "cheap_price": float(self.hub.opt(CONF_ENERGY_CHEAP_PRICE) or 0),
            "preheat_cheap": bool(self.hub.opt(CONF_ENERGY_PREHEAT_CHEAP)),
            "price": float(self.hub.opt(CONF_ENERGY_PRICE) or 0),
            "base": float(self.hub.opt(CONF_ENERGY_BASE) or 0),
            "factor": float(self.hub.opt(CONF_ENERGY_FACTOR) or 10.0),
            "heat_entity": self.hub.opt(CONF_ENERGY_HEAT_ENTITY),
            "efficiency": float(self.hub.opt(CONF_ENERGY_EFFICIENCY) or 0),
            "oil_price": float(self.hub.opt(CONF_ENERGY_OIL_PRICE) or 0),
            "oil_factor": float(self.hub.opt(CONF_ENERGY_OIL_FACTOR) or 10),
            "tank_entity": tank,
            "tank_unit": tank_state.attributes.get("unit_of_measurement") if tank_state is not None else None,
            "tank_capacity": float(self.hub.opt(CONF_ENERGY_TANK_CAPACITY) or 0),
            "tank_min": float(self.hub.opt(CONF_ENERGY_TANK_MIN) or 20),
            "winter_liters": winter_liters,
            "winter_days": winter_days,
            "winter_avg_l_day": winter_liters / winter_days if winter_days > 0 and winter_liters > 0 else None,
            "oil_price_history": price_history[-6:],
            "oil_price_avg": round(sum(prices) / len(prices), 2) if prices else None,
            "oil_market_entity": market,
            "oil_market_unit": market_state.attributes.get("unit_of_measurement") if market_state is not None else None,
            "pv_entity": self.hub.opt(CONF_PV_ENTITY),
            "pv_self_use": float(self.hub.opt(CONF_PV_SELF_USE) or 0),
            "source_set": str(self.hub.opt(CONF_ENERGY_SOURCE) or "auto") != "auto",
            "ww_meter": self.hub.opt(CONF_ENERGY_WW_METER),
            "ww_heat_entity": self.hub.opt(CONF_ENERGY_WW_HEAT),
            "tariff_fallbacks": list(self.hub.opt(CONF_ENERGY_TARIFF_FALLBACKS) or []),
            "house_entity": self.hub.opt(CONF_ENERGY_HOUSE),
            "grid_entity": self.hub.opt(CONF_ENERGY_GRID),
            "base_share": str(self.hub.opt(CONF_ENERGY_BASE_SHARE) or "full"),
            "meter_scope": str(self.hub.opt(CONF_ENERGY_METER_SCOPE) or "heating"),
            "batt_in_entity": self.hub.opt(CONF_ENERGY_BATT_IN),
            "batt_out_entity": self.hub.opt(CONF_ENERGY_BATT_OUT),
            "feed_entity": self.hub.opt(CONF_ENERGY_FEED),
            "heat_elec_entity": self.hub.opt(CONF_ENERGY_HEAT_ELEC),
            "house_computed": not self.hub.opt(CONF_ENERGY_HOUSE) and bool(
                self.hub.opt(CONF_ENERGY_GRID) and self.hub.opt(CONF_PV_ENTITY) and self.hub.opt(CONF_ENERGY_FEED)
            ),
            "feed_price": float(self.hub.opt(CONF_ENERGY_FEED_PRICE) or 0),
            "compare_gas": float(self.hub.opt(CONF_ENERGY_CMP_GAS) or 0.11),
            "compare_oil": float(self.hub.opt(CONF_ENERGY_CMP_OIL) or 1.10),
            "compare_power": float(self.hub.opt(CONF_ENERGY_CMP_POWER) or 0.30),
            "price_now": self.hub.energy_price_now(),
            "tariffs": self._tariff_list(),
        }

    def _tariff_list(self) -> list[dict[str, Any]]:
        """Alle Preisquellen mit aktuellem Preis – die erste mit Wert ist die genutzte."""
        out: list[dict[str, Any]] = []
        used = False
        for i, eid in enumerate(self.hub.tariff_entities()):
            state = self.hass.states.get(eid)
            value = self.hub.tariff_value(eid)
            active = value is not None and not used
            used = used or value is not None
            out.append({
                "entity": eid,
                "name": self._source_label(eid),
                "value": value,
                "primary": i == 0,
                "active": active,
                "forecast": len(parse_forecast(state.attributes)) if state is not None else 0,
            })
        return out

    def _source_label(self, entity_id: str) -> str:
        """Kurzer Name einer Preisquelle: ohne Kennungs-Ziffern, mit dem Namen der Integration.

        Aus „Heartbeat … Electricity Price 0323a81a-…“ wird „Heartbeat … Electricity Price“,
        und dreimal „EPEX Spot Data Total Price“ wird zu „… · Energy-Charts.info (DE-LU)“ usw.
        """
        from homeassistant.helpers import entity_registry as er

        state = self.hass.states.get(entity_id)
        name = state.name if state is not None else entity_id
        title = None
        entry = er.async_get(self.hass).async_get(entity_id)
        if entry is not None and entry.config_entry_id:
            ce = self.hass.config_entries.async_get_entry(entry.config_entry_id)
            title = ce.title if ce is not None else None
        return short_label(name, title)

    def price_forecast(self, hours: int = 36) -> list[dict[str, Any]]:
        """Preisvorschau der ersten Quelle, die eine liefert – in €/kWh brutto."""
        now = dt_util.utcnow()
        for eid in self.hub.tariff_entities():
            state = self.hass.states.get(eid)
            if state is None:
                continue
            points = parse_forecast(state.attributes)
            if not points:
                continue
            unit = state.attributes.get("unit_of_measurement")
            out = []
            for start, value in points:
                if start < now - timedelta(hours=1) or start > now + timedelta(hours=hours):
                    continue
                out.append({"t": start.isoformat(), "p": self._normalize_tariff(value, unit, 10.0)})
            if out:
                return out
        return []

    async def async_energy_summary(self, days: int = 30) -> dict[str, Any]:
        """Energie für das Dashboard: Zeitraum, Zählerwerte und Euro-Schätzung."""
        today = dt_util.now().date()
        days = max(1, min(int(days), 365))
        start = today - timedelta(days=days - 1)
        asked = days
        # Erst ab dem ersten Messwert rechnen – sonst zählt z. B. „365 Tage“ zwölf Grundgebühren,
        # obwohl der Zähler erst seit zwei Monaten aufzeichnet.
        configured = self.energy_config().get("sources") or []
        meter = next((item.get("meter") for item in configured if item.get("meter")), None)
        first = await self._first_data_day(meter, start, today) if meter else None
        if first is not None and first > start:
            start = first
            days = (today - start).days + 1
        cfg = (await self.async_energy_extras(start, today))["energy"]
        cfg["days"] = days
        cfg["days_asked"] = asked
        cfg["data_from"] = first.isoformat() if first is not None else None
        cur = summarize(self.rooms_by_name(), self.data["home"], start, today)
        annual = self.hub.opt("annual_cost") if self.hub is not None else None
        cost = money(cur, annual, cfg)
        if cost is None and cfg.get("kwh") and cfg.get("price"):
            # zu wenige Heiztage für eine Hochrechnung: nur die Kosten des Zeitraums
            warm = money({**cur, "hdd": max(cur["hdd"], 3.0)}, None, cfg)
            if warm is not None:
                cost = {**warm, "annual": None, "per_degree_year": None, "saved": None}
        if cost is not None and cost.get("period_cost"):
            cost["per_day"] = round(cost["period_cost"] / days, 2)
            cost["rooms"] = self._room_costs(cur, cost["period_cost"], cfg)
        if cost is not None and not cfg.get("meter") and cfg.get("tank"):
            cost["basis"] = "tank"
        if cost is not None and cost.get("period_cost"):
            cost["parts"] = self._cost_parts(cfg, cost)
            if cfg.get("meter") and not cfg.get("mixed"):
                # Zwölf gemessene Monate schlagen jede Hochrechnung aus wenigen Wochen
                annual = await self._annual_from_meter(cfg, cost, today, days)
                if annual is not None:
                    cost["annual"] = annual
                    cost["annual_basis"] = "12m"
        if cfg.get("grid_hours_kwh") is not None and cfg["source"] in ("heatpump", "electric"):
            base_full = max(0.0, float(cfg.get("base") or 0)) * days / 30.44
            cfg["house"] = house_bill(
                cfg["grid_hours_kwh"], cfg["grid_hours_cost"], base_full, days,
                house_kwh=cfg.get("house_kwh"), feed_kwh=cfg.get("feed_kwh"),
                feed_price=float(cfg.get("feed_price") or 0), heat_cost=cfg.get("cost_energy"),
            )
        return {
            "start": start.isoformat(),
            "end": today.isoformat(),
            "days": days,
            "days_asked": asked,
            "data_from": cfg["data_from"],
            "energy": cfg,
            "money": cost,
            "forecast": self.price_forecast() if cfg.get("enabled") else [],
        }

    def _cost_parts(self, cfg: dict[str, Any], cost: dict[str, Any]) -> dict[str, Any]:
        """Wohin das Geld ging: Heizung, Warmwasser, Grundgebühr – und was PV/Akku erspart haben."""
        period = float(cost["period_cost"])
        energy = cfg.get("cost_energy")
        kwh = float(cfg.get("kwh") or 0)
        ww = float(cfg.get("ww_kwh") or 0)
        used = kwh + ww
        if energy is None:
            energy = period - float(cost.get("base") or 0) if cost.get("base") is not None else None
        out: dict[str, Any] = {"heat": None, "ww": None, "base": None, "pv_saved": None}
        if energy is not None:
            energy = float(energy)
            ww_part = energy * ww / used if used > 0 else 0.0
            out["heat"] = round(energy - ww_part, 2)
            out["ww"] = round(ww_part, 2) if ww > 0 else None
            out["base"] = round(max(0.0, period - energy), 2)
        free = cfg.get("self_kwh")
        ref = cfg.get("price_avg") or cfg.get("price_paid") or cfg.get("price")
        if free and ref:
            out["pv_saved"] = round(float(free) * float(ref), 2)
        return out

    async def _annual_from_meter(self, cfg: dict[str, Any], cost: dict[str, Any], today: date, days: int) -> float | None:
        """Jahreskosten aus den letzten zwölf Monaten des Zählers – wenn er so lange misst.

        Hilft, wenn die Außentemperatur für eine Hochrechnung nach Gradtagen noch fehlt.
        """
        meter = cfg["meter"]
        year_start = today - timedelta(days=364)
        first = await self._first_data_day(meter, year_start, today)
        if first is None or (first - year_start).days > 35:
            return None
        value = await self._stat_change(meter, year_start, today)
        if value is None:
            return None
        factor = cfg["oil_factor"] if cfg["source"] == "oil" else cfg["factor"]
        year_kwh = energy_kwh(value, cfg["meter_unit"], factor, cfg["source"])
        if not year_kwh:
            return None
        period_kwh = float(cfg.get("kwh_total") or ((cfg.get("kwh") or 0) + (cfg.get("ww_kwh") or 0)))
        energy = cfg.get("cost_energy")
        if energy is None or period_kwh <= 0:
            return None
        if cfg.get("meter_scope") != "total" and cfg.get("ww_kwh"):
            year_kwh += float(cfg["ww_kwh"]) * 365 / max(days, 1)  # Warmwasser-Zähler eigens, grob aufs Jahr
        base_part = max(0.0, float(cost["period_cost"]) - float(energy))
        return round(year_kwh * float(energy) / period_kwh + base_part * 365 / max(days, 1), 2)

    def _room_costs(self, cur: dict[str, Any], period_cost: float, cfg: dict[str, Any]) -> list[dict[str, Any]]:
        """Heizkosten je Raum: nach Ventilöffnung × Stunden (bzw. der Bericht-Kennzahl)."""
        kwh = float(cfg.get("kwh") or 0)
        ww = float(cfg.get("ww_kwh") or 0)
        heat_part = kwh / (kwh + ww) if kwh + ww > 0 else 1.0
        metric = self.report_metric(cur)
        values = {name: metric_value(r, metric) for name, r in cur["rooms"].items()}
        total = sum(values.values())
        if total <= 0:
            return []
        heat_cost = period_cost * heat_part
        return sorted(
            (
                {"name": name, "share": round(100 * v / total, 1), "cost": round(heat_cost * v / total, 2), "value": round(v, 1), "metric": metric}
                for name, v in values.items()
                if v > 0
            ),
            key=lambda r: -r["share"],
        )

    def _source_input_kwh(self, value: float | None, unit: str | None, source: dict[str, Any]) -> float | None:
        """Zählerstand einer Quelle in kWh Einsatz umrechnen (kWh, Wh, m³, L, kg …)."""
        if value is None:
            return None
        u = str(unit or "").strip().lower().replace("³", "3")
        kind = source.get("type")
        factor = float(source.get("factor") or 1.0)
        if u in ("kwh", "wh", "mwh"):
            return energy_kwh(value, unit, 1.0, kind)
        if u in ("m3", "m^3", "l", "liter", "liters", "litre", "litres") or kind == "oil":
            return energy_kwh(value, unit, factor, kind)
        return round(float(value) * factor, 3)

    async def _source_period(self, source: dict[str, Any], start: date, end: date) -> dict[str, Any] | None:
        """Eine Quelle für den Zeitraum: Einsatz, Wärme, Kosten und Tageswerte."""
        meter = source.get("meter")
        heat_entity = source.get("heat_entity")
        if not meter and not heat_entity:
            return None
        input_kwh: float | None = None
        heat_kwh: float | None = None
        daily: dict[str, dict[str, float]] = {}
        if meter:
            try:
                value = await self._stat_change(meter, start, end)
            except Exception:  # noqa: BLE001 – ohne Recorder keine Statistik
                value = None
            input_kwh = self._source_input_kwh(value, self._unit_of(meter), source)
            rows = await self._stat_rows(meter, start, end, "change")
            for ts, amount in rows.items():
                day = dt_util.as_local(dt_util.utc_from_timestamp(ts)).date().isoformat()
                kwh = self._source_input_kwh(amount, self._unit_of(meter), source) or 0.0
                daily.setdefault(day, {"kwh": 0.0, "heat": 0.0, "cost": 0.0})["kwh"] += kwh
        if source.get("basis") == "heat":
            heat_kwh = input_kwh
        elif heat_entity:
            try:
                heat_value = await self._stat_change(heat_entity, start, end)
            except Exception:  # noqa: BLE001
                heat_value = None
            heat_kwh = energy_kwh(heat_value, self._unit_of(heat_entity), 1.0, None)
            rows = await self._stat_rows(heat_entity, start, end, "change")
            for ts, amount in rows.items():
                day = dt_util.as_local(dt_util.utc_from_timestamp(ts)).date().isoformat()
                daily.setdefault(day, {"kwh": 0.0, "heat": 0.0, "cost": 0.0})["heat"] += (
                    energy_kwh(amount, self._unit_of(heat_entity), 1.0, None) or 0.0
                )
        else:
            heat_kwh = source_heat_kwh(input_kwh, source)
        price = float(source.get("price_now") or source.get("price") or 0.0)
        cost = source_cost(input_kwh, source, price)
        for _day, row in daily.items():
            if not row.get("heat") and input_kwh is not None and source.get("basis") != "heat":
                row["heat"] = round(row["kwh"] * float(source.get("efficiency") or 1.0), 3)
            row["cost"] = round(row["kwh"] * price, 3)
        cop = None
        if source.get("type") == "heatpump" and heat_kwh is not None and input_kwh:
            cop = round(heat_kwh / input_kwh, 2) if input_kwh >= 1.0 else None
        return {
            **source,
            "input_kwh": round(input_kwh, 2) if input_kwh is not None else None,
            "heat_kwh": round(heat_kwh, 2) if heat_kwh is not None else None,
            "cost": cost,
            "price": round(price, 4),
            "cop": cop,
            "daily": {day: {key: round(value, 3) for key, value in row.items()} for day, row in daily.items()},
        }

    async def _energy_multi(self, cfg: dict[str, Any], start: date, end: date) -> dict[str, Any]:
        """Mehrere Wärmequellen: Quellen einzeln rechnen und zu einem Ergebnis bündeln."""
        sources: list[dict[str, Any]] = []
        for source in cfg.get("sources") or []:
            item = await self._source_period(source, start, end)
            if item is not None:
                sources.append(item)
        if not sources:
            return {"energy": cfg}
        input_total = sum(float(item.get("input_kwh") or 0) for item in sources)
        heat_total = sum(float(item.get("heat_kwh") or 0) for item in sources)
        cost_total = sum(float(item.get("cost") or 0) for item in sources)
        ww_kwh = 0.0
        ww_cost = 0.0
        ww_daily: dict[str, float] = {}
        if cfg.get("ww_meter"):
            try:
                value = await self._stat_change(cfg["ww_meter"], start, end)
            except Exception:  # noqa: BLE001
                value = None
            ww_kwh = self._source_input_kwh(value, self._unit_of(cfg["ww_meter"]), sources[0]) or 0.0
            ww_cost = ww_kwh * float(sources[0].get("price") or 0)
            rows = await self._stat_rows(cfg["ww_meter"], start, end, "change")
            for ts, amount in rows.items():
                day = dt_util.as_local(dt_util.utc_from_timestamp(ts)).date().isoformat()
                ww_daily[day] = ww_daily.get(day, 0.0) + (
                    self._source_input_kwh(amount, self._unit_of(cfg["ww_meter"]), sources[0]) or 0.0
                )
        total_input = input_total + ww_kwh
        total_cost = cost_total + ww_cost
        cfg["sources"] = [
            {**item, "share": round(100 * float(item.get("heat_kwh") or 0) / heat_total, 1) if heat_total else 0.0}
            for item in sources
        ]
        cfg["kwh"] = round(input_total, 2)
        cfg["heat_kwh"] = round(heat_total, 2) if heat_total else None
        cfg["ww_kwh"] = round(ww_kwh, 2) if ww_kwh else None
        cfg["cost_energy"] = round(total_cost, 2) if total_cost else None
        cfg["price"] = round(total_cost / total_input, 4) if total_input > 0 else 0.0
        cfg["price_paid"] = cfg["price"]
        cfg["source"] = "mixed"
        cfg["source_name"] = " + ".join(item["name"] for item in sources)
        cfg["mixed"] = True
        cfg["buffer"] = self._buffer_summary()
        daily: dict[str, dict[str, float]] = {}
        for item in sources:
            for day, row in (item.get("daily") or {}).items():
                target = daily.setdefault(day, {"kwh": 0.0, "ww": 0.0, "heat": 0.0, "cost": 0.0})
                target["kwh"] += float(row.get("kwh") or 0)
                target["heat"] += float(row.get("heat") or 0)
                target["cost"] += float(row.get("cost") or 0)
        for day, kwh in ww_daily.items():
            target = daily.setdefault(day, {"kwh": 0.0, "ww": 0.0, "heat": 0.0, "cost": 0.0})
            target["ww"] += kwh
            target["cost"] += kwh * float(sources[0].get("price") or 0)
        home = self.data["home"]
        outdoor_more = await self._outdoor_days(start, end)
        series: list[dict[str, Any]] = []
        day = start
        while day <= end:
            key = day.isoformat()
            vals = daily.get(key, {})
            h = home.get(key) or {}
            n = h.get("outdoor_n_s") or 0
            outdoor = round(h["outdoor_s"] / n, 1) if n else outdoor_more.get(key)
            series.append({
                "date": key,
                "kwh": round(float(vals.get("kwh") or 0), 3),
                "ww": round(float(vals.get("ww") or 0), 3),
                "heat": round(float(vals.get("heat") or 0), 3),
                "cost": round(float(vals.get("cost") or 0), 3),
                "outdoor": outdoor,
            })
            day += timedelta(days=1)
        cfg["daily"] = series
        cfg["outdoor_days"] = sum(1 for item in series if item["outdoor"] is not None)
        cfg["curve"] = heating_curve(item for item in series if item["date"] != end.isoformat())
        self._heat_prices(cfg)
        return {"energy": cfg}

    async def async_energy_extras(self, start: date, end: date) -> dict[str, Any]:
        """Zählerstände und Öltank für den Berichtszeitraum holen."""
        cfg = self.energy_config()
        has_source = any(item.get("meter") or item.get("heat_entity") for item in cfg.get("sources") or [])
        if not cfg["enabled"] or (not has_source and not cfg["tank_entity"] and not cfg["oil_market_entity"]):
            return {"energy": cfg}
        cfg["days"] = (end - start).days + 1
        if cfg.get("mixed"):
            return await self._energy_multi(cfg, start, end)
        if cfg["source"] == "oil":
            cfg["price"] = self._oil_price_kwh(cfg)
        try:
            tank = await self._tank_summary(cfg["tank_entity"], cfg)
            if tank is not None:
                cfg["tank"] = tank
            market = await self._market_summary(cfg)
            if market is not None:
                cfg["oil_market"] = market
            if cfg["meter"]:
                value = await self._stat_change(cfg["meter"], start, end)
                if value is not None:
                    cfg["meter_value"] = value
                    factor = cfg["oil_factor"] if cfg["source"] == "oil" else cfg["factor"]
                    cfg["kwh"] = energy_kwh(value, cfg["meter_unit"], factor, cfg["source"])
                    unit = (cfg["meter_unit"] or "").strip().lower().replace("³", "3")
                    if unit in ("m3", "m^3"):
                        cfg["m3"] = value
                    if cfg["source"] == "oil":
                        if unit in ("l", "liter", "liters", "litre", "litres"):
                            cfg["liter"] = value
                        elif unit in ("m3", "m^3"):
                            cfg["liter"] = value * 1000.0
                    t_factor = cfg["oil_factor"] if cfg["source"] == "oil" else cfg["factor"]
                    cfg["price"] = self._tariff_price(cfg["tariff"], cfg["price"], t_factor)
                    avg = await self._tariff_average(cfg["tariff"], start, end, t_factor)
                    if avg is not None:
                        cfg["price"] = avg
                        cfg["price_avg"] = round(avg, 4)
                        cfg["price_source"] = "history"
                    else:
                        cfg["price_source"] = "current"
            elif tank is not None and tank.get("consumed_l") is not None:
                cfg["liter"] = tank["consumed_l"]
                cfg["kwh"] = tank.get("consumed_kwh")
                cfg["price_source"] = "tank"
            if cfg["heat_entity"]:
                heat = await self._stat_change(cfg["heat_entity"], start, end)
                if heat is not None:
                    cfg["heat_kwh"] = energy_kwh(heat, self._unit_of(cfg["heat_entity"]), 1.0)
            if cfg["pv_entity"]:
                pv = await self._stat_change(cfg["pv_entity"], start, end)
                if pv is not None:
                    pv_kwh = energy_kwh(pv, self._unit_of(cfg["pv_entity"]), 1.0)
                    cfg["pv_kwh"] = pv_kwh
                    split = pv_split(pv_kwh, cfg.get("pv_self_use"))
                    if split:
                        cfg.update(split)
            await self._energy_more(cfg, start, end)
        except Exception:
            _LOGGER.debug("Energie-Statistik für den Bericht nicht verfügbar", exc_info=True)
        return {"energy": cfg}

    async def _energy_more(self, cfg: dict[str, Any], start: date, end: date) -> None:
        """Warmwasser, Hausstrom, Arbeitszahl und Kosten Stunde für Stunde."""
        factor = cfg["oil_factor"] if cfg["source"] == "oil" else cfg["factor"]

        async def kwh_of(entity: str | None, src: str | None = None) -> float | None:
            if not entity:
                return None
            value = await self._stat_change(entity, start, end)
            return energy_kwh(value, self._unit_of(entity), factor, src) if value is not None else None

        async def kwh_since(entity: str, first: date, src: str | None = None) -> float | None:
            value = await self._stat_change(entity, first, end)
            return energy_kwh(value, self._unit_of(entity), factor, src) if value is not None else None

        async def later_start(entity: str | None) -> date | None:
            """Erster Messtag, falls ein Zähler erst nach dem Zeitraumbeginn aufzeichnet."""
            first = await self._first_data_day(entity, start, end) if entity else None
            return first if first is not None and first > start else None

        cfg["ww_kwh"] = await kwh_of(cfg.get("ww_meter"), cfg["source"])
        ww_measured = cfg.get("ww_kwh")
        total_scope = cfg.get("meter_scope") == "total" and cfg.get("kwh") is not None and bool(cfg.get("meter"))
        ww_share: float | None = None
        if total_scope:
            # Zähler misst Heizung + Warmwasser: Warmwasser-Zähler teilt nur auf, zählt nicht dazu.
            # Zeichnet er erst später auf, gilt sein Anteil aus der gemeinsamen Zeit für den ganzen Zeitraum.
            total = float(cfg["kwh"])
            ww_est = cfg.get("ww_kwh")
            ww_from = await later_start(cfg.get("ww_meter"))
            if ww_from is not None and ww_est is not None:
                both = await kwh_since(cfg["meter"], ww_from, cfg["source"])
                if both and both > 0:
                    ww_share = max(0.0, min(1.0, float(ww_est) / both))
                    ww_est = total * ww_share
                    cfg["ww_from"] = ww_from.isoformat()
            elif ww_est is not None and total > 0:
                ww_share = max(0.0, min(1.0, float(ww_est) / total))
            heat, ww = split_total(total, ww_est)
            cfg["kwh_total"] = round(total, 2)
            cfg["kwh"] = heat
            cfg["ww_kwh"] = ww
        cfg["ww_heat_kwh"] = await kwh_of(cfg.get("ww_heat_entity"))
        cfg["grid_kwh"] = await kwh_of(cfg.get("grid_entity"))
        cfg["feed_kwh"] = await kwh_of(cfg.get("feed_entity"))
        cfg["batt_in_kwh"] = await kwh_of(cfg.get("batt_in_entity"))
        cfg["batt_out_kwh"] = await kwh_of(cfg.get("batt_out_entity"))
        cfg["house_kwh"] = await kwh_of(cfg.get("house_entity"))
        if cfg.get("house_computed"):
            # Kein eigener Hauszähler: aus Netzbezug, PV, Einspeisung und Akku errechnen
            pv_kwh = await kwh_of(cfg.get("pv_entity"))
            if cfg.get("grid_kwh") is not None and pv_kwh is not None and cfg.get("feed_kwh") is not None:
                cfg["house_kwh"] = round(max(0.0, cfg["grid_kwh"] + pv_kwh - cfg["feed_kwh"]
                    + (cfg.get("batt_out_kwh") or 0) - (cfg.get("batt_in_kwh") or 0)), 2)
        if cfg["source"] == "heatpump":
            heat_in = cfg.get("kwh")
            heat_from = await later_start(cfg.get("heat_entity")) if cfg.get("meter") else None
            if heat_from is not None:
                # Wärmemenge erst seit später: Arbeitszahl nur über die gemeinsame Zeit
                part = await kwh_since(cfg["meter"], heat_from, cfg["source"])
                if part is not None and total_scope and ww_share is not None:
                    part *= 1 - ww_share
                heat_in = part
                cfg["cop_from"] = heat_from.isoformat()
            cfg["cop"] = ratio(cfg.get("heat_kwh"), heat_in)
            cfg["cop_ww"] = ratio(cfg.get("ww_heat_kwh"), ww_measured if total_scope else cfg.get("ww_kwh"))
            if cfg.get("heat_elec_entity"):
                # Zweite Sicht: Strom fürs Heizen, wie die Wärmepumpe ihn selbst zählt
                if heat_from is not None:
                    vendor = await kwh_since(cfg["heat_elec_entity"], heat_from)
                else:
                    vendor = await kwh_of(cfg["heat_elec_entity"])
                cfg["heat_elec_kwh"] = round(vendor, 2) if vendor is not None else None
                cfg["cop_vendor"] = ratio(cfg.get("heat_kwh"), vendor)
        used = (cfg.get("kwh") or 0) + (cfg.get("ww_kwh") or 0)
        if cfg.get("house_kwh") and cfg["source"] in ("electric", "heatpump") and used:
            cfg["house_share"] = round(100 * used / cfg["house_kwh"], 1)
        if not cfg.get("meter"):
            return
        hours = await self._energy_hours(cfg, start, end, factor)
        if not hours:
            return
        result = hourly_cost(hours, float(cfg.get("price") or 0))
        daily = result.pop("daily")
        priced = any(h.get("price") is not None for h in hours)
        electric = cfg["source"] in ("electric", "heatpump")
        if priced or any(h.get("self") for h in hours):
            cfg["cost_energy"] = result["cost"]
            cfg["price_paid"] = result["price_paid"]
            cfg["cheap_share"] = result["cheap_share"] if electric and cfg.get("tariff_dynamic") else None
            cfg["self_kwh"] = result["self_kwh"]
            cfg["batt_kwh"] = result["batt_kwh"]
            cfg["billed_kwh"] = result["billed_kwh"]
            if result["price_avg"] is not None:
                cfg["price_avg"] = result["price_avg"]
        if priced:
            cfg["week"] = week_grid(hours)
            if electric and cfg.get("tariff_dynamic"):
                cfg["shift_eur"] = shift_potential(hours)
                if result["price_avg"] is not None and result["price_paid"] is not None:
                    paid_kwh = result["billed_kwh"] + result["batt_kwh"]
                    cfg["tariff_saving"] = round((result["price_avg"] - result["price_paid"]) * paid_kwh, 2)
        home = self.data["home"]
        outdoor_more = await self._outdoor_days(start, end)
        series = []
        day = start
        while day <= end:
            key = day.isoformat()
            vals = daily.get(key, {})
            h = home.get(key) or {}
            n = h.get("outdoor_n_s") or 0
            outdoor = round(h["outdoor_s"] / n, 1) if n else outdoor_more.get(key)
            day_kwh, day_ww = vals.get("kwh", 0.0), vals.get("ww", 0.0)
            if total_scope and cfg.get("kwh_total"):
                share = float(cfg.get("ww_kwh") or 0) / float(cfg["kwh_total"])
                day_kwh, day_ww = round(day_kwh * (1 - share), 2), round(day_kwh * share, 2)
            series.append({
                "date": key,
                "kwh": day_kwh,
                "ww": day_ww,
                "cost": vals.get("cost", 0.0),
                "outdoor": outdoor,
            })
            day += timedelta(days=1)
        cfg["daily"] = series
        # Für die Hochrechnung: an wie vielen Tagen die Außentemperatur bekannt ist
        cfg["outdoor_days"] = sum(1 for d in series if d["outdoor"] is not None)
        cfg["curve"] = heating_curve(d for d in series if d["date"] != end.isoformat())
        self._heat_prices(cfg)

    async def async_ha_energy_suggestions(self) -> dict[str, Any]:
        """Was im Energie-Dashboard von Home Assistant schon eingetragen ist – als Vorschlag."""
        try:
            from homeassistant.components.energy.data import async_get_manager

            manager = await async_get_manager(self.hass)
            prefs = manager.data
        except Exception:  # noqa: BLE001 – Energie-Dashboard nicht eingerichtet
            prefs = None
        cfg = self.energy_config() if self.hub is not None else {}
        source = cfg.get("primary_source") or cfg.get("source")
        items = suggest_from_ha_energy(prefs, source)
        for item in items:
            current = self.hub.opt(item["key"]) if self.hub is not None else None
            item["current"] = current
            item["empty"] = current in (None, "", 0, 0.0)
            if isinstance(item["value"], str):
                state = self.hass.states.get(item["value"])
                item["name"] = state.name if state is not None else item["value"]
        return {"found": bool(prefs), "items": items}

    def _heat_prices(self, cfg: dict[str, Any]) -> None:
        """Was kostet 1 kWh Wärme – eigene Heizung und Vergleich."""
        source = cfg["source"]
        kwh = float(cfg.get("kwh") or 0)
        ww = float(cfg.get("ww_kwh") or 0)
        used = kwh + ww
        eff_price = cfg["cost_energy"] / used if cfg.get("cost_energy") is not None and used > 0 else cfg.get("price")
        paid = cfg.get("price_paid") or cfg.get("price")
        own = grid_only = None
        if source == "mixed":
            heat = float(cfg.get("heat_kwh") or 0)
            own = float(cfg["cost_energy"]) / heat if cfg.get("cost_energy") is not None and heat > 0 else None
            grid_only = None
        elif source == "heatpump":
            cop, cop_ww = cfg.get("cop") or cfg.get("efficiency") or None, cfg.get("cop_ww") or cfg.get("cop")
            if cop and used > 0:
                mix = (kwh * cop + ww * (cop_ww or cop)) / used
                own = eff_price / mix if eff_price else None
                grid_only = paid / mix if paid else None
        elif source == "electric":
            own, grid_only = eff_price, paid
        elif source in ("gas", "oil"):
            own = eff_price / 0.9 if eff_price else None
        elif source == "district":
            own = eff_price
        cfg["heat_prices"] = heat_prices(
            source, own, grid_only,
            float(cfg.get("compare_gas") or 0), float(cfg.get("compare_oil") or 0), float(cfg.get("compare_power") or 0),
            cop_guess=3.5,
        )

    async def _outdoor_days(self, start: date, end: date) -> dict[str, float]:
        """Tagesmittel der Außentemperatur aus der Statistik der eigenen Wetterstation (falls gewählt).

        Raumklima speichert die Außentemperatur erst, seit es läuft – für ältere Tage hilft die
        Langzeitstatistik eines Außenfühlers (Heizkennlinie, Hochrechnung).
        """
        entity = self.hub.opt("outdoor_temp_entity") if self.hub is not None else None
        if not entity:
            return {}
        from homeassistant.components.recorder import get_instance
        from homeassistant.components.recorder.statistics import statistics_during_period

        first = dt_util.as_utc(dt_util.start_of_local_day(start))
        last = dt_util.as_utc(dt_util.start_of_local_day(end + timedelta(days=1)))
        try:
            result = await get_instance(self.hass).async_add_executor_job(
                statistics_during_period, self.hass, first, last, {entity}, "day", None, {"mean"},
            )
        except Exception:  # noqa: BLE001 – dann eben nur Raumklimas eigene Werte
            return {}
        out: dict[str, float] = {}
        for row in result.get(entity) or []:
            value, stamp = row.get("mean"), row.get("start")
            if value is None or stamp is None:
                continue
            if not isinstance(stamp, datetime):
                stamp = dt_util.utc_from_timestamp(float(stamp))
            out[dt_util.as_local(stamp).date().isoformat()] = round(float(value), 1)
        return out

    async def _energy_hours(self, cfg: dict[str, Any], start: date, end: date, factor: float) -> list[dict[str, Any]]:
        """Stundenwerte: Verbrauch Heizung/Warmwasser, Preis, Anteil aus PV/Batterie."""
        meter = await self._stat_rows(cfg["meter"], start, end, "change")
        if not meter:
            return []
        total_scope = cfg.get("meter_scope") == "total"
        ww = (
            await self._stat_rows(cfg.get("ww_meter"), start, end, "change")
            if cfg.get("ww_meter") and not total_scope
            else {}
        )
        electric = cfg["source"] in ("electric", "heatpump")
        house = grid = charge = discharge = {}
        computed = False
        if electric and (cfg.get("house_entity") or cfg.get("house_computed")) and cfg.get("grid_entity"):
            grid = await self._stat_rows(cfg["grid_entity"], start, end, "change")
            if cfg.get("batt_in_entity") and cfg.get("batt_out_entity"):
                charge = await self._stat_rows(cfg["batt_in_entity"], start, end, "change")
                discharge = await self._stat_rows(cfg["batt_out_entity"], start, end, "change")
            if cfg.get("house_entity"):
                house = await self._stat_rows(cfg["house_entity"], start, end, "change")
            else:
                def in_kwh(rows: dict[float, float], entity: str) -> dict[float, float]:
                    unit = self._unit_of(entity)
                    return {ts: energy_kwh(v, unit, 1.0) or 0.0 for ts, v in rows.items()}

                pv_rows = await self._stat_rows(cfg["pv_entity"], start, end, "change")
                feed_rows = await self._stat_rows(cfg["feed_entity"], start, end, "change")
                house = computed_house(
                    in_kwh(grid, cfg["grid_entity"]), in_kwh(pv_rows, cfg["pv_entity"]), in_kwh(feed_rows, cfg["feed_entity"]),
                    in_kwh(charge, cfg["batt_in_entity"]) if charge else None,
                    in_kwh(discharge, cfg["batt_out_entity"]) if discharge else None,
                )
                computed = True
        keys = sorted(set(meter) | set(ww))
        price_keys = sorted(set(keys) | set(charge) | set(grid))
        prices: list[dict[float, float]] = []
        for eid in self.hub.tariff_entities():
            prices.append(await self._price_hours(eid, price_keys, factor))
        unit_m = self._unit_of(cfg["meter"])
        unit_w = self._unit_of(cfg["ww_meter"]) if cfg.get("ww_meter") else None
        unit_h = ("kWh" if computed else self._unit_of(cfg["house_entity"])) if house else None
        unit_g = self._unit_of(cfg["grid_entity"]) if grid else None
        unit_c = self._unit_of(cfg["batt_in_entity"]) if charge else None
        unit_d = self._unit_of(cfg["batt_out_entity"]) if discharge else None

        def price_at(ts: float) -> float | None:
            return next((p[ts] for p in prices if ts in p), None)

        batt_rows: dict[float, dict[str, Any]] = {}
        if charge or discharge:
            # Akku: auch Stunden ohne Wärmepumpe zählen, denn dort wird geladen
            for ts in sorted(set(house) & set(grid)):
                batt_rows[ts] = {
                    "ts": ts,
                    "house": energy_kwh(house[ts], unit_h, 1.0),
                    "grid": energy_kwh(grid[ts], unit_g, 1.0),
                    "charge": energy_kwh(charge.get(ts, 0.0), unit_c, 1.0) or 0.0,
                    "discharge": energy_kwh(discharge.get(ts, 0.0), unit_d, 1.0) or 0.0,
                    "price": price_at(ts),
                }
            cfg["batt"] = battery_shares(list(batt_rows.values()))
        if house and grid:
            # Strom im ganzen Haus: jede Stunde Netzbezug × Preis dieser Stunde
            g_kwh = g_cost = 0.0
            for ts, raw in grid.items():
                kwh_g = energy_kwh(raw, unit_g, 1.0) or 0.0
                if kwh_g <= 0:
                    continue
                p = price_at(ts)
                g_kwh += kwh_g
                g_cost += kwh_g * (p if p is not None else float(cfg.get("price") or 0))
            cfg["grid_hours_kwh"] = round(g_kwh, 2)
            cfg["grid_hours_cost"] = round(g_cost, 2)
        rows = []
        for ts in keys:
            share = batt = batt_price = None
            if ts in batt_rows:
                share, batt, batt_price = batt_rows[ts]["self"], batt_rows[ts]["batt"], batt_rows[ts]["batt_price"]
            elif ts in house and ts in grid:
                share = self_share(energy_kwh(house[ts], unit_h, 1.0), energy_kwh(grid[ts], unit_g, 1.0))
            local = dt_util.as_local(dt_util.utc_from_timestamp(ts))
            rows.append({
                "ts": ts,
                "day": local.date().isoformat(),
                "local": local,
                "kwh": energy_kwh(meter.get(ts, 0.0), unit_m, factor, cfg["source"]) or 0.0,
                "ww": energy_kwh(ww.get(ts, 0.0), unit_w, factor, cfg["source"]) or 0.0,
                "price": price_at(ts),
                "self": share,
                "batt": batt,
                "batt_price": batt_price,
            })
        return rows

    async def _stat_rows(self, entity_id: str | None, start: date, end: date, kind: str) -> dict[float, float]:
        """Stundenwerte einer Entität aus der Langzeitstatistik: {Zeitstempel: Wert}."""
        if not entity_id:
            return {}
        from homeassistant.components.recorder import get_instance
        from homeassistant.components.recorder.statistics import statistics_during_period

        first = dt_util.as_utc(dt_util.start_of_local_day(start))
        last = dt_util.as_utc(dt_util.start_of_local_day(end + timedelta(days=1)))
        try:
            result = await get_instance(self.hass).async_add_executor_job(
                statistics_during_period, self.hass, first, last, {entity_id}, "hour", None, {kind},
            )
        except Exception:  # noqa: BLE001 – ohne Statistik keine Stundenwerte
            return {}
        out: dict[float, float] = {}
        for row in result.get(entity_id) or []:
            value, stamp = row.get(kind), row.get("start")
            if value is None or stamp is None:
                continue
            if isinstance(stamp, datetime):
                stamp = stamp.timestamp()
            out[float(stamp)] = float(value)
        return out

    async def _price_hours(self, entity_id: str, keys: list[float], factor: float) -> dict[float, float]:
        """Preis je Stunde in €/kWh brutto – aus der Statistik, sonst aus dem Verlauf."""
        if not keys:
            return {}
        start = dt_util.as_local(dt_util.utc_from_timestamp(keys[0])).date()
        end = dt_util.as_local(dt_util.utc_from_timestamp(keys[-1])).date()
        unit = self._unit_of(entity_id)
        means = await self._stat_rows(entity_id, start, end, "mean")
        missing = [k for k in keys if k not in means]
        if missing:
            means.update(await self._history_means(entity_id, missing))
        return {k: self._normalize_tariff(v, unit, factor) for k, v in means.items() if k in set(keys) and v > 0}

    async def _history_means(self, entity_id: str, keys: list[float]) -> dict[float, float]:
        """Preis-Sensoren ohne Statistik (z. B. ohne state_class): Mittel aus dem Verlauf."""
        from homeassistant.components.recorder import get_instance
        from homeassistant.components.recorder.history import state_changes_during_period

        first = dt_util.utc_from_timestamp(keys[0]) - timedelta(hours=1)
        last = dt_util.utc_from_timestamp(keys[-1] + 3600)
        try:
            result = await get_instance(self.hass).async_add_executor_job(
                lambda: state_changes_during_period(
                    self.hass, first, last, entity_id, include_start_time_state=True,
                )
            )
        except Exception:  # noqa: BLE001 – ohne Verlauf bleibt die Reserve-Quelle
            return {}
        points = []
        for st in result.get(entity_id) or []:
            try:
                points.append((st.last_changed.timestamp(), float(st.state)))
            except (TypeError, ValueError, AttributeError):
                continue
        return step_means(points, keys)

    async def _market_summary(self, cfg: dict[str, Any]) -> dict[str, Any] | None:
        """Marktpreis der optionalen Preis-Entität und der 30-Tage-Vergleich."""
        entity = cfg.get("oil_market_entity")
        if not entity:
            return None
        state = self.hass.states.get(entity)
        if state is None:
            return None
        unit = state.attributes.get("unit_of_measurement") or cfg.get("oil_market_unit")
        factor = float(cfg.get("oil_factor") or 10.0)
        try:
            value = price_per_litre(float(state.state), unit, factor)
        except (TypeError, ValueError):
            value = None
        avg = price_per_litre(await self._price_average(entity, 30), unit, factor)
        your_price = float(cfg.get("oil_price") or 0)
        return {
            "entity": entity,
            "unit": unit,
            "value": round(value, 3) if value is not None else None,
            "avg_30d": round(avg, 3) if avg is not None else None,
            "delta_avg": round(value - avg, 3) if value is not None and avg is not None else None,
            "vs_your_price": round(value - your_price, 3) if value is not None and your_price > 0 else None,
        }

    async def _price_average(self, entity_id: str, days: int = 30) -> float | None:
        """Mittelwert einer Preis-Entität aus der Statistik."""
        from homeassistant.components.recorder import get_instance
        from homeassistant.components.recorder.statistics import statistics_during_period

        now = dt_util.utcnow()
        first = dt_util.as_utc(dt_util.start_of_local_day((now - timedelta(days=days)).date()))
        last = dt_util.as_utc(dt_util.start_of_local_day(now.date() + timedelta(days=1)))
        try:
            result = await get_instance(self.hass).async_add_executor_job(
                statistics_during_period,
                self.hass,
                first,
                last,
                {entity_id},
                "day",
                None,
                {"mean"},
            )
        except Exception:  # noqa: BLE001 – ohne Statistik bleibt der aktuelle Preis
            return None
        values = [float(row["mean"]) for row in result.get(entity_id) or [] if row.get("mean") is not None]
        return sum(values) / len(values) if values else None

    def _oil_price_kwh(self, cfg: dict[str, Any]) -> float:
        """Ölpreis von €/Liter auf €/kWh umrechnen."""
        factor = float(cfg.get("oil_factor") or 10.0)
        oil = float(cfg.get("oil_price") or 0)
        return round(oil / factor, 4) if oil > 0 and factor > 0 else 0.0

    async def _tank_summary(self, entity_id: str | None, cfg: dict[str, Any]) -> dict[str, Any] | None:
        """Aktuellen Tankfüllstand und die tägliche Historie auswerten."""
        if not entity_id:
            return None
        state = self.hass.states.get(entity_id)
        current = None
        unit = cfg.get("tank_unit")
        if state is not None:
            unit = state.attributes.get("unit_of_measurement") or unit
            try:
                current = float(state.state)
            except (TypeError, ValueError):
                current = None
        today = dt_util.now().date()
        history = await self._tank_history(entity_id, today - timedelta(days=15))
        return tank_summary(
            history,
            current,
            unit,
            capacity_l=cfg.get("tank_capacity") or 0,
            min_percent=cfg.get("tank_min") or 20,
            factor_kwh_per_l=cfg.get("oil_factor") or 10,
            oil_price_per_l=cfg.get("oil_price") or 0,
            today=today,
        )

    async def _tank_history(self, entity_id: str, start: date) -> list[tuple[date, float]]:
        """Tägliche Mittelwerte des Tankfüllstands aus der Statistik."""
        from homeassistant.components.recorder import get_instance
        from homeassistant.components.recorder.statistics import statistics_during_period

        first = dt_util.as_utc(dt_util.start_of_local_day(start))
        last = dt_util.as_utc(dt_util.start_of_local_day(dt_util.now().date() + timedelta(days=1)))
        try:
            result = await get_instance(self.hass).async_add_executor_job(
                statistics_during_period,
                self.hass,
                first,
                last,
                {entity_id},
                "day",
                None,
                {"mean"},
            )
        except Exception:
            _LOGGER.debug("Tank-Statistik nicht verfügbar", exc_info=True)
            return []
        out: list[tuple[date, float]] = []
        for row in result.get(entity_id) or []:
            mean = row.get("mean")
            stamp = row.get("start")
            if mean is None or stamp is None:
                continue
            try:
                day = dt_util.as_local(dt_util.utc_from_timestamp(float(stamp))).date()
            except (TypeError, ValueError, OSError):
                continue
            out.append((day, float(mean)))
        return out

    def _unit_of(self, entity_id: str) -> str | None:
        state = self.hass.states.get(entity_id)
        return state.attributes.get("unit_of_measurement") if state is not None else None

    async def _first_data_day(self, entity_id: str, start: date, end: date) -> date | None:
        """Erster Tag mit Statistik einer Zähler-Entität im Zeitraum (None = keine Daten)."""
        from homeassistant.components.recorder import get_instance
        from homeassistant.components.recorder.statistics import statistics_during_period

        first = dt_util.as_utc(dt_util.start_of_local_day(start))
        last = dt_util.as_utc(dt_util.start_of_local_day(end + timedelta(days=1)))
        try:
            result = await get_instance(self.hass).async_add_executor_job(
                statistics_during_period, self.hass, first, last, {entity_id}, "day", None, {"change"},
            )
        except Exception:  # noqa: BLE001 – ohne Statistik kein Abschneiden
            return None
        for row in result.get(entity_id) or []:
            stamp = row.get("start")
            if stamp is None or row.get("change") is None:
                continue
            if not isinstance(stamp, datetime):
                stamp = dt_util.utc_from_timestamp(float(stamp))
            return dt_util.as_local(stamp).date()
        return None

    async def _stat_change(self, entity_id: str, start: date, end: date) -> float | None:
        """Summierte Änderung einer Zähler-Entität im Zeitraum [start, end]."""
        from homeassistant.components.recorder import get_instance
        from homeassistant.components.recorder.statistics import statistics_during_period

        first = dt_util.as_utc(dt_util.start_of_local_day(start))
        last = dt_util.as_utc(dt_util.start_of_local_day(end + timedelta(days=1)))
        result = await get_instance(self.hass).async_add_executor_job(
            statistics_during_period,
            self.hass,
            first,
            last,
            {entity_id},
            "hour",
            None,
            {"change"},
        )
        rows = result.get(entity_id) or []
        total = sum(float(row.get("change") or 0) for row in rows)
        return total if rows else None

    def _normalize_tariff(self, value: float, unit: str | None, factor: float) -> float:
        """Preis auf €/kWh brutto – dieselbe Rechnung wie in der Steuerung (hub.tariff_value)."""
        return tariff_to_kwh(
            value,
            unit,
            factor,
            str(self.hub.opt(CONF_ENERGY_PRICE_BASIS) or "gross"),
            float(self.hub.opt(CONF_ENERGY_VAT) or 0),
            float(self.hub.opt(CONF_ENERGY_EXTRA_FEE) or 0),
        )

    def _tariff_price(self, entity_id: str | None, fallback: float, factor: float) -> float:
        """Tarif-Entität lesen und auf €/kWh normalisieren."""
        state = self.hass.states.get(entity_id) if entity_id else None
        if state is None:
            return fallback
        try:
            value = float(state.state)
        except (TypeError, ValueError):
            return fallback
        unit = state.attributes.get("unit_of_measurement")
        return self._normalize_tariff(value, unit, factor) or fallback

    async def _tariff_average(self, entity_id: str | None, start: date, end: date, factor: float) -> float | None:
        """Durchschnittspreis aus der Statistik – für dynamische Tarife."""
        if not entity_id:
            return None
        from homeassistant.components.recorder import get_instance
        from homeassistant.components.recorder.statistics import statistics_during_period

        first = dt_util.as_utc(dt_util.start_of_local_day(start))
        last = dt_util.as_utc(dt_util.start_of_local_day(end + timedelta(days=1)))
        result = await get_instance(self.hass).async_add_executor_job(
            statistics_during_period,
            self.hass,
            first,
            last,
            {entity_id},
            "hour",
            None,
            {"mean"},
        )
        rows = result.get(entity_id) or []
        values = [float(row["mean"]) for row in rows if row.get("mean") is not None]
        if not values:
            return None
        unit = self._unit_of(entity_id)
        return self._normalize_tariff(sum(values) / len(values), unit, factor)
