"""Mehrere Heizkörper im Raum: weitere Thermostate laufen mit dem Haupt-Thermostat mit.

Das Haupt-Thermostat regelt wie gewohnt (Entscheidungen, Lernen, Bremse bei zu vielen Befehlen).
Jedes weitere Thermostat bekommt dieselben Befehle – an/aus, Preset, Sollwert – aber mit eigener
Prüfung und Wiederholung (eigener SyncManager) und eigenem Korrekturwert: Offset-Kalibrierung bzw.
Sollwert-Ausgleich nach seiner eigenen Temperatur. Fällt eins aus, heizen die anderen weiter; der
Gesundheitscheck meldet es.
"""

from __future__ import annotations

from datetime import datetime
import logging
from typing import TYPE_CHECKING, Any

from homeassistant.const import ATTR_ENTITY_ID, ATTR_TEMPERATURE
from homeassistant.core import State, callback
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.util import dt as dt_util

from .const import (
    CAL_HYSTERESIS,
    CAL_OFFSET,
    CAL_TARGET,
    CONF_HYSTERESIS_K,
    CONF_ON_PRESET,
    CONF_SYNC_MAX_RETRIES,
    CONF_SYNC_VERIFY_DELAY,
    EXTRA_SETPOINT_HOLD_MIN,
    OFF_HVAC,
    OFF_MIN_TEMP,
    OFF_PRESET,
    OFFSET_MATCH_TOLERANCE,
    OFFSET_MAX,
    OFFSET_MIN,
    OFFSET_STEP,
    ON_PRESET_AUTO,
    ON_PRESET_AVOID,
    ON_PRESET_CANDIDATES,
    SETPOINT_MATCH_TOLERANCE,
    SETPOINT_SHIFT_LIMIT,
    SLOW_RETRY_INTERVAL,
    VALVE_HEATING_MIN,
    VALVE_MIN_STEP,
    VALVE_STALE_MINUTES,
)
from .decision_log import CAT_DEVICE, fmt_temp
from .health import Issue
from .logic import (
    calc_offset,
    calc_target_setpoint,
    choose_on_preset,
    clamp,
    compensated_shift,
    device_step,
    is_valid,
    reading_fresh,
    round_device,
    setpoint_tolerance,
    to_float,
    values_match,
)
from .msg import dec, tr
from .room_zones import ctl
from .state_hold import StateHold
from .sync import SyncJob, SyncManager

if TYPE_CHECKING:
    from .controller import RaumklimaController

_LOGGER = logging.getLogger(__name__)
# "on" fehlt bewusst: beim Tuya TRV602Z öffnet es das Ventil dauerhaft (gemessen: 100 %).
HEAT_PRESETS = frozenset({"manual", "heat", "eco", "comfort", "none"})


class ExtraTrv:
    """Ein weiteres Thermostat im Raum."""

    def __init__(self, controller: RaumklimaController, entity_id: str) -> None:
        self.c = controller
        self.hass = controller.hass
        self.entity_id = entity_id
        self._hold = StateHold()  # kurze Aussetzer überbrücken
        self.cal_entity: str | None = None
        self.valve_sensor: str | None = None
        self.valve_actuator: str | None = None  # direkte Ventilöffnung am eigenen Gerät (#132)
        self._deviation_note: tuple[float, float] | None = None  # zuletzt gemeldete Fühler-Abweichung
        self._last_written: float | None = None  # zuletzt geschriebener Sollwert (#104)
        self._last_written_at: datetime | None = None
        self._last_target: float | None = None  # Ziel, zu dem _last_written gehört
        self._hyst_open: bool | None = None  # Hysterese nach dem eigenen Raumfühler (#137)
        self.sync = SyncManager(
            schedule=controller._schedule,
            run_task=lambda coro: controller.hass.async_create_task(coro),
            is_target_available=self.reachable,
            verify_delay=float(controller.config[CONF_SYNC_VERIFY_DELAY]),
            max_retries=int(controller.config[CONF_SYNC_MAX_RETRIES]),
            slow_interval=SLOW_RETRY_INTERVAL,
            on_change=controller._notify,
            on_event=self._on_event,
        )

    # ------------------------------------------------------------ Gerät
    def discover(self) -> None:
        """Offset-Entität und Ventilstellung am selben Gerät suchen."""
        if self.c.cal_mode == CAL_OFFSET:
            from .config_flow import find_calibration_entity

            self.cal_entity = find_calibration_entity(self.hass, self.entity_id)
        registry = er.async_get(self.hass)
        entry = registry.async_get(self.entity_id)
        if entry and entry.device_id:
            for cand in er.async_entries_for_device(registry, entry.device_id):
                if cand.domain == "sensor" and ("position" in cand.entity_id or cand.translation_key == "position"):
                    self.valve_sensor = cand.entity_id
                    break
        from .valve_finder import ValveFinder

        self.valve_actuator = ValveFinder(self.hass, self.entity_id).find_own_actuator()

    @property
    def name(self) -> str:
        st = self.state
        if st is not None and st.name:
            return st.name
        registry = er.async_get(self.hass)
        entry = registry.async_get(self.entity_id)
        if entry and entry.device_id:
            dev = dr.async_get(self.hass).async_get(entry.device_id)
            if dev:
                return dev.name_by_user or dev.name or self.entity_id
        return self.entity_id

    @property
    def state(self) -> State | None:
        """Zustand – bei kurzem Aussetzer (< 3 min) der letzte gültige (lokale tado u. a.)."""
        return self._hold.get(self.hass, self.entity_id)

    def attr(self, key: str, default: Any = None) -> Any:
        st = self.state
        return st.attributes.get(key, default) if st else default

    def available(self) -> bool:
        st = self.state
        return st is not None and is_valid(st.state)

    def reachable(self) -> bool:
        """Wirklich erreichbar – Voraussetzung zum Schreiben."""
        st = self.hass.states.get(self.entity_id)
        return st is not None and is_valid(st.state)

    @property
    def temperature(self) -> float | None:
        return to_float(self.attr("current_temperature"))

    @property
    def tmin(self) -> float:
        return to_float(self.attr("min_temp")) or 5.0

    @property
    def tmax(self) -> float:
        return to_float(self.attr("max_temp")) or 30.0

    @property
    def valve(self) -> float | None:
        if not self.valve_sensor:
            return None
        st = self.hass.states.get(self.valve_sensor)
        if st is None:
            return None
        last = getattr(st, "last_reported", None) or getattr(st, "last_updated", None)
        if not reading_fresh(last, dt_util.utcnow(), VALVE_STALE_MINUTES):
            return None  # stummes Gerät: alte Öffnung nicht als „heizt“ werten
        return to_float(st.state)

    @property
    def heating(self) -> bool:
        """Heizt dieses Thermostat gerade? Ventilstellung zuerst, sonst sein eigenes Signal."""
        valve = self.valve
        if valve is None:
            valve = to_float(self.attr("valve_position"))
        if valve is not None:
            return valve >= VALVE_HEATING_MIN
        current = self.temperature
        setpoint = self.setpoint
        if current is not None and setpoint is not None and current >= setpoint + SETPOINT_MATCH_TOLERANCE:
            return False
        return self.attr("hvac_action") == "heating" or self.attr("running_state") == "heat"

    def tracked(self) -> list[str]:
        return [e for e in (self.entity_id, self.cal_entity) if e]

    # ------------------------------------------------------------ Befehle
    async def _call(self, service: str, **data: Any) -> None:
        await self.hass.services.async_call("climate", service, {ATTR_ENTITY_ID: self.entity_id, **data}, blocking=True)

    def _is_off(self, method: str) -> bool:
        st = self.state
        if st is None or not is_valid(st.state):
            return False
        if method == OFF_PRESET:
            return st.attributes.get("preset_mode") == "off"
        if method == OFF_HVAC:
            return st.state == "off"
        return values_match(st.attributes.get(ATTR_TEMPERATURE), self.tmin, SETPOINT_MATCH_TOLERANCE)

    def _on_preset(self) -> str | None:
        available = self.attr("preset_modes") or []
        if self.c.preset_learned and self.c.preset_learned in available:
            return self.c.preset_learned
        return choose_on_preset(
            available,
            self.c.config.get(CONF_ON_PRESET),
            self.c.trv_on_preset if self.c.trv_on_preset in available else None,
            candidates=ON_PRESET_CANDIDATES,
            avoid=ON_PRESET_AVOID,
            auto_value=ON_PRESET_AUTO,
        )

    @property
    def step(self) -> float:
        """Schrittweite dieses Geräts (Moes BRT-100: 1,0 K, Tuya: 0,5 K)."""
        return device_step(self.attr("target_temp_step"))

    # ------------------------------------------------------------ Raumfühler (#137)
    @property
    def zone(self) -> float | None:
        """Wert des zugeordneten Raumfühlers (die übrigen schwach eingerechnet) – ``None``: keiner da."""
        zone_value = getattr(self.c, "zone_value", None)
        return None if zone_value is None else zone_value(self.entity_id)

    @property
    def room_ok(self) -> bool:
        return self.zone is not None or bool(self.c.ext_sensor_ok)

    @property
    def room_value(self) -> float | None:
        zone = self.zone
        return ctl(self.c, self.c._ext_value) if zone is None else zone

    def _hysteresis_setpoint(self, target: float, zone: float) -> float:
        """Zweipunkt-Regelung wie am Haupt-Thermostat, aber nach dem eigenen Fühler."""
        band = max(0.1, float(self.c.config.get(CONF_HYSTERESIS_K) or 0.5))
        if zone <= target - band / 2:
            self._hyst_open = True
        elif zone >= target + band / 2:
            self._hyst_open = False
        elif self._hyst_open is None:
            self._hyst_open = zone < target
        return self.tmax if self._hyst_open else self.tmin

    def setpoint_for(self, target: float) -> float:
        """Sollwert für dieses Thermostat (Sollwert-Ausgleich nach seiner eigenen Temperatur)."""
        zone = self.zone
        if zone is not None and self.c.cal_mode == CAL_HYSTERESIS:
            return self._hysteresis_setpoint(target, zone)
        # Ohne Offset-Entität käme der zugeordnete Fühler bei „Offset“ nie am Gerät an: dann über den Sollwert.
        own_shift = zone is not None and self.c.cal_mode == CAL_OFFSET and not self.cal_entity
        if (self.c.cal_mode == CAL_TARGET and self.room_ok) or own_shift:
            raw = calc_target_setpoint(
                target,
                self.room_value,
                self.temperature,
                low=self.tmin,
                high=self.tmax,
                step=self.step,
            )
            # Was unter dem Ziel liegt, ist ein Abschlag – der bremst nur, solange der Raum zu kalt ist.
            shift = compensated_shift(raw - target, target, zone if zone is not None else ctl(self.c, self.c.current_temperature))
            value = clamp(round_device(target + shift, self.step), self.tmin, self.tmax)
            self._note_deviation(value)
            return value
        return clamp(round_device(target, self.step), self.tmin, self.tmax)

    def _note_deviation(self, setpoint: float) -> None:
        """Weicht der Gerätefühler stark vom Raumfühler ab, das einmal ins Protokoll schreiben.

        Ohne diese Zeile steht im Protokoll nur der hohe Sollwert, und niemand sieht, dass der
        Fühler des Geräts die Ursache ist (Issue #38: „immer nur von einem die Rede").
        """
        own = self.temperature
        ext = self.room_value
        if own is None or ext is None:
            return
        delta = own - ext
        if abs(delta) <= SETPOINT_SHIFT_LIMIT:
            return
        key = (round(delta, 1), round(setpoint, 1))
        if key == self._deviation_note:
            return
        self._deviation_note = key
        self.c.log(
            CAT_DEVICE,
            tr("Gerätefühler weicht {d} K ab", d=dec(abs(delta))),
            tr(
                "Thermostat {name} meldet {own} °C, der Raumfühler {ext} °C – Sollwert auf {setpoint} °C "
                "begrenzt. Kalibrierung oder Standort des Geräts prüfen.",
                name=self.name,
                own=dec(own),
                ext=dec(ext),
                setpoint=dec(setpoint),
            ),
        )

    @property
    def valve_direct(self) -> bool:
        """Direkte Ventilsteuerung auch an diesem Gerät (#132).

        Nur wenn der Raum sie nutzt und das Gerät ein eigenes Stellglied hat. Ist es dasselbe wie
        beim Haupt-Thermostat (dort als Ersatz gefunden), schreibt das Haupt-Thermostat schon.
        """
        return bool(
            self.valve_actuator
            and getattr(self.c, "valve_direct", False)
            and self.valve_actuator != getattr(self.c, "valve_actuator", None)
        )

    async def send_valve(self, opening: float) -> None:
        """Ventilöffnung schreiben – gleiche Regeln wie beim Haupt-Thermostat."""
        if not self.valve_actuator:
            return
        value = round(float(opening), 1)
        st = self.hass.states.get(self.valve_actuator)
        current = to_float(st.state) if st is not None else None
        if current is not None and value not in (0.0, 100.0) and abs(value - current) < VALVE_MIN_STEP:
            return
        actuator = self.valve_actuator
        await self.sync.request(
            "valve",
            tr("Ventil {p} %", p=f"{value:.0f}"),
            lambda: self.hass.services.async_call(
                "number", "set_value", {ATTR_ENTITY_ID: actuator, "value": value}, blocking=True
            ),
            lambda: self._valve_matches(value),
        )

    def _valve_matches(self, value: float) -> bool:
        st = self.hass.states.get(self.valve_actuator or "")
        step = to_float(st.attributes.get("step")) if st is not None else None
        return values_match(st.state if st is not None else None, value, max(1.0, step or 1.0))

    async def apply(self, want_on: bool, method: str, target: float, opening: float | None = None) -> None:
        """Denselben Zustand wie das Haupt-Thermostat herstellen."""
        if self.valve_direct:
            # Wie beim Haupt-Thermostat: Aus heißt Ventil 0 %, an heißt Modus + Sollwert als obere
            # Grenze und dazu die berechnete Öffnung.
            if not want_on:
                self.sync.cancel("setpoint")
                self.sync.cancel("mode")
                await self.send_valve(0.0)
                return
        else:
            self.sync.cancel("valve")
        if not want_on:
            self.sync.cancel("setpoint")
            if method == OFF_PRESET and "off" in (self.attr("preset_modes") or []):
                await self.sync.request("mode", "Preset 'off'", lambda: self._call("set_preset_mode", preset_mode="off"), lambda: self._is_off(OFF_PRESET))
            elif method in (OFF_PRESET, OFF_HVAC) and "off" in (self.attr("hvac_modes") or []):
                await self.sync.request("mode", "HVAC 'off'", lambda: self._call("set_hvac_mode", hvac_mode="off"), lambda: self._is_off(OFF_HVAC))
            else:
                low = self.tmin
                await self.sync.request(
                    "mode", tr("Minimaltemperatur {t}", t=fmt_temp(low)), lambda: self._call("set_temperature", temperature=low), lambda: self._is_off(OFF_MIN_TEMP)
                )
            return
        if method == OFF_PRESET:
            preset = self._on_preset()
            current = self.attr("preset_mode")
            if current in HEAT_PRESETS and current != "none" or (current == "none" and preset == "none"):
                self.sync.cancel("mode")
            elif preset:
                await self.sync.request(
                    "mode", f"Preset '{preset}'", lambda: self._call("set_preset_mode", preset_mode=preset), lambda: self.attr("preset_mode") in HEAT_PRESETS
                )
        elif method == OFF_HVAC or (self.state is not None and self.state.state == "off"):
            modes = [m for m in (self.attr("hvac_modes") or []) if m != "off"]
            hvac = "heat" if "heat" in modes else (modes[0] if modes else "heat")
            await self.sync.request(
                "mode", f"HVAC '{hvac}'", lambda: self._call("set_hvac_mode", hvac_mode=hvac), lambda: self.reachable() and self.state.state != "off"
            )
        else:
            self.sync.cancel("mode")
        setpoint = self._steady(target, self.setpoint_for(target))
        if setpoint != self._last_written or self._last_written_at is None:
            self._last_written_at = dt_util.utcnow()
        self._last_written = setpoint
        self._last_target = target
        await self.sync.request(
            "setpoint",
            tr("Sollwert {t}", t=fmt_temp(setpoint)),
            lambda: self._call("set_temperature", temperature=setpoint),
            lambda: values_match(
                self.attr(ATTR_TEMPERATURE), setpoint, setpoint_tolerance(self.step, SETPOINT_MATCH_TOLERANCE)
            ),
        )
        if self.valve_direct and opening is not None:
            await self.send_valve(opening)

    def _steady(self, target: float, setpoint: float) -> float:
        """Beim Sollwert-Ausgleich nicht jedem Zehntel hinterherfunken.

        Der Ausgleich folgt Raum- und Gerätefühler; nahe am Ziel kippt schon 0,1 K die Rundung auf die
        nächste 0,5-K-Stufe – ein IKEA-Thermostat bekam so 37–44 Befehle am Tag (19,0 ↔ 19,5).
        Bei gleichem Ziel bleibt eine Abweichung um eine Stufe deshalb ``EXTRA_SETPOINT_HOLD_MIN``
        Minuten stehen; ein neues Ziel oder ein größerer Sprung geht sofort raus.
        """
        last, at, last_target = self._last_written, self._last_written_at, self._last_target
        if last is None or at is None or last_target is None:
            return setpoint
        if abs(last_target - target) > 0.05 or abs(setpoint - last) > self.step + 0.01:
            return setpoint
        if (dt_util.utcnow() - at).total_seconds() < EXTRA_SETPOINT_HOLD_MIN * 60:
            return last
        return setpoint

    async def calibrate(self, force: bool = False) -> None:
        """Offset nach der eigenen Temperatur (wie beim Haupt-Thermostat)."""
        if self.c.cal_mode != CAL_OFFSET or not self.cal_entity or not self.room_ok or not self.reachable():
            return
        if self.c.paused and not force:
            return
        cal = self.hass.states.get(self.cal_entity)
        if cal is None or cal.state == "unavailable" or self.sync.is_pending("offset"):
            return
        if cal.state == "unknown":
            await self._send_offset(0.0)
            return
        new = calc_offset(
            self.room_value,
            self.temperature,
            to_float(cal.state),
            threshold=0.0 if force else float(self.c.config.get("offset_threshold", 0.3)),
            low=max(OFFSET_MIN, to_float(cal.attributes.get("min")) or OFFSET_MIN),
            high=min(OFFSET_MAX, to_float(cal.attributes.get("max")) or OFFSET_MAX),
            step=to_float(cal.attributes.get("step")) or OFFSET_STEP,
        )
        if new is not None:
            await self._send_offset(new)

    async def _send_offset(self, new: float) -> None:
        entity = self.cal_entity
        if not entity:
            return
        await self.sync.request(
            "offset",
            tr("Offset {t}", t=fmt_temp(new)),
            lambda: self.hass.services.async_call("number", "set_value", {ATTR_ENTITY_ID: entity, "value": new}, blocking=True),
            lambda: values_match((self.hass.states.get(entity) or State(entity, "unknown")).state, new, OFFSET_MATCH_TOLERANCE),
            why=tr("Raumfühler {room}, Thermostat misst {trv}", room=fmt_temp(self.room_value), trv=fmt_temp(self.temperature)),
        )

    @callback
    def _on_event(self, event: str, job: SyncJob) -> None:
        if event == "send":
            self.c.log(CAT_DEVICE, f"{self.name}: {job.description}", job.why)
        elif event == "failed":
            self.c.log(CAT_DEVICE, tr("{name} reagiert nicht: {what}", name=self.name, what=job.description), tr("{n} Versuche ohne Bestätigung", n=job.attempts), level="warn")

    def issues(self) -> list[Issue]:
        if not self.available():
            return [Issue(f"extra_trv_down:{self.entity_id}", "warn", tr("{name} nicht erreichbar", name=self.name), tr("Ein weiteres Thermostat im Raum meldet sich nicht – Batterie oder Funk prüfen. Die anderen Heizkörper heizen weiter."))]
        if self.sync.state == "failed":
            return [Issue(f"extra_trv_sync:{self.entity_id}", "warn", tr("{name} reagiert nicht", name=self.name), tr("Befehle an dieses Thermostat werden nicht bestätigt – es wird weiter versucht."))]
        return []

    @property
    def setpoint(self) -> float | None:
        """Sollwert, der gerade **am Gerät** steht (kann vom Raumsollwert abweichen)."""
        return to_float(self.attr(ATTR_TEMPERATURE))

    async def apply_cooling(self, target: float) -> None:
        """Klimaanlage im Kühlmodus auf den Zielwert setzen."""
        st = self.state
        if st is None:
            return
        modes = st.attributes.get("hvac_modes") or []
        if "cool" not in modes:
            return
        low = to_float(st.attributes.get("min_temp")) or 16.0
        high = to_float(st.attributes.get("max_temp")) or 30.0
        step = to_float(st.attributes.get("target_temp_step")) or 0.5
        value = clamp(round_device(target, step), low, high)
        try:
            if st.state != "cool":
                await self.hass.services.async_call(
                    "climate", "set_hvac_mode",
                    {"entity_id": self.entity_id, "hvac_mode": "cool"}, blocking=True,
                )
            await self.hass.services.async_call(
                "climate", "set_temperature",
                {"entity_id": self.entity_id, "temperature": value}, blocking=True,
            )
        except Exception as err:  # noqa: BLE001 – eine Quelle darf die anderen nicht aufhalten
            _LOGGER.warning("%s: Klimaanlage %s (Kühlen): %s", self.c.name, self.entity_id, err)

    @property
    def offset(self) -> float:
        """Fester Zusatz-Sollwert aus den Heizquellen (z. B. +0,5 K für einen trägen TRV)."""
        for src in self.c.source_cfg:
            if src.get("entity") == self.entity_id:
                return float(src.get("offset") or 0.0)
        return 0.0

    def summary(self) -> dict[str, Any]:
        return {
            "entity_id": self.entity_id,
            "name": self.name,
            "available": self.available(),
            "temperature": self.temperature,
            "setpoint": to_float(self.attr(ATTR_TEMPERATURE)),
            "valve": self.valve,
            "sync": self.sync.state,
            "offset": self.offset,
            "room_value": self.zone,  # eigener Raumfühler (#137)
            # Was am Gerät stehen müsste – pro Gerät eigener Abgleich und Offset.
            # Wie beim Haupt-Thermostat zählt der zuletzt geschriebene Wert (#104): der
            # Erwartungswert driftet mit jedem Messwert, das Gerät zieht nur im Meldetakt nach.
            "setpoint_expected": (
                (self._last_written or self.setpoint_for(self.c.effective_target + self.offset))
                if self.available()
                else None
            ),
            "calibration_entity": self.cal_entity,
            "valve_actuator": self.valve_actuator,
            "valve_direct": self.valve_direct,
        }

    def stop(self) -> None:
        self.sync.cancel_all()


class AcSource:
    """Klimaanlage als Heizquelle: an/aus + Sollwert, kein Ventil, keine Presets."""

    def __init__(self, controller: RaumklimaController, cfg: dict[str, Any]) -> None:
        self.c = controller
        self.hass = controller.hass
        self.entity_id = str(cfg["entity"])
        self.name = str(cfg.get("name") or self.entity_id)
        self.offset = float(cfg.get("offset") or 0.0)
        self._last_change: datetime | None = None
        self._on_since: datetime | None = None

    @property
    def state(self) -> State | None:
        return self.hass.states.get(self.entity_id)

    def available(self) -> bool:
        st = self.state
        return st is not None and is_valid(st.state)

    def tracked(self) -> list[str]:
        return [self.entity_id]

    def _is_on(self) -> bool:
        st = self.state
        return st is not None and st.state not in ("off", "unavailable", "unknown")

    def _min_on(self) -> float:
        return max(0.0, to_float(self.c.config.get("ac_min_on")) or 0.0)

    def _min_off(self) -> float:
        return max(0.0, to_float(self.c.config.get("ac_min_off")) or 0.0)

    def _blocked(self, now: datetime, want_on: bool) -> bool:
        """Kurzschluss-Schutz: nicht öfter als die eingestellte Mindestlaufzeit/-pause."""
        last = self._last_change  # übersteht Neustarts (room_store, #95)
        if last is None:
            return False
        wait = self._min_on() if self._is_on() else self._min_off()
        if wait <= 0:
            return False
        if want_on == self._is_on():
            return False
        return (now - last).total_seconds() < wait * 60

    def _setpoint_needed(self, value: float, step: float) -> bool:
        """Sollwert nur schreiben, wenn er sich ändert – sonst ein Befehl (und Piepton) je Zyklus (#95)."""
        st = self.state
        current = to_float(st.attributes.get("temperature")) if st is not None else None
        return current is None or abs(current - value) >= max(step, 0.1) / 2

    async def apply(self, on: bool, target: float) -> None:
        """AC schalten und Sollwert setzen (komplett, ohne Ventil-Logik)."""
        st = self.state
        if st is None:
            return
        now = dt_util.utcnow()
        if self._blocked(now, on):
            return
        low = to_float(st.attributes.get("min_temp")) or 16.0
        high = to_float(st.attributes.get("max_temp")) or 30.0
        step = to_float(st.attributes.get("target_temp_step")) or 0.5
        value = clamp(round_device(target + self.offset, step), low, high)
        try:
            if not on:
                if self._is_on():
                    await self.hass.services.async_call(
                        "climate", "set_hvac_mode",
                        {"entity_id": self.entity_id, "hvac_mode": "off"}, blocking=True,
                    )
                    self._last_change = now
                    self._on_since = None
                return
            if st.state != "heat":
                # auch aus „cool“: sonst kühlte die Anlage nach dem Kühlen auf den Heiz-Sollwert
                was_on = self._is_on()
                await self.hass.services.async_call(
                    "climate", "set_hvac_mode",
                    {"entity_id": self.entity_id, "hvac_mode": "heat"}, blocking=True,
                )
                self._last_change = now
                if not was_on:
                    self._on_since = now
            if self._setpoint_needed(value, step):
                await self.hass.services.async_call(
                    "climate", "set_temperature",
                    {"entity_id": self.entity_id, "temperature": value}, blocking=True,
                )
        except Exception as err:  # noqa: BLE001 – eine Quelle darf die anderen nicht aufhalten
            _LOGGER.warning("%s: Klimaanlage %s: %s", self.c.name, self.entity_id, err)

    async def apply_cooling(self, target: float) -> None:
        """Klimaanlage im Kühlmodus auf den Zielwert setzen – mit Takt-Schutz."""
        st = self.state
        if st is None:
            return
        now = dt_util.utcnow()
        if self._blocked(now, True):
            return
        modes = st.attributes.get("hvac_modes") or []
        if "cool" not in modes:
            return
        low = to_float(st.attributes.get("min_temp")) or 16.0
        high = to_float(st.attributes.get("max_temp")) or 30.0
        step = to_float(st.attributes.get("target_temp_step")) or 0.5
        value = clamp(round_device(target, step), low, high)
        try:
            if st.state != "cool":
                await self.hass.services.async_call(
                    "climate", "set_hvac_mode",
                    {"entity_id": self.entity_id, "hvac_mode": "cool"}, blocking=True,
                )
                self._last_change = now
                self._on_since = now
            if self._setpoint_needed(value, step):
                await self.hass.services.async_call(
                    "climate", "set_temperature",
                    {"entity_id": self.entity_id, "temperature": value}, blocking=True,
                )
        except Exception as err:  # noqa: BLE001 – eine Quelle darf die anderen nicht aufhalten
            _LOGGER.warning("%s: Klimaanlage %s (Kühlen): %s", self.c.name, self.entity_id, err)

    def summary(self) -> dict[str, Any]:
        st = self.state
        return {
            "entity_id": self.entity_id,
            "name": self.name,
            "type": "ac",
            "available": self.available(),
            "temperature": to_float(st.attributes.get("current_temperature")) if st else None,
            "setpoint": to_float(st.attributes.get("temperature")) if st else None,
            "min_on": self._min_on(),
            "min_off": self._min_off(),
            "last_change": self._last_change.isoformat() if self._last_change else None,
            "on_since": self._on_since.isoformat() if self._on_since else None,
        }
