"""Gesundheitscheck, Bericht-Stichproben und Diagnose eines Raums."""

from __future__ import annotations

from datetime import datetime, timedelta
import logging
from typing import Any

from homeassistant.components.climate import HVACAction
from homeassistant.const import ATTR_TEMPERATURE
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.util import dt as dt_util

from .const import (
    CONF_AC_HEAT,
    CONF_EXTRA_TRVS,
    CONF_SOLAR_FACADE,
    CONF_TRV,
    CONF_TRV_INTERVAL,
    CONF_VALVE_CONTROL,
    DOMAIN,
    STATUS_HEATING,
    STATUS_TRV,
    VALVE_STALE_MINUTES,
)
from .decision_log import (
    CAT_DEVICE,
    CAT_TARGET,
    fmt_temp,
)
from .health import (
    DERIVED_PRESET_PLATFORMS,
    SETPOINT_IGNORE_MINUTES,
    HistoryPoint,
    Issue,
    check_battery,
    check_heating_above_target,
    check_hydraulic,
    check_not_warming,
    check_own_program,
    check_radio,
    check_sensor_frozen,
    check_sensor_missing,
    check_setpoint_ignored,
    check_trv_mode,
    check_window,
    check_window_flapping,
    setpoint_limit,
)
from .logic import (
    ValveModel,
    device_step,
    is_valid,
    reading_fresh,
    shadow_opening,
    to_float,
)
from .msg import dec, tr
from .room_zones import ctl
from .stats import RoomSample
from .valve_finder import ValveFinder

_LOGGER = logging.getLogger(__name__)

# Üblicher Meldetakt je Gerätefamilie in Sekunden – nur Startwert, bis Messwerte da sind.
REPORT_SECONDS_BY_PLATFORM = {
    "fritzbox": 900,  # AVM pollt die Box im 15-Minuten-Takt
    "homematicip_cloud": 600,
    "homematic": 600,
    "deconz": 300,
    "zha": 300,
    "mqtt": 300,
}
REPORT_SECONDS_DEFAULT = 300
OUTAGE_SAMPLES_MIN = 3  # so viele beobachtete Funkpausen, bevor die eigene Zeit gilt
# Untergrenze für die Ausfallmeldung: ein Gerät, das im Leerlauf schweigt, ist nicht kaputt.
OUTAGE_MIN_SECONDS = 300.0




class HealthMixin:
    """Gesundheits- und Diagnose-Teil des Raum-Controllers."""

    def _other_room_trvs(self) -> list[str]:
        """Thermostate der anderen Räume (#121).

        Die Konfigurationen stehen in den Config-Einträgen – die sind auch dann schon da,
        wenn die Räume gerade erst nacheinander starten.
        """
        own = getattr(getattr(self, "entry", None), "entry_id", None)
        out: list[str] = []
        for entry in self.hass.config_entries.async_entries(DOMAIN):
            if entry.entry_id == own:
                continue
            cfg = {**(getattr(entry, "data", None) or {}), **(getattr(entry, "options", None) or {})}
            trv = cfg.get(CONF_TRV)
            if trv:
                out.append(str(trv))
            out.extend(str(x) for x in (cfg.get(CONF_EXTRA_TRVS) or []) if x)
        return out

    def _find_valve_sensor(self) -> str | None:
        """Ventilstellung passend zum Thermostat finden (Suchschritte: valve_finder.STEPS)."""
        extras = [getattr(extra, "entity_id", "") for extra in getattr(self, "extra_trvs", [])]
        return ValveFinder(self.hass, self.trv, extras, self._other_room_trvs()).find()

    def _find_valve_actuator(self) -> str | None:
        """Stellglied für die direkte Ventilöffnung finden (`number`, z. B. SONOFF TRVZB)."""
        extras = [getattr(extra, "entity_id", "") for extra in getattr(self, "extra_trvs", [])]
        return ValveFinder(self.hass, self.trv, extras, self._other_room_trvs()).find_actuator()

    @property
    def ac_heat_active(self) -> bool:
        """Klimaanlage jetzt als Wärmequelle nutzen – nur wenn sie wärmer machen kann und günstiger ist."""
        if self.monitor or not self.config.get(CONF_AC_HEAT):
            return False
        hub = self.hub
        if hub is None or not hub.ac_heat_cheaper():
            return False
        return any(
            ac.available() and "heat" in ((ac.state.attributes or {}).get("hvac_modes") or [])
            for ac in self.ac_sources
        )

    @property
    def valve_control_mode(self) -> str:
        mode = str(self.config.get(CONF_VALVE_CONTROL) or "off")
        return mode if mode in ("off", "auto", "on") else "off"

    @property
    def valve_direct(self) -> bool:
        """Läuft die direkte Ventilsteuerung gerade?"""
        return self.valve_control_mode in ("auto", "on") and bool(getattr(self, "valve_actuator", None))

    def valve_opening(self) -> float | None:
        """Soll-Öffnung für die direkte Ventilsteuerung (0 %, wenn nicht geheizt wird)."""
        on, target, _reason = self.peek_plan()
        if not on or not self.hvac_on or self.paused:
            return 0.0
        return shadow_opening(target, ctl(self, self.current_temperature), heating=True, **self.valve_terms(target))

    def valve_terms(self, target: float | None) -> dict[str, float]:
        """Grundlast und Nachlauf aus dem gelernten Ventilmodell (#28)."""
        model = getattr(self, "_valve_model", None)
        if model is None:
            return {}
        outdoor = self.hub.outdoor_temp() if self.hub else None
        return {"base": round(model.base(target, outdoor), 1), "integral": round(model.integral, 1)}

    def valve_summary(self) -> dict[str, Any]:
        """Zustand der Ventilsteuerung für Karte und Diagnose."""
        return {
            "mode": self.valve_control_mode,
            "actuator": getattr(self, "valve_actuator", None),
            "direct": self.valve_direct,
            "position": self.valve_position,
            "opening": self.valve_opening() if self.valve_direct else None,
        }

    @property
    def battery_low(self) -> dict[str, Any] | None:
        """Schwächste Batterie im Raum – für Karte und Diagnose."""
        levels: dict[str, float] = {}
        for name, entity_id in getattr(self, "_batteries", {}).items():
            state = self.hass.states.get(entity_id)
            value = to_float(state.state) if state else None
            if value is not None:
                levels[name] = value
        if not levels:
            return None
        name, level = min(levels.items(), key=lambda kv: kv[1])
        return {"name": name, "level": round(level), "low": level < 20}

    def _find_batteries(self) -> dict[str, str]:
        """Batterie-Sensoren der beteiligten Geräte (TRV, Fühler, Kontakte): Gerätename → Entität."""
        ents = er.async_get(self.hass)
        devs = dr.async_get(self.hass)
        found: dict[str, str] = {}
        for entity_id in [self.trv, *getattr(self, "_extra_ids", []), self.temp_sensor, *(z["entity"] for z in getattr(self, "zones", [])), self.humidity_sensor, *self.windows]:
            entry = ents.async_get(entity_id) if entity_id else None
            if entry is None or entry.device_id is None:
                continue
            device = devs.async_get(entry.device_id)
            name = (device.name_by_user or device.name) if device else entity_id
            for cand in er.async_entries_for_device(ents, entry.device_id):
                dclass = cand.device_class or cand.original_device_class
                if cand.domain == "sensor" and dclass == "battery" and not cand.disabled_by:
                    found.setdefault(name or cand.entity_id, cand.entity_id)
                    break
        return found

    def _valve_device(self, entity_id: str | None) -> str:
        """Gerät hinter einer Entität – zwei Entitäten desselben Geräts sind eine Quelle."""
        if not entity_id:
            return ""
        entry = er.async_get(self.hass).async_get(entity_id)
        return (entry.device_id if entry is not None and entry.device_id else "") or entity_id

    @property
    def valve_readings(self) -> list[tuple[bool, float]]:
        """Je **Gerät** eine gemeldete Öffnung: (ist das Hauptgerät?, Prozent).

        Ein Raum-Sensor und ein Zusatz-Thermostat können auf demselben Gerät sitzen (z. B.
        `climate.x` und `sensor.x_position`). Früher zählten beide getrennt – dann behauptete die
        Karte „2 Quellen" und einen Mittelwert, obwohl nur ein Gerät messte.
        """
        found: dict[str, tuple[bool, float]] = {}
        sensor_value = None
        if self.valve_sensor:
            state = self.hass.states.get(self.valve_sensor)
            sensor_value = to_float(state.state) if state is not None else None
            if sensor_value is not None and not reading_fresh(
                getattr(state, "last_reported", None) or getattr(state, "last_updated", None),
                dt_util.utcnow(),
                VALVE_STALE_MINUTES,
            ):
                sensor_value = None  # Gerät meldet sich nicht mehr – alter Wert ist keine Öffnung
            if sensor_value is not None:
                found[self._valve_device(self.valve_sensor)] = (False, sensor_value)
        for trv in getattr(self, "extra_trvs", []):
            if trv.valve is None:
                continue
            found[self._valve_device(trv.entity_id)] = (False, float(trv.valve))
        main_device = self._valve_device(self.trv)
        if main_device and main_device in found:
            found[main_device] = (True, found[main_device][1])
        return list(found.values())

    @property
    def valve_sources(self) -> int:
        """Wie viele **Geräte** liefern gerade wirklich eine Ventilstellung?"""
        return len(self.valve_readings)

    @property
    def valve_own(self) -> float | None:
        """Öffnung des Hauptgeräts – `None`, wenn es keine meldet (Livisi, RWE VRCC)."""
        for is_main, value in self.valve_readings:
            if is_main:
                return value
        return None

    @property
    def valve_position(self) -> float | None:
        """Ventilstellung – bei mehreren Geräten der Mittelwert."""
        values = [value for _is_main, value in self.valve_readings]
        return round(sum(values) / len(values), 1) if values else None

    # ================================================================ Bericht & Gesundheit
    def trv_report_platform(self) -> str:
        """Plattform des Thermostats (für den Startwert, bevor Messwerte vorliegen)."""
        entry = er.async_get(self.hass).async_get(self.trv)
        return (entry.platform if entry is not None else "") or ""

    @property
    def trv_expected_interval(self) -> float:
        """Wie lange darf das Gerät normalerweise schweigen? (Sekunden)

        Reihenfolge: Handeingabe im Raum → aus den Funkpausen gelernt → Startwert der
        Gerätefamilie. FRITZ!DECT etwa funkt nur alle 15 Minuten; eine feste Minute
        Schwelle erzeugt dort Daueralarme (Issue #33).
        """
        override = self.config.get(CONF_TRV_INTERVAL)
        try:
            minutes = float(override or 0)
        except (TypeError, ValueError):
            minutes = 0.0
        if minutes > 0:
            return minutes * 60
        learned = self._learned_silence()
        if learned is not None:
            return learned
        return float(REPORT_SECONDS_BY_PLATFORM.get(self.trv_report_platform(), REPORT_SECONDS_DEFAULT))

    def _learned_silence(self) -> float | None:
        """80 %-Perzentil der beobachteten Ausfalldauern – die übliche Funkpause.

        Nicht die Häufigkeit von Wertänderungen messen: in einem Raum, in dem sich nichts
        ändert, sähe das Gerät sonst „tot" aus. Gelernt wird aus dem, was ein Gerät real
        braucht, bis es zurückkommt.
        """
        durations = sorted(
            d for d in getattr(self, "_outage_durations", ()) if 5.0 <= d <= 7200.0
        )
        if len(durations) < OUTAGE_SAMPLES_MIN:
            return None
        return durations[min(len(durations) - 1, int(len(durations) * 0.8))]

    @property
    def outage_learning(self) -> bool:
        """Noch keine eigene Erfahrung – dann bitte nicht warnen, sondern beobachten."""
        override = self.config.get(CONF_TRV_INTERVAL)
        try:
            if float(override or 0) > 0:
                return False
        except (TypeError, ValueError):
            pass
        return self._learned_silence() is None

    @property
    def outage_seconds(self) -> float:
        """Ab wann gilt das Gerät als ausgefallen? Zwei Funkpausen plus zwei Minuten.

        Mit Untergrenze: ein Gerät, das im Leerlauf schweigt, ist nicht kaputt. Zigbee- und
        MQTT-Geräte melden im Betrieb alle paar Sekunden und danach minutenlang nichts –
        ``2 × 6 s + 120 s`` ergäbe 132 s und damit Fehlalarme (Fall: Tuya-TRV, das im
        Ruhezustand Funkstille hält).
        """
        return max(OUTAGE_MIN_SECONDS, min(self.trv_expected_interval * 2 + 120, 3600.0))

    def _preset_is_derived(self) -> bool:
        """Leitet die Integration das Preset nur aus dem Sollwert ab (AVM/FRITZ!DECT)?

        Bei FRITZ!DECT heißt ``preset_mode == "comfort"`` lediglich „Sollwert entspricht der
        Komforttemperatur" – keine Geräteeinstellung, die etwas überstimmt.
        """
        entry = er.async_get(self.hass).async_get(self.trv)
        return bool(entry and entry.platform in DERIVED_PRESET_PLATFORMS)

    @property
    def window_flips_24h(self) -> int:
        """Wie oft ein echter Fensterkontakt in 24 h seinen Zustand gewechselt hat."""
        cutoff = dt_util.utcnow() - timedelta(hours=24)
        return sum(1 for t in getattr(self, "_window_flips", ()) if t >= cutoff)

    def valve_estimate(self) -> float | None:
        """Geschätzte Öffnung für die Anzeige, wenn das Gerät keine meldet (#83). Ein Richtwert:
        wie weit das Thermostat wirklich öffnet, entscheidet es selbst."""
        try:
            on, target, _reason = self.peek_plan()
            heating = bool(on and self.hvac_on and not self.paused)
            value = shadow_opening(target, ctl(self, self.current_temperature), heating=heating, **self.valve_terms(target))
        except Exception:  # noqa: BLE001 – Anzeige darf nie stören
            return None
        return None if value is None else round(value)

    def valve_shadow(self) -> dict[str, Any]:
        """Schattenmodus: berechneter Öffnungsgrad neben dem, den das Gerät meldet.

        Wird **nie** geschrieben – nur zum Auswerten, ob eine eigene Ventilregelung tragen würde.
        """
        on, target, reason = self.peek_plan()
        heating = bool(on and self.hvac_on and not self.paused)
        terms = self.valve_terms(target)
        calc = shadow_opening(target, ctl(self, self.current_temperature), heating=heating, **terms)
        device = self.valve_position
        return {
            "calc_pct": calc,
            "device_pct": device,
            "diff_pct": None if calc is None or device is None else round(calc - device, 1),
            "target_c": round(target, 1),
            "current_c": None if self.current_temperature is None else round(self.current_temperature, 1),
            "hvac_on": self.hvac_on,
            "paused": self.paused,
            "reason": reason,
            "valve_sources": self.valve_sources,
            "valve_own": self.valve_own,
            "base_pct": terms.get("base"),
            "integral_pct": terms.get("integral"),
            "base_per_k": None if getattr(self, "_valve_model", None) is None or self._valve_model.k is None else round(self._valve_model.k, 2),
        }

    def stats_sample(self) -> RoomSample:
        on, target, reason = self.plan()
        outdoor = self.hub.outdoor_temp() if self.hub else None
        self._learn_valve(bool(on and self.hvac_on and not self.paused), target, outdoor)
        rate = self.heatup.rate(outdoor)
        cool_rate = self.heatup.cool_rate(outdoor)
        predicted = self.current_temperature
        if predicted is not None:
            if on and rate:
                predicted = predicted + rate / 60.0
            elif not on and cool_rate:
                predicted = predicted - cool_rate / 60.0
        return RoomSample(
            heating=self.status == STATUS_HEATING,
            valve=self.valve_position,
            valve_calc=(shadow := self.valve_shadow()).get("calc_pct"),
            valve_base=shadow.get("base_pct"),
            predicted_temp=None if predicted is None else round(predicted, 2),
            reason=reason,
            target=self.target_temp,
            effective=target,
            plan_on=on and self.hvac_on,
            paused=self.paused,
            temp=self.current_temperature,
            humidity=self.current_humidity,
            humidity_limit=self.vent.humidity_limit if self.humidity_capable else None,
            mold=self.vent.mold_risk,
            window_open=self.window_open,
            night=self.night_airing,
            occupied=self.occupied,
            co2=self.current_co2,
            sync_failed=self.sync.state == "failed",
            trv_down=self.status == STATUS_TRV,
            hour=dt_util.now().hour,
        )

    def _learn_valve(self, heating_plan: bool, target: float | None, outdoor: float | None) -> None:
        """Ventilmodell einmal pro Statistik-Takt nachführen (#28)."""
        now = dt_util.utcnow()
        last = getattr(self, "_valve_learn_at", None)
        self._valve_learn_at = now
        if getattr(self, "_valve_model", None) is None:
            self._valve_model = ValveModel()
        if last is None:
            return
        self._valve_model.update(
            dt_s=max(0.0, min(180.0, (now - last).total_seconds())),
            heating_plan=heating_plan,
            device_heating=self.status == STATUS_HEATING,
            target=target,
            current=self.current_temperature,
            outdoor=outdoor,
            # Bei direkter Ventilsteuerung heizt das Gerät nach unserer eigenen Öffnung –
            # daraus die Grundlast zu lernen, wäre ein Zirkelschluss. Dann nur der Nachlauf.
            learn_base=not self.valve_direct,
        )

    def heatup_needed(self) -> int | None:
        """Minuten bis zur Wunschtemperatur, wenn jetzt normal geheizt würde."""
        hub = self.hub
        cur = self.current_temperature
        if hub is None or cur is None or not self.hvac_on or not hub.heating_allowed:
            return None
        return self.heatup.minutes_needed(self.target_temp - cur, hub.outdoor_temp())

    def record_history(self, now: datetime) -> None:
        self.record_mold_sample(now)
        self.record_battery(dt_util.as_local(now))
        on, target, _reason = self.plan()
        hub = self.hub
        regulating = on and self.hvac_on and not self.paused and self.trv_available() and self.sensor_ok
        sun = bool(hub.sun_expected(self.config.get(CONF_SOLAR_FACADE) or None)) if hub else False
        ep = self.heatup.update(now, self.current_temperature, target, regulating, hub.outdoor_temp() if hub else None, sun)
        if ep is not None:
            self.log(
                CAT_TARGET,
                tr("Aufgeheizt: +{rise} in {m} min", rise=fmt_temp(ep.rise), m=f"{ep.minutes:.0f}"),
                tr("{rate} °C pro Stunde", rate=dec(ep.rate))
                + (tr(" bei {t} draußen", t=fmt_temp(ep.outdoor)) if ep.outdoor is not None else "")
                + tr(" – gelernt aus {n} Aufheizvorgängen", n=len(self.heatup.episodes)),
            )
            self._save()
        self.health_hist.append(
            HistoryPoint(
                when=now,
                valve=self.valve_position,
                temp=self.current_temperature,
                target=target,
                regulating=on and self.hvac_on and not self.paused and self.trv_available(),
                mold_capped=self.mold_capped,
                heating=self.hvac_action == HVACAction.HEATING,
            )
        )

    def _ext_available(self) -> bool:
        """Liefert der Raumfühler überhaupt einen gültigen Wert? (nicht: „sendet gerade nichts")"""
        state = self.hass.states.get(self.temp_sensor)
        return state is not None and is_valid(state.state)

    def health_issues(self, now: datetime) -> list[Issue]:
        issues: list[Issue] = []
        levels = {}
        last = self._battery_last
        for name, entity in self._batteries.items():
            state = self.hass.states.get(entity)
            value = to_float(state.state) if state else None
            if value is not None:
                last[name] = value
                levels[name] = value
            elif name in last:
                # Kurz nicht erreichbar: letzten Stand behalten, sonst gilt die Warnung als
                # erledigt und kommt beim nächsten Wert neu (#122)
                levels[name] = last[name]
        battery = check_battery(levels, self._battery_flagged)
        self._battery_flagged = {i.code.split(":", 1)[1] for i in battery}
        issues += battery
        issues += self.radio_issues()
        issues += self.zone_issues()
        if self.monitor:
            # Überwachungsraum: nur Fühler, Batterien und Fenster – nichts am Thermostat
            issues += [
                i
                for i in (
                    check_sensor_missing(
                        None
                        if self.sensor_ok
                        else (now - (self._ext_time or self._started_at)).total_seconds() / 3600,
                        available=self._ext_available(),
                    ),
                    check_window(
                        self.vent.open_minutes / 60 if self.window_open else None,
                        max(
                            ((now - t).total_seconds() / 3600 for t in self._window_unavail_since.values()),
                            default=None,
                        ),
                    ),
                )
                if i is not None
            ]
            return issues
        trv_state = self.hass.states.get(self.trv)
        for check in (
            check_not_warming(list(self.health_hist), now),
            check_heating_above_target(list(self.health_hist), now),
            check_hydraulic(list(self.health_hist), now) if self.valve_sensor else None,
            check_sensor_frozen(
                (now - self._ext_changed_at).total_seconds() / 3600 if self._ext_changed_at else None,
                (self.trv_temperature - self._trv_at_ext_change)
                if self.trv_temperature is not None and self._trv_at_ext_change is not None
                else None,
            ),
            Issue("throttled", "warn", tr("Thermostat und Integration verstellen sich"), tr("Zu viele Befehle in kurzer Zeit – die Integration pausiert kurz. Zeitplan/Automatik am Thermostat oder andere Automationen prüfen."))
            if self.throttled_until and now < self.throttled_until else None,
            check_sensor_missing(
                None if self.sensor_ok else (now - (self._ext_time or self._started_at)).total_seconds() / 3600,
                available=self._ext_available(),
            ),
            check_radio(
                sum(1 for t in self._unavail_events if now - t <= timedelta(hours=24)),
                self.sync.state == "failed",
            ),
            # Nur bei offenem Fenster ausblenden: dort schalten **wir** das Ventil auf „aus",
            # und das ist kein Dauerbetrieb des Geräts. Nicht an `_regulating()` hängen – das
            # schluckt auch den Fall, dass das Gerät selbst auf „off" steht, und genau der
            # gehört gemeldet.
            check_trv_mode(
                trv_state.state if trv_state else None,
                # Tado: Presets „home/away/auto“ sind die Anwesenheitssteuerung (Geofencing), kein
                # Wochenplan – ob Tado seinen Zeitplan fährt, zeigt dort nur der HVAC-Modus „auto“.
                None
                if trv_state is None or "default_overlay_type" in (trv_state.attributes or {})
                else (trv_state.attributes or {}).get("preset_mode"),
                device_preset=self.target_via == "comfort_temperature",
                derived_preset=self._preset_is_derived(),
                planned_off=self._planned_off(),
            )
            if not self.paused and not self.hvac_auto
            else None,
            None
            if self.hvac_auto
            else check_setpoint_ignored(
                self._setpoint_off_minutes(now),
                self.trv_target,
                self.trv_expected_target,
                needed=self.setpoint_wait_minutes(),
                step=self._trv_attr("target_temp_step"),
            ),
            check_own_program(
                sum(1 for t in self._own_program_events if now - t <= timedelta(hours=24)),
                trv_state is not None and "default_overlay_type" in (trv_state.attributes or {}),
            ),
            check_window_flapping(self.window_flips_24h),
            check_window(
                self.vent.open_minutes / 60 if self.window_open else None,
                max(((now - t).total_seconds() / 3600 for t in self._window_unavail_since.values()), default=None),
            ),
        ):
            if check is not None:
                issues.append(check)
        for extra in getattr(self, "extra_trvs", []):
            issues += extra.issues()
            stuck = check_setpoint_ignored(
                self._extra_off_minutes(extra, now),
                extra.setpoint,
                (extra.summary() or {}).get("setpoint_expected"),
                device=extra.name,
                needed=self.setpoint_wait_minutes(),
                step=self._step_of(extra.entity_id),
            )
            if stuck is not None:
                issues.append(stuck)
        return issues

    @property
    def issues(self) -> list[Issue]:
        hub = self.hub
        return hub.insights.issues.get(self.entry.entry_id, []) if hub else []

    def setpoint_wait_minutes(self) -> int:
        """Wie lange darf das Gerät brauchen, bis es den Sollwert übernommen hat?

        Zwei Meldepausen plus eine Minute: ein Gerät, das alle 15 Minuten funkt, hat erst dann
        überhaupt Gelegenheit gehabt, den neuen Wert zu bekommen (Issue #35).
        """
        return max(SETPOINT_IGNORE_MINUTES, int(self.trv_expected_interval / 60) * 2)

    def _regulating(self) -> bool:
        """Regelt die Integration gerade? Sonst darf der Gerätesollwert abweichen."""
        return not (self.paused or not self.hvac_on or self.monitor)

    def _step_of(self, entity_id: str) -> float | None:
        st = self.hass.states.get(entity_id)
        return (st.attributes or {}).get("target_temp_step") if st else None

    def _forget_setpoint(self, key: str) -> None:
        """Mismatch-Uhr und Sollwert-Referenz eines Geräts vergessen."""
        self._setpoint_off_since.pop(key, None)
        self._setpoint_ref.pop(key, None)

    def _mismatch_minutes(
        self, now: datetime, key: str, actual: float | None, expected: float | None
    ) -> int | None:
        step = self._step_of(key) if key else self._trv_attr("target_temp_step")
        if expected is None:
            self._forget_setpoint(key)
            return None
        previous = self._setpoint_ref.get(key)
        if previous is not None and abs(expected - previous) >= device_step(step) - 1e-6:
            # Neuer Schreibbefehl: Das Gerät hatte für den alten Wert seine Chance. Die Wartezeit
            # beginnt für den neuen Wert neu, sonst läuft die Uhr über mehrere Takte weiter (#104).
            self._setpoint_off_since.pop(key, None)
        self._setpoint_ref[key] = expected
        if actual is None or abs(actual - expected) < setpoint_limit(step):
            self._setpoint_off_since.pop(key, None)
            return None
        since = self._setpoint_off_since.get(key)
        if since is None:
            since = self._setpoint_off_since[key] = now
        return int((now - since).total_seconds() // 60)

    def _planned_off(self) -> bool:
        """Hat Raumklima den Raum bewusst ausgeschaltet (Kamin, Sommerpause …)?

        Dann ist „aus“ am Gerät gewollt und der dort stehende Sollwert egal (#83).
        """
        return not self.peek_plan()[0]

    def _setpoint_off_minutes(self, now: datetime) -> int | None:
        """Minuten, die das Haupt-Thermostat auf einem anderen Sollwert steht als erwartet."""
        if not self._regulating() or self.target_via != "setpoint" or self._planned_off():
            self._forget_setpoint("")
            return None
        return self._mismatch_minutes(now, "", self.trv_target, self.trv_expected_target)

    def _extra_off_minutes(self, extra: Any, now: datetime) -> int | None:
        """Dasselbe für ein Zusatz-Thermostat – mit seinem eigenen Abgleich."""
        if not self._regulating() or self._planned_off():
            self._forget_setpoint(extra.entity_id)
            return None
        expected = (extra.summary() or {}).get("setpoint_expected")
        return self._mismatch_minutes(now, extra.entity_id, extra.setpoint, expected)

    def _trv_down_confirmed(self) -> None:
        self._trv_down_cancel = None
        if self._trv_down_since is None or self.trv_reachable():
            return
        self._unavail_events.append(self._trv_down_since)
        minutes = (dt_util.utcnow() - self._trv_down_since).total_seconds() / 60
        self.log(
            CAT_DEVICE,
            tr("Thermostat nicht erreichbar"),
            tr(
                "seit {m} min keine Verbindung – das Gerät meldet sich sonst etwa alle {i} min; "
                "letzter Stand bleibt, Befehle werden nachgeholt",
                m=f"{minutes:.0f}",
                i=f"{self.trv_expected_interval / 60:.0f}",
            ),
            level="info" if self.outage_learning else "warn",
        )

    # ================================================================ Diagnose
    def diagnostics(self) -> dict[str, Any]:
        return {
            "config": self.config,
            "target_temp": self.target_temp,
            "hvac_on": self.hvac_on,
            "window_logic": self.window_logic,
            "window_raw": self._window_raw,
            "window_paused": self.window_paused,
            "last_valid_windows": self._last_valid_windows,
            "external_temperature": self._ext_value,
            "room_sensors": self.zones_summary(),
            "control_temperature": ctl(self, self._ext_value),
            "external_time": self._ext_time.isoformat() if self._ext_time else None,
            "humidity": self.current_humidity,
            "humidity_source": self.humidity_source,
            "sensor_ok": self.sensor_ok,
            "trv_available": self.trv_available(),
            "trv_temperature": self.trv_temperature,
            "trv_setpoint": self._trv_attr(ATTR_TEMPERATURE),
            "trv_preset": self._trv_attr("preset_mode"),
            "trv_on_preset": self.trv_on_preset,
            # Meldetakt und daraus folgende Ausfallgrenze (Issue #33) – macht Fehlalarme prüfbar
            "trv_interval_min": round(self.trv_expected_interval / 60, 1),
            "outage_min": round(self.outage_seconds / 60, 1),
            "outage_learned": not self.outage_learning,
            "outage_samples": len(getattr(self, "_outage_durations", ())),
            "off_method": self._off_method(),
            "calibration_mode": self.cal_mode,
            "offset": self.offset,
            "last_offset_sent": self._last_cal_value,
            "last_cal_send": self._last_cal_send.isoformat() if self._last_cal_send else None,
            "sync_state": self.sync.state,
            "sync_jobs": {
                key: {"description": job.description, "attempts": job.attempts}
                for key, job in self.sync.jobs.items()
            },
            "status": self.status,
            "plan": list(self.peek_plan()),
            "manual_until": self._manual_until.isoformat() if self._manual_until else None,
            "valve_sensor": self.valve_sensor,
            "valve_position": self.valve_position,
            "valve_shadow": self.valve_shadow(),
            "ventilation": self.vent.diagnostics() if self.vent else None,
        }
