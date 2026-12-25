"""Mehrere Temperaturfühler in einem Raum (#137, Beta).

Große oder offen verbundene Räume haben warme und kalte Ecken. Mit einem einzigen Raumfühler
wurden alle Thermostate auf dessen Wert abgeglichen: Maß er im kühlen Teil 19 °C, heizte auch das
Thermostat im 22 °C warmen Teil weiter. Weitere Fühler lassen sich deshalb einem Thermostat
zuordnen – es regelt dann nach **seinem** Fühler, die übrigen zählen nur schwach mit.

* Ohne Eintrag ändert sich nichts.
* Der Raumfühler aus der Einrichtung bleibt der Hauptfühler: Fenster-Erkennung, Aufheiz-Lernen,
  Schimmelschutz und Vorheizen werten weiter nur ihn aus.
* Fällt ein zugeordneter Fühler aus oder hängt er, gilt für sein Thermostat wieder der Hauptfühler.
* Angezeigt wird der Mittelwert aller Fühler.
* Jeder Fühler hat eine eigene Korrektur; gerechnet wird überall mit dem korrigierten Wert.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.core import callback
from homeassistant.util import dt as dt_util

from .const import CONF_ROOM_SENSORS, CONF_SENSOR_STALE_MINUTES
from .health import Issue
from .logic import clamp, is_valid, to_float
from .msg import tr
from .room_const import FROZEN_FALLBACK_DELTA, FROZEN_MIN_MINUTES

ZONE_OFFSET_MAX = 5.0  # K – Korrektur je Fühler, Grenzen wie beim Hauptfühler
ZONE_WEIGHT_OTHERS = 0.2  # so stark zählen die übrigen Fühler mit
ZONE_PULL_MAX = 0.5  # K – weiter verschieben sie den eigenen Wert nie (sonst heizt eine Ecke für die andere)
ZONE_DOWN_MINUTES = 30  # so lange darf ein weiterer Fühler schweigen, bevor er gemeldet wird
ZONE_VALUE_MIN, ZONE_VALUE_MAX = -30.0, 60.0  # außerhalb: Fühlerfehler


def blend(own: float, others: list[float]) -> float:
    """Eigener Fühler führt, die übrigen ziehen schwach und begrenzt mit."""
    if not others:
        return own
    pull = (sum(others) / len(others) - own) * ZONE_WEIGHT_OTHERS
    return round(own + clamp(pull, -ZONE_PULL_MAX, ZONE_PULL_MAX), 2)


def parse_zones(raw: Any, main_sensor: str) -> list[dict[str, Any]]:
    """Gespeicherte Liste säubern: nur Fühler, keiner doppelt, nicht der Hauptfühler."""
    out: list[dict[str, Any]] = []
    seen = {main_sensor}
    for item in raw if isinstance(raw, list) else []:
        entity = str(item.get("entity") or "") if isinstance(item, dict) else ""
        if not entity.startswith("sensor.") or entity in seen:
            continue
        seen.add(entity)
        offset = clamp(to_float(item.get("offset")) or 0.0, -ZONE_OFFSET_MAX, ZONE_OFFSET_MAX)
        out.append({"entity": entity, "trv": str(item.get("trv") or ""), "offset": round(offset, 1)})
    return out


def ctl(room: Any, value: float | None) -> float | None:
    """Raumwert, nach dem das Haupt-Thermostat regelt (mit weiteren Fühlern gemischt, sonst unverändert)."""
    control = getattr(room, "zone_control", None)
    return value if control is None else control(value)


class ZonesMixin:
    """Weitere Raumfühler auswerten (Teil von RaumklimaController)."""

    def _init_zones(self) -> None:
        # Ohne Hauptfühler gibt es nichts zu ergänzen: dann misst das Thermostat selbst.
        self.zones = parse_zones(self.config.get(CONF_ROOM_SENSORS), self.temp_sensor) if self.temp_sensor else []
        self._zone_seen: dict[str, tuple[float, datetime, float | None]] = {}

    def zones_live(self, raw: Any) -> bool:
        """Nur Zuordnung oder Korrektur geändert? Dann muss der Raum nicht neu laden."""
        return [z["entity"] for z in parse_zones(raw, self.temp_sensor)] == [z["entity"] for z in self.zones]

    def update_zones(self) -> None:
        """Geänderte Zuordnung oder Korrektur sofort übernehmen."""
        self.zones = parse_zones(self.config.get(CONF_ROOM_SENSORS), self.temp_sensor) if self.temp_sensor else []
        self._zone_seen.clear()  # die Vergleichstemperatur gehört zum bisherigen Thermostat
        for zone in self.zones:
            self.note_zone(zone["entity"])
        self.hass.async_create_task(self.async_calibrate())

    # ------------------------------------------------------------ Messwerte
    def _zone_raw(self, entity: str) -> float | None:
        state = self.hass.states.get(entity)
        if state is None or not is_valid(state.state):
            return None
        value = to_float(state.state)
        return value if value is not None and ZONE_VALUE_MIN <= value <= ZONE_VALUE_MAX else None

    def _zone_trv_temp(self, trv: str) -> float | None:
        if trv == self.trv:
            return self.trv_temperature
        extra = self._extra_by_id.get(trv)
        return extra.temperature if extra is not None else None

    @callback
    def note_zone(self, entity: str) -> None:
        """Merken, seit wann der Wert steht und wo das Thermostat dabei lag (für „hängt“)."""
        value = self._zone_raw(entity)
        seen = self._zone_seen.get(entity)
        if value is None or (seen is not None and seen[0] == value):
            return
        trv = next((z["trv"] for z in self.zones if z["entity"] == entity), "")
        self._zone_seen[entity] = (value, dt_util.utcnow(), self._zone_trv_temp(trv))

    def _zone_frozen(self, zone: dict[str, Any]) -> bool:
        """Wie beim Hauptfühler (#94): lange stumm, Wert unverändert, Thermostat aber deutlich bewegt."""
        seen = self._zone_seen.get(zone["entity"])
        state = self.hass.states.get(zone["entity"])
        trv_now = self._zone_trv_temp(zone["trv"])
        if seen is None or state is None or seen[2] is None or trv_now is None:
            return False
        now = dt_util.utcnow()
        limit = max(float(self.config.get(CONF_SENSOR_STALE_MINUTES) or 60), FROZEN_MIN_MINUTES) * 60
        last = getattr(state, "last_reported", None) or state.last_updated
        return (
            (now - last).total_seconds() >= limit
            and (now - seen[1]).total_seconds() >= limit
            and abs(trv_now - seen[2]) >= FROZEN_FALLBACK_DELTA
        )

    def _zone_reading(self, zone: dict[str, Any]) -> float | None:
        """Gültiger Messwert mit eigener Korrektur – sonst ``None``."""
        value = self._zone_raw(zone["entity"])
        return None if value is None or self._zone_frozen(zone) else round(value + zone["offset"], 2)

    # ------------------------------------------------------------ Werte zum Regeln
    def _zone_split(self, trv: str) -> tuple[list[float], list[float]]:
        """Gültige weitere Fühler: (diesem Thermostat zugeordnet, alle übrigen)."""
        own: list[float] = []
        others: list[float] = []
        for zone in self.zones:
            value = self._zone_reading(zone)
            if value is not None:
                (own if zone["trv"] == trv else others).append(value)
        return own, others

    def zone_control(self, value: float | None) -> float | None:
        """Wert, nach dem das Haupt-Thermostat regelt – ohne weitere Fühler unverändert."""
        if value is None or not self.zones or not self.ext_sensor_ok:
            return value
        own, others = self._zone_split(self.trv)
        own.append(value)
        return blend(sum(own) / len(own), others)

    def zone_value(self, trv: str) -> float | None:
        """Wert für ein weiteres Thermostat, dem ein eigener Fühler zugeordnet ist – sonst ``None``."""
        if not self.zones:
            return None
        own, others = self._zone_split(trv)
        if not own:
            return None
        if self.ext_sensor_ok and self._ext_value is not None:
            others.append(self._ext_value)
        return blend(sum(own) / len(own), others)

    # ------------------------------------------------------------ Anzeige
    @property
    def room_temperature(self) -> float | None:
        """Raumtemperatur zum Anzeigen: Mittelwert aller Fühler, bei nur einem dessen Wert."""
        main = self.current_temperature
        if not self.zones:
            return main
        values = [v for v in (self._zone_reading(z) for z in self.zones) if v is not None]
        if not values:
            return main
        if self.ext_sensor_ok and main is not None:
            values.append(main)
        return round(sum(values) / len(values), 2)

    @property
    def coldest_temperature(self) -> float | None:
        """Kälteste Stelle – maßgeblich für den Frostschutz."""
        values = [v for v in (self.current_temperature, *(self._zone_reading(z) for z in self.zones)) if v is not None]
        return min(values) if values else None

    def zones_summary(self) -> list[dict[str, Any]]:
        known = {self.trv, *self._extra_by_id}
        return [
            {
                "entity": z["entity"],
                "trv": z["trv"] if z["trv"] in known else "",
                "offset": z["offset"],
                "value": self._zone_reading(z),
            }
            for z in self.zones
        ]

    def zone_issues(self) -> list[Issue]:
        """Ausgefallene oder hängende weitere Fühler melden."""
        out: list[Issue] = []
        for zone in self.zones:
            if self._zone_reading(zone) is not None:
                continue
            state = self.hass.states.get(zone["entity"])
            since = state.last_changed if state is not None else self._started_at
            if (dt_util.utcnow() - max(since, self._started_at)).total_seconds() < ZONE_DOWN_MINUTES * 60:
                continue  # kurzer Aussetzer oder Home Assistant startet gerade
            out.append(
                Issue(
                    f"zone_sensor:{zone['entity']}",
                    "warn",
                    tr("Weiterer Raumfühler {name} liefert keine Werte", name=state.name if state is not None else zone["entity"]),
                    tr("Batterie oder Funk prüfen. Bis er wieder misst, gilt der Hauptfühler des Raums."),
                )
            )
        return out
