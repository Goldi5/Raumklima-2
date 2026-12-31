"""Entfeuchter je Raum: nach Feuchtegrenze schalten, nicht gegen die Heizung arbeiten.

Die Steuerung ist absichtlich schlau, aber nicht überladen:

* an ab einer eigenen Einschaltschwelle (Standard: Raum-Feuchtegrenze)
* aus unter einer eigenen Ausschaltschwelle (Standard: fünf Prozent darunter)
* mindestens zehn Minuten laufen und zehn Minuten pausieren (Kompressorschutz)
* bei offenem Fenster oder fehlendem Feuchtewert ausschalten
* nach drei Stunden ohne Besserung den Schimmelschutz wieder zulassen (Heizung als Rückfall)
* eine manuelle Bedienung am Gerät wird für zwei Stunden respektiert
"""

from __future__ import annotations

from datetime import datetime, timedelta
import logging
from typing import Any

from homeassistant.util import dt as dt_util

from .const import (
    CONF_DEHUMIDIFIER,
    CONF_DEHUMIDIFIER_DELAY,
    CONF_DEHUMIDIFIER_ENERGY,
    CONF_DEHUMIDIFIER_OFF,
    CONF_DEHUMIDIFIER_ON,
    CONF_DEHUMIDIFIER_POWER,
)
from .decision_log import CAT_DEVICE
from .logic import to_float
from .msg import tr
from .shared import iso, parse_dt

_LOGGER = logging.getLogger(f"{__package__}.dehumidifier")

HYSTERESIS = 5.0
MIN_ON = 10
MIN_OFF = 10
MAX_RUN = 180
MANUAL_OVERRIDE_MIN = 120
IDLE_WATT = 3.0  # darunter arbeitet das Gerät nicht, auch wenn die Steckdose an ist (Tank voll, eigener Fühler)
RESUME_MAX = timedelta(hours=24)  # so alt darf ein vor dem Neustart begonnener Lauf höchstens sein
UNAVAILABLE_STATES = {"unavailable", "unknown"}


class DehumidifierManager:
    """Schaltet eine optional gewählte Entfeuchter-Entität nach der Raumfeuchte."""

    def __init__(self, controller: Any) -> None:
        self.c = controller
        self.hass = controller.hass
        self._on_since: datetime | None = None
        self._off_since: datetime | None = None
        self._last_cmd_at: datetime | None = None
        self._last_cmd_on: bool | None = None
        self._last_seen: str | None = None
        self._expecting: str | None = None
        self._expect_at: datetime | None = None
        self._manual_until: datetime | None = None
        self._maxed = False
        self._high_since: datetime | None = None
        self._runs = 0
        self._runtime_s = 0.0
        self._energy_kwh = 0.0
        self._energy_last: float | None = None
        # Tatsächlicher Lauf, nur zum Anzeigen – die Steuerung oben hängt nicht daran
        self._run_since: datetime | None = None
        self._last_run: tuple[datetime, datetime] | None = None
        # Leistungssensor, der diesen Entfeuchter nachweislich schon einmal arbeiten sah
        self._power_proven: str | None = None

    @property
    def entity_id(self) -> str | None:
        """Gewählte Entität oder None (Funktion ist dann aus)."""
        return self.c.config.get(CONF_DEHUMIDIFIER) or None

    @property
    def room_limit(self) -> float:
        """Feuchtegrenze des Raums – dieselbe Zahl wie beim Lüfthinweis."""
        return float(self.c.vent.humidity_limit)

    @property
    def on_limit(self) -> float:
        """Einschaltschwelle; ohne eigene Wahl gilt die Raum-Feuchtegrenze."""
        value = self.c.config.get(CONF_DEHUMIDIFIER_ON)
        return float(value) if value is not None else self.room_limit

    @property
    def off_limit(self) -> float:
        """Ausschaltschwelle; ohne eigene Wahl fünf Prozent unter dem Einschalten."""
        value = self.c.config.get(CONF_DEHUMIDIFIER_OFF)
        off = float(value) if value is not None else self.on_limit - HYSTERESIS
        # Eine Ausschaltschwelle auf oder über dem Einschalten würde dauerhaft laufen.
        return min(off, self.on_limit - 1.0)

    @property
    def delay_minutes(self) -> float:
        """So lange muss die Feuchte über der Einschaltschwelle bleiben (0 = sofort)."""
        value = to_float(self.c.config.get(CONF_DEHUMIDIFIER_DELAY))
        return max(0.0, value or 0.0)

    @property
    def power_entity(self) -> str | None:
        return str(self.c.config.get(CONF_DEHUMIDIFIER_POWER) or "") or None

    @property
    def energy_entity(self) -> str | None:
        return str(self.c.config.get(CONF_DEHUMIDIFIER_ENERGY) or "") or None

    def _sensor_value(self, entity: str | None) -> float | None:
        state = self.hass.states.get(entity) if entity else None
        return to_float(state.state) if state is not None else None

    @property
    def power(self) -> float | None:
        """Aktuelle Leistung in Watt – nur mit Leistungssensor."""
        entity = self.power_entity
        state = self.hass.states.get(entity) if entity else None
        value = to_float(state.state) if state is not None else None
        if value is None:
            return None
        return round(value * 1000.0, 1) if str(state.attributes.get("unit_of_measurement") or "").lower() == "kw" else round(value, 1)

    @property
    def energy(self) -> float | None:
        """Zählerstand in kWh – nur mit passendem Zähler."""
        entity = self.energy_entity
        state = self.hass.states.get(entity) if entity else None
        value = to_float(state.state) if state is not None else None
        if value is None:
            return None
        return round(value / 1000.0, 4) if str(state.attributes.get("unit_of_measurement") or "").lower() == "wh" else round(value, 4)

    @property
    def runs(self) -> int:
        return self._runs

    @property
    def runtime_min(self) -> float:
        seconds = self._runtime_s
        if self._on_since is not None:
            seconds += max(0.0, (dt_util.utcnow() - self._on_since).total_seconds())
        return round(seconds / 60.0, 1)

    @property
    def energy_kwh(self) -> float:
        return round(self._energy_kwh, 3)

    @property
    def limit(self) -> float:
        """Bisheriger Name für die Einschaltschwelle (Karte, Protokoll)."""
        return self.on_limit

    @property
    def humidity(self) -> float | None:
        return self.c.current_humidity

    @property
    def window_open(self) -> bool:
        return bool(self.c.window_paused)

    @property
    def state(self) -> str | None:
        state = self.hass.states.get(self.entity_id) if self.entity_id else None
        return state.state if state is not None else None

    @property
    def available(self) -> bool:
        if not self.entity_id:
            return False
        state = self.hass.states.get(self.entity_id)
        return state is not None and state.state not in UNAVAILABLE_STATES

    @property
    def active(self) -> bool:
        """Läuft der Entfeuchter gerade?"""
        return self.available and self.state == "on"

    @property
    def working(self) -> bool | None:
        """Arbeitet er wirklich? Mit Leistungssensor zählt die Leistung, sonst der Schalter.

        None: eingeschaltet, aber der Leistungssensor hat (nach einem Neustart) noch keinen Wert.
        Der Sensor zählt erst, wenn er bei eingeschaltetem Gerät schon einmal Leistung gezeigt hat:
        ein falsch gewählter Sensor meldete sonst dauerhaft „arbeitet nicht“.
        """
        if not self.active or not self.power_entity or self._power_proven != self.power_entity:
            return self.active
        return None if self.power is None else self.power >= IDLE_WATT

    def _track_run(self, state: Any, now: datetime) -> None:
        """Beginn und Ende des letzten Laufs merken; ein Neustart von Home Assistant unterbricht ihn nicht."""
        if self._run_since is not None and now - self._run_since > RESUME_MAX and self._last_seen is None:
            self._run_since = None
        if self.active and self.power_entity and (self.power or 0.0) >= IDLE_WATT:
            self._power_proven = self.power_entity
        working = self.working
        if working is None:
            return
        if working:
            if self._run_since is None:
                self._run_since = now if self._power_proven == self.power_entity and self.power is not None else min(now, state.last_changed)
                self._save_stats()
        elif self._run_since is not None:
            end = min(now, state.last_changed) if state.state != "on" else now
            self._last_run = (self._run_since, max(self._run_since, end))
            self._run_since = None
            self._save_stats()

    def run_info(self) -> dict[str, Any] | None:
        """Für die Gastseite: läuft seit … oder letzter Lauf mit Ende und Dauer."""
        if not self.available:
            return None
        last, working = self._last_run, self.working
        return {
            "on": working is not False,
            "idle": self.active and working is False,
            "switched": self._target_state() == "on",
            "pending": self._target_state() != self.state,
            "free_at": iso(self.free_at()),
            "since": iso(self._run_since) if working is not False else None,
            "last": iso(last[1]) if last else None,
            "minutes": round((last[1] - last[0]).total_seconds() / 60) if last else None,
        }

    def _target_state(self) -> str | None:
        """Schalterstellung; kurz nach einem Befehl schon die erwartete."""
        if self._expecting and self._expect_at and dt_util.utcnow() < self._expect_at:
            return self._expecting
        return self.state

    def free_at(self) -> datetime | None:
        """Ab wann von Hand geschaltet werden darf (Kompressorschutz), None = sofort."""
        now = dt_util.utcnow()
        times = [self._last_cmd_at + timedelta(seconds=60)] if self._last_cmd_at else []
        if self._target_state() != "on" and self._off_since:
            times.append(self._off_since + timedelta(minutes=MIN_OFF))
        latest = max(times, default=now)
        return latest if latest > now else None

    def switch_by_hand(self, on: bool) -> bool:
        """Vom Gast geschaltet: gilt zwei Stunden wie eine Bedienung am Gerät, danach regelt die Feuchte."""
        now = dt_util.utcnow()
        if not self.available or self.free_at() is not None or (on and self.window_open):
            return False
        if (self._target_state() == "on") != on:
            self._command(on, now, "guest")
        self._manual_until = now + timedelta(minutes=MANUAL_OVERRIDE_MIN)
        self._maxed = False
        return True

    @property
    def maxed(self) -> bool:
        """Zu lange ohne Besserung – Heizung darf wieder schützen."""
        return self._maxed

    @property
    def suppresses_mold(self) -> bool:
        """Darf der Entfeuchter den Schimmelschutz-Heizboost übernehmen?"""
        return self.active and not self._maxed

    def update(self, now: datetime | None = None) -> None:
        """Zustand und Feuchte prüfen und bei Bedarf schalten."""
        now = now or dt_util.utcnow()
        entity = self.entity_id
        if not entity:
            self._reset()
            return
        state = self.hass.states.get(entity)
        if state is None:
            self._last_seen = None
            return
        self._track_energy()
        available = state.state not in UNAVAILABLE_STATES
        if not available:
            if state.state == "on":
                self._command(False, now, "unavailable")
            self._last_seen = None
            return

        self._track_run(state, now)
        # Laufzeit und Starts zählen – auch bei manueller Bedienung.
        if state.state == "on" and self._on_since is None:
            recent = self._last_cmd_on and self._last_cmd_at and now - self._last_cmd_at < timedelta(minutes=5)
            self._on_since = self._last_cmd_at if recent else now
            self._runs += 1
            self._save_stats()
        elif state.state != "on" and self._on_since is not None:
            self._runtime_s += max(0.0, (now - self._on_since).total_seconds())
            self._on_since = None
            self._save_stats()

        # Auf eine bestätigte Änderung warten: keine Fremdbedienung vermuten.
        if self._expecting and self._expect_at and now < self._expect_at:
            if state.state == self._expecting:
                self._last_seen = state.state
                self._expecting = None
                self._expect_at = None
            return
        if self._last_seen is not None and state.state != self._last_seen:
            # Am Gerät oder an der Steckdose selbst bedient – zwei Stunden nicht dagegensteuern.
            self._manual_until = now + timedelta(minutes=MANUAL_OVERRIDE_MIN)
            self._maxed = False
        self._last_seen = state.state
        self._expecting = None
        self._expect_at = None

        is_on = state.state == "on"
        hum = self.humidity
        if hum is None:
            self._high_since = None
            if is_on:
                self._command(False, now, "sensor")
            return

        if self.window_open:
            self._high_since = None
            if is_on:
                self._command(False, now, "window")
            self._on_since = None
            return

        if self._manual_until and now < self._manual_until:
            return

        if is_on:
            self._high_since = None
            if (now - self._on_since) >= timedelta(minutes=MAX_RUN) and hum > self.off_limit:
                if not self._maxed:
                    self._maxed = True
                    self.c.log(
                        CAT_DEVICE,
                        tr("Entfeuchter läuft seit {m} min ohne Besserung – Heizung schützt weiter", m=MAX_RUN),
                        tr("Feuchte {h} % bleibt über {l} %", h=f"{hum:.0f}", l=f"{self.off_limit:.0f}"),
                        level="warn",
                    )
            else:
                self._maxed = False
        else:
            if hum < self.off_limit:
                self._maxed = False

        if not is_on and hum >= self.on_limit and not self._maxed:
            if self._high_since is None:
                self._high_since = now
            if (now - self._high_since) >= timedelta(minutes=self.delay_minutes) and self._ready_start(now):
                self._command(True, now, "humidity")
        elif hum < self.on_limit:
            self._high_since = None

        if is_on and hum <= self.off_limit and (
            self._on_since is None or now - self._on_since >= timedelta(minutes=MIN_ON)
        ):
            self._command(False, now, "humidity")

    def _track_energy(self) -> None:
        """Zählerstand mitzählen – ohne Zähler bleibt der Verbrauch unbekannt."""
        value = self.energy
        if value is None:
            return
        if self._energy_last is None:
            self._energy_last = value
            return
        delta = value - self._energy_last
        # Gegen Zähler-Reset/Sprünge absichern: nur plausible positive Differenzen zählen.
        if 0 < delta < 10:
            self._energy_kwh += delta
            self._save_stats()
        self._energy_last = value

    def _save_stats(self) -> None:
        save = getattr(self.c, "_save", None)
        if callable(save):
            save()

    def dump(self) -> dict[str, Any]:
        """Verbrauchswerte für den Speicher."""
        return {
            "entity": self.entity_id,
            "runs": self._runs,
            "runtime_s": round(self._runtime_s, 1),
            "energy_kwh": round(self._energy_kwh, 4),
            "energy_last": self._energy_last,
            "run_since": iso(self._run_since),
            "power_proven": self._power_proven,
            "last_run": [iso(t) for t in self._last_run] if self._last_run else None,
        }

    def load(self, data: Any) -> None:
        """Verbrauchswerte aus dem Speicher laden."""
        if not isinstance(data, dict):
            return
        if data.get("entity") and data.get("entity") != self.entity_id:
            return
        try:
            self._runs = max(0, int(data.get("runs") or 0))
            self._runtime_s = max(0.0, float(data.get("runtime_s") or 0.0))
            self._energy_kwh = max(0.0, float(data.get("energy_kwh") or 0.0))
            last = to_float(data.get("energy_last"))
            self._energy_last = last
            self._run_since = parse_dt(data.get("run_since"))
            self._power_proven = data.get("power_proven")
            start, end = (parse_dt(t) for t in data.get("last_run") or (None, None))
            self._last_run = (start, end) if start and end else None
        except (TypeError, ValueError):
            return

    def _ready_start(self, now: datetime) -> bool:
        """Kompressorschutz: nach dem Ausgehen erst einmal pausieren."""
        if self._last_cmd_at and now - self._last_cmd_at < timedelta(seconds=60):
            return False
        return not (self._off_since and now - self._off_since < timedelta(minutes=MIN_OFF))

    def _command(self, on: bool, now: datetime, reason: str) -> None:
        """Befehl senden und die erwartete Bestätigung vormerken."""
        entity = self.entity_id
        if not entity or reason == "unavailable":
            return
        if self._last_cmd_at and now - self._last_cmd_at < timedelta(seconds=60):
            return
        self._last_cmd_at = now
        self._last_cmd_on = on
        self._expecting = "on" if on else "off"
        self._expect_at = now + timedelta(seconds=30)
        self._high_since = None
        if on:
            self._off_since = None
        else:
            self._off_since = now
        title = tr("Entfeuchter an") if on else tr("Entfeuchter aus")
        body = tr(
            "Feuchte {h} % · an {on} % / aus {off} %",
            h=f"{self.humidity or 0:.0f}",
            on=f"{self.on_limit:.0f}",
            off=f"{self.off_limit:.0f}",
        )
        self.c.log(CAT_DEVICE, title, body)
        self.hass.async_create_task(self._call(entity, on))

    async def _call(self, entity: str, on: bool) -> None:
        """Entfeuchter je nach Domäne schalten (switch, fan, humidifier, input_boolean)."""
        domain = entity.split(".", 1)[0]
        service = "turn_on" if on else "turn_off"
        try:
            await self.hass.services.async_call(domain, service, {"entity_id": entity}, blocking=True)
        except Exception as err:  # noqa: BLE001 – ein unbekanntes Gerät darf den Raum nicht blockieren
            self.c.log(
                CAT_DEVICE,
                tr("Entfeuchter nicht erreichbar"),
                f"{entity}: {err}",
                level="warn",
            )

    def _reset(self) -> None:
        self._on_since = None
        self._off_since = None
        self._last_cmd_at = None
        self._last_cmd_on = None
        self._last_seen = None
        self._expecting = None
        self._expect_at = None
        self._manual_until = None
        self._maxed = False
        self._high_since = None
        self._run_since = None
        self._last_run = None

    def summary(self) -> dict[str, Any]:
        """Kompakter Zustand für Karte, Diagnose und Protokoll."""
        return {
            "entity": self.entity_id,
            "state": self.state,
            "available": self.available,
            "active": self.active,
            # Der gespeicherte Beginn übersteht einen Neustart, _on_since nicht
            "since": iso((self._run_since if self.active else None) or self._on_since),
            "maxed": self._maxed,
            "manual_until": self._manual_until.isoformat() if self._manual_until else None,
            "room_limit": self.room_limit,
            "on_limit": self.on_limit,
            "off_limit": self.off_limit,
            "limit": self.on_limit,
            "delay": self.delay_minutes,
            "power": self.power,
            "energy": self.energy,
            "energy_kwh": self.energy_kwh,
            "runs": self.runs,
            "runtime_min": self.runtime_min,
        }