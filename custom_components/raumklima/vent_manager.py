"""Lüftungsassistent: bewertet Feuchte, Fenster und Temperatur, benachrichtigt."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timedelta
import logging
from typing import TYPE_CHECKING, Any

from homeassistant.core import callback
from homeassistant.helpers.event import async_call_later, async_track_time_interval
from homeassistant.util import dt as dt_util

from .const import (
    CO2_LIMIT_DEFAULT,
    CONF_AIRING_ACTIVITY,
    CONF_AIRING_ACTIVITY_AFTER,
    CONF_AIRING_ACTIVITY_W,
    CONF_AIRING_WINDOWS,
    CONF_CO2_LIMIT,
    CONF_HUMIDITY_SENSOR,
    CONF_LEARN_AIRING,
    CONF_LONG_AIRING,
    CONF_LONG_AIRING_REMIND,
    CONF_NIGHT_ALARM,
    CONF_NOTIFY_CAP,
    CONF_NOTIFY_TARGETS,
    CONF_QUIET_END,
    CONF_QUIET_START,
    CONF_REPEAT_MINUTES,
    CONF_ROOM_TYPE,
    CONF_TTS_TARGETS,
    CONF_VENT_FROM,
    CONF_VENT_TO,
    CONF_WEATHER,
    KIND_TOO_COLD,
    KIND_WINDOW_AWAY,
    NOTIFY_ACTION_EVENT,
    NOTIFY_CAP_DEFAULT,
    NOTIFY_CAPPED_KINDS,
    VENT_FROM_DEFAULT,
    VENT_TO_DEFAULT,
)
from .live_activity import LiveCountdown
from .logic import in_airing_window, to_float
from .msg import dec, tr
from .planning import NIGHT_ALARM_TEMP, NIGHT_MORNING_REPEAT, in_time_window
from .vent_const import (
    AIRING_CAP_RESET_MINUTES,
    EVAL_INTERVAL,
    HIGH_DELAY_MINUTES,
    HUMIDITY_HYSTERESIS,
    KIND_OF,
    MESSAGES,
)
from .vent_notify import VentNotifyMixin
from .ventilation import (
    AIRING_EFFECT_MINUTES,
    BATHROOM_HUMID_TARGET,
    DEFAULT_ROOM_TYPE,
    HUMID_AIRING_MAX_MINUTES,
    PM25_DONE,
    PM25_LIMIT,
    ROOM_TYPES,
    VENT_AIRING,
    VENT_DONE,
    VENT_OK,
    VENT_PLEASE_CLOSE,
    VENT_PLEASE_OPEN,
    VENT_TOO_COLD,
    VentInput,
    absolute_humidity,
    airing_dries,
    airing_effect,
    dew_point,
    evaluate,
    mold_risk,
    recommended_duration,
)

if TYPE_CHECKING:
    from .controller import RaumklimaController

_LOGGER = logging.getLogger(__name__)

class VentilationManager(VentNotifyMixin):
    """Lüftungsassistent für einen Raum."""

    def __init__(self, controller: RaumklimaController, stored: dict[str, Any] | None) -> None:
        self.c = controller
        self.hass = controller.hass
        cfg = controller.config
        self.room_type: str = cfg.get(CONF_ROOM_TYPE) or DEFAULT_ROOM_TYPE
        default_min, default_hum = ROOM_TYPES.get(self.room_type, ROOM_TYPES[DEFAULT_ROOM_TYPE])
        # Über Regler (number) einstellbar, dauerhaft gespeichert
        self.humidity_limit: float = default_hum
        self.min_temp: float = default_min
        self.max_drop: float = 3.0
        self.enabled: bool = True
        self.load(stored)
        self._cfg = cfg
        self._window_away_sent: datetime | None = None

        self.state: str = VENT_OK
        self.reason: str = "humidity"  # warum „Bitte lüften“: humidity / co2
        self.window_open_since: datetime | None = None
        self.temp_at_open: float | None = None
        self.humidity_high_since: datetime | None = None
        self.pm25_high_since: datetime | None = None
        self.snooze_until: datetime | None = None
        self.muted_until: datetime | None = None
        self._last_sent: dict[str, datetime] = {}
        self._airing_reason: str | None = None  # co2 / pm25 / humidity – für den „fertig"-Text
        self._long_notice_for: datetime | None = None  # Öffnung, für die „ich erinnere nicht mehr“ kam
        self._late_notice_for: datetime | None = None  # Öffnung, für die die Spät-Erinnerung kam
        self._repeat_count: dict[str, int] = {}
        self._done_for: datetime | None = None  # Öffnung, für die „Luft ausgetauscht" kam
        self._was_open = False  # Fensterzustand im letzten Tick (für die Deckel-Erneuerung)
        self._open_minutes_last = 0.0  # wie lange es beim Schließen offen war
        # Tagesdeckel: {Sorte: ("JJJJ-MM-TT", Anzahl)} – verhindert Dauerfeuer bei gleichbleibendem Zustand.
        self._sent_today: dict[str, tuple[str, int]] = {}
        self._night_alarm_sent = False
        self.live = LiveCountdown(self)
        self._last_shown: str | None = None
        self._last_phase: str | None = None
        self._night_morning_sent: datetime | None = None
        self._restored_since: datetime | None = None  # aus dem Speicher, einmalig zu übernehmen
        self._unsubs: list[Callable[[], None]] = []
        # Lüft-Erfolg (#131): Feuchte beim Öffnen und Schließen, Prüfung 30 min danach
        self._air_open: tuple[float | None, float | None] | None = None  # (g/m³, %)
        self._air_close: tuple[float | None, float | None] | None = None
        self._effect_unsub: Callable[[], None] | None = None
        self._effect_at: datetime | None = None
        self.last_effect: dict[str, Any] | None = None

    def load(self, stored: dict[str, Any] | None) -> None:
        """Gespeicherte Reglerwerte übernehmen."""
        if not stored:
            return
        # Raumtyp geändert? Dann gelten dessen Standardwerte statt der alten
        if stored.get("room_type", self.room_type) == self.room_type:
            self.humidity_limit = float(stored.get("humidity_limit", self.humidity_limit))
            self.min_temp = float(stored.get("min_temp", self.min_temp))
        self.max_drop = float(stored.get("max_drop", self.max_drop))
        self.enabled = bool(stored.get("enabled", self.enabled))
        # Seit wann das Fenster offen ist, überlebt einen Neustart (Issue #9)
        self._restored_since = dt_util.parse_datetime(stored.get("window_open_since") or "")
        # Schon gesendete Fenster-Meldungen dieser Öffnung: nach dem Neustart nicht noch einmal
        self._long_notice_for = dt_util.parse_datetime(stored.get("long_notice_for") or "")
        self._late_notice_for = dt_util.parse_datetime(stored.get("late_notice_for") or "")
        self._window_away_sent = dt_util.parse_datetime(stored.get("window_away_sent") or "")
        self.snooze_until = dt_util.parse_datetime(stored.get("snoozed_until") or "")
        self.muted_until = dt_util.parse_datetime(stored.get("muted_until") or "")
        raw = stored.get("sent_today") or {}
        if isinstance(raw, dict):
            self._sent_today = {
                str(k): (str(v[0]), int(v[1]))
                for k, v in raw.items()
                if isinstance(v, (list, tuple)) and len(v) == 2
            }
        # Wann zuletzt erinnert wurde, muss einen Neustart überleben: sonst steht nach jedem
        # Core-Neustart die Wiederholungssperre offen und dieselbe Meldung geht sofort wieder raus.
        raw_last = stored.get("last_sent") or {}
        if isinstance(raw_last, dict):
            for key, value in raw_last.items():
                parsed = dt_util.parse_datetime(str(value))
                if parsed is not None:
                    self._last_sent[str(key)] = parsed
        raw_repeat = stored.get("repeat_count") or {}
        if isinstance(raw_repeat, dict):
            self._repeat_count = {
                str(k): int(v) for k, v in raw_repeat.items() if isinstance(v, (int, float))
            }
        reason = stored.get("airing_reason")
        self._airing_reason = reason if reason in ("co2", "pm25", "humidity") else None

    # ------------------------------------------------------------ Zentrale oder Raum
    def _hub_opt(self, key: str, room_key: str, fallback: Any) -> Any:
        hub = self.c.hub
        if hub is not None:
            value = hub.opt(key)
            if value not in (None, "", []):
                return value
        value = self._cfg.get(room_key)
        return fallback if value in (None, "") else value

    @property
    def weather(self) -> str | None:
        hub = self.c.hub
        if hub is not None and hub.weather:
            return hub.weather
        return self._cfg.get(CONF_WEATHER)

    @property
    def quiet_start(self) -> str:
        return str(self._hub_opt("quiet_start", CONF_QUIET_START, "22:00"))

    @property
    def quiet_end(self) -> str:
        return str(self._hub_opt("quiet_end", CONF_QUIET_END, "07:00"))

    @property
    def quiet_end_weekend(self) -> str | None:
        hub = self.c.hub
        return (hub.opt("quiet_end_weekend") or None) if hub else None

    @property
    def repeat_minutes(self) -> float:
        return float(self._hub_opt("repeat_minutes", CONF_REPEAT_MINUTES, 5))

    # ------------------------------------------------------------ Dauerlüftung
    def _room_opt(self, key: str, fallback: Any) -> Any:
        value = self._cfg.get(key)
        return fallback if value in (None, "") else value

    def _co2_limit(self) -> float:
        """CO₂-Grenze dieses Raums (Standard 1000 ppm)."""
        value = self._room_opt(CONF_CO2_LIMIT, CO2_LIMIT_DEFAULT)
        try:
            limit = float(value)
        except (TypeError, ValueError):
            return float(CO2_LIMIT_DEFAULT)
        return limit if 400 <= limit <= 3000 else float(CO2_LIMIT_DEFAULT)

    def _cap(self) -> int:
        """Wie viele wiederkehrende Meldungen dieser Raum pro Tag bekommen darf (0 = alle)."""
        value = self._room_opt(CONF_NOTIFY_CAP, NOTIFY_CAP_DEFAULT)
        try:
            return int(value)
        except (TypeError, ValueError):
            return NOTIFY_CAP_DEFAULT

    def _vent_hint_allowed(self, now: datetime) -> bool:
        """Lüfthinweise nur im eingestellten Zeitfenster (zusätzlich zur Ruhezeit).

        Nachts um drei interessiert niemanden, dass gelüftet werden könnte – geweckt wird
        trotzdem. Gleiche Start- und Endzeit heißt „immer".
        """
        hub = self.c.hub
        if hub is None:
            return True
        start = str(hub.opt(CONF_VENT_FROM) or VENT_FROM_DEFAULT)
        end = str(hub.opt(CONF_VENT_TO) or VENT_TO_DEFAULT)
        if not start or not end or start == end:
            return True
        return in_time_window(dt_util.as_local(now), start, end)

    def _reset_caps(self) -> None:
        """Deckel nach einem echten Lüftvorgang erneuern.

        Der Tagesdeckel soll die Wiederholung im selben Zustand bremsen, nicht den nächsten
        Anlass. Wer gelüftet hat, darf danach wieder erinnert werden.
        """
        if not self._sent_today:
            return
        self._sent_today.clear()
        self.c.save()

    def _cap_reached(self, kind: str, now: datetime) -> bool:
        """Tagesdeckel für Sorten, die sich ohne neues Ereignis wiederholen."""
        cap = self._cap()
        if cap <= 0 or KIND_OF.get(kind) not in NOTIFY_CAPPED_KINDS:
            return False
        day, count = self._sent_today.get(kind, ("", 0))
        return day == now.date().isoformat() and count >= cap

    def _count_sent(self, kind: str, now: datetime) -> None:
        day = now.date().isoformat()
        old_day, count = self._sent_today.get(kind, ("", 0))
        self._sent_today[kind] = (day, (count if old_day == day else 0) + 1)
        self.c.save()

    @property
    def long_airing_minutes(self) -> float:
        """Ab so vielen Minuten offenem Fenster wird nicht mehr erinnert (0 = aus)."""
        return float(self._room_opt(CONF_LONG_AIRING, 20))

    @property
    def long_airing_remind(self) -> float:
        """Eine stille Erinnerung nach so vielen Minuten (0 = aus)."""
        return float(self._room_opt(CONF_LONG_AIRING_REMIND, 90))

    @property
    def learn_airing(self) -> bool:
        return bool(self._room_opt(CONF_LEARN_AIRING, True))

    @property
    def airing_windows(self) -> list[dict[str, Any]]:
        return list(self._room_opt(CONF_AIRING_WINDOWS, []) or [])

    def activity(self, now: datetime | None = None) -> str | None:
        """Läuft ein Gerät, bei dem Lüften gewollt ist (Crosstrainer, Dunstabzug …)? Name oder None.

        Schalter/Helfer zählen bei „an“, Leistungsfühler ab ``airing_activity_watts``. Nach dem Ende
        gilt noch ``airing_activity_after`` Minuten Nachlauf.
        """
        now = now or dt_util.now()
        ents = list(self._room_opt(CONF_AIRING_ACTIVITY, []) or [])
        if not ents:
            return None
        watts = float(self._room_opt(CONF_AIRING_ACTIVITY_W, 5))
        for ent in ents:
            st = self.c.hass.states.get(ent)
            if st is None:
                continue
            if ent.startswith("sensor."):
                val = to_float(st.state)
                if val is not None and str(st.attributes.get("unit_of_measurement", "")).lower() == "kw":
                    val *= 1000
                active = val is not None and val >= watts
            else:
                active = st.state in ("on", "home", "playing")
            if active:
                self._activity_seen = now
                self._activity_name = str(st.attributes.get("friendly_name") or ent)
                return self._activity_name
        seen = getattr(self, "_activity_seen", None)
        after = float(self._room_opt(CONF_AIRING_ACTIVITY_AFTER, 15))
        if seen is not None and (now - seen).total_seconds() <= after * 60:
            return getattr(self, "_activity_name", None)
        return None

    @property
    def phase(self) -> str | None:
        """Warum gerade nicht erinnert wird: planned / learned / long / short.

        ``short`` heißt: normales Lüften, hier kommen die Erinnerungen wie gewohnt.
        """
        if not self.window_open_since:
            return None
        now = dt_util.now()
        if self.activity(now):
            return "activity"
        if in_airing_window(self.airing_windows, now):
            return "planned"
        if self.learn_airing and self.c.airing_learned(now):
            return "learned"
        limit = self.long_airing_minutes
        if limit > 0 and self.open_minutes >= limit:
            return "long"
        return "short"

    @property
    def notify_targets(self) -> list[str]:
        hub = self.c.hub
        if hub is not None:
            return sorted({t for k in KIND_OF.values() for t in hub.targets(k)})
        return list(self._cfg.get(CONF_NOTIFY_TARGETS) or [])

    @property
    def tts_targets(self) -> list[str]:
        hub = self.c.hub
        if hub is not None:
            return sorted({t for k in KIND_OF.values() for t in hub.targets(k, "tts")})
        return list(self._cfg.get(CONF_TTS_TARGETS) or [])

    # ------------------------------------------------------------ Lifecycle
    async def async_start(self) -> None:
        self._unsubs.append(
            async_track_time_interval(self.hass, self._on_tick, EVAL_INTERVAL)
        )
        self._unsubs.append(
            self.hass.bus.async_listen(NOTIFY_ACTION_EVENT, self._on_notify_action)
        )
        if self.c.window_open:
            self.window_open_since = self._take_restored() or dt_util.utcnow()
            self.temp_at_open = self.c.current_temperature
        self.update()

    def async_stop(self) -> None:
        self.live.end()
        self._cancel_effect_check()
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()

    def _current_reason(self) -> str:
        """Warum lüften? Feinstaub vor CO₂ vor Feuchte."""
        if (self.c.current_pm25 or 0) >= PM25_LIMIT and self.pm25_high_since is not None:
            minutes = (dt_util.utcnow() - self.pm25_high_since).total_seconds() / 60
            if minutes >= HIGH_DELAY_MINUTES:
                return "pm25"
        if (self.c.current_co2 or 0) >= self._co2_limit():
            return "co2"
        return "humidity"

    @property
    def restored_open(self) -> datetime | None:
        """Öffnungszeitpunkt aus dem Speicher, solange er noch nicht übernommen wurde."""
        return self._restored_since

    def discard_restored(self) -> None:
        """Gespeicherten Öffnungszeitpunkt verwerfen (Raum ohne Fensterkontakt, #102)."""
        self._restored_since = None

    def _take_restored(self) -> datetime | None:
        """Den gespeicherten Öffnungszeitpunkt genau einmal übernehmen (nach einem Neustart)."""
        since, self._restored_since = self._restored_since, None
        if since is None or since > dt_util.utcnow():
            return None
        return since

    def export(self) -> dict[str, Any]:
        return {
            "room_type": self.room_type,
            "humidity_limit": self.humidity_limit,
            "min_temp": self.min_temp,
            "max_drop": self.max_drop,
            "enabled": self.enabled,
            "window_open_since": self.window_open_since.isoformat() if self.window_open_since else None,
            "long_notice_for": self._long_notice_for.isoformat() if self._long_notice_for else None,
            "late_notice_for": self._late_notice_for.isoformat() if self._late_notice_for else None,
            "window_away_sent": self._window_away_sent.isoformat() if self._window_away_sent else None,
            "snoozed_until": self.snooze_until.isoformat() if self.snooze_until else None,
            "muted_until": self.muted_until.isoformat() if self.muted_until else None,
            "airing_reason": self._airing_reason,
            "sent_today": {k: [d, n] for k, (d, n) in self._sent_today.items()},
            "last_sent": {k: v.isoformat() for k, v in self._last_sent.items()},
            "repeat_count": dict(self._repeat_count),
        }

    # ------------------------------------------------------------ Messwerte
    @property
    def humidity(self) -> float | None:
        return self.c.current_humidity

    def _weather_attr(self, attr: str) -> float | None:
        if not self.weather:
            return None
        state = self.hass.states.get(self.weather)
        if state is None:
            return None
        if self.weather.startswith("weather."):
            return to_float(state.attributes.get(attr))
        # Alternativ: ein Temperatur-Sensor (nur Temperatur)
        return to_float(state.state) if attr == "temperature" else None

    @property
    def outdoor_temp(self) -> float | None:
        # Eigene Wetterstation hat Vorrang (wie bei der Heizsaison), sonst Wetterdienst
        hub = self.c.hub
        if hub is not None:
            value = hub.outdoor_temp()
            if value is not None:
                return value
        return self._weather_attr("temperature")

    @property
    def outdoor_humidity(self) -> float | None:
        # D#122: eigener Außenfeuchte-Fühler hat Vorrang vor dem Wetterdienst
        hub = self.c.hub
        if hub is not None:
            value = hub.outdoor_humidity()
            if value is not None:
                return value
        return self._weather_attr("humidity")

    @property
    def dew_point(self) -> float | None:
        return dew_point(self.c.current_temperature, self.humidity)

    @property
    def abs_humidity(self) -> float | None:
        return absolute_humidity(self.c.current_temperature, self.humidity)

    @property
    def outdoor_abs_humidity(self) -> float | None:
        return absolute_humidity(self.outdoor_temp, self.outdoor_humidity)

    @property
    def duration(self) -> int:
        return recommended_duration(self.outdoor_temp, dt_util.now().month)

    @property
    def open_minutes(self) -> float:
        if not self.window_open_since:
            return 0.0
        return (dt_util.utcnow() - self.window_open_since).total_seconds() / 60

    @property
    def humid_target(self) -> float | None:
        """Bad: erst unter 60 % gilt die Luft als ausgetauscht (sonst Grenze minus Hysterese)."""
        return BATHROOM_HUMID_TARGET if self.room_type == "bathroom" else None

    @property
    def close_after(self) -> float:
        """Minuten bis „bitte schließen“ – solange es noch feucht ist und draußen trockener, länger."""
        goal = self.humid_target if self.humid_target is not None else self.humidity_limit - HUMIDITY_HYSTERESIS
        if self.humidity is not None and self.dries and self.humidity >= goal:
            return float(max(self.duration, HUMID_AIRING_MAX_MINUTES))
        return float(self.duration)

    @property
    def remaining_seconds(self) -> int | None:
        if not self.window_open_since:
            return None
        return max(0, int(self.close_after * 60 - self.open_minutes * 60))

    @property
    def mold_risk(self) -> bool:
        hours = 0.0
        if self.humidity_high_since:
            hours = (dt_util.utcnow() - self.humidity_high_since).total_seconds() / 3600
        return mold_risk(self.humidity, self.c.current_temperature, hours)

    @property
    def dries(self) -> bool:
        return airing_dries(self.abs_humidity, self.outdoor_abs_humidity)

    # ------------------------------------------------------------ Ereignisse
    @callback
    def on_window_raw(self, is_open: bool) -> None:
        """Vom Controller bei echtem Fensterwechsel (ohne Verzögerung)."""
        if is_open and not self.window_open_since:
            self.window_open_since = self._take_restored() or dt_util.utcnow()
            if self._airing_reason is None:
                # Grund aus den aktuellen Werten – auch wenn die Aufforderung vor einem Neustart kam
                self._airing_reason = self._current_reason()
            self.temp_at_open = self.c.current_temperature
            self._air_open = (self.abs_humidity, self.humidity)
            self._cancel_effect_check()
            self._repeat_count.pop(VENT_PLEASE_CLOSE, None)
            self._repeat_count.pop(VENT_TOO_COLD, None)
            self._night_alarm_sent = False
            self._night_morning_sent = None
            # Sofort sichern: sonst überlebt der Öffnungszeitpunkt keinen Neustart,
            # solange der Raum sonst nichts zu tun hat (Issue #9).
            self.c.save()
        elif not is_open and self.window_open_since:
            minutes = self.open_minutes
            if minutes >= 1:
                self.c.record_airing(self.window_open_since, minutes)
                self._schedule_effect_check(minutes)
            self._long_notice_for = None
            self._late_notice_for = None
            self.window_open_since = None
            self._restored_since = None
            self.temp_at_open = None
            self._last_sent.pop(VENT_PLEASE_OPEN, None)
            self.humidity_high_since = None if (self.humidity or 0) < self.humidity_limit else dt_util.utcnow()
            self.c.save()
        self.update()

    @callback
    def _on_tick(self, _now: datetime) -> None:
        self.update()

    @callback
    def _min_minutes(self) -> int | None:
        """Mindestdauer aus der Einstellung des Raums; 0 = automatisch aus der Empfehlung."""
        from .const import CONF_AIRING_MIN_MINUTES

        try:
            value = int(self.c.config.get(CONF_AIRING_MIN_MINUTES) or 0)
        except (TypeError, ValueError):
            return None
        return value if value > 0 else None

    def update(self) -> None:
        """Neu bewerten und ggf. benachrichtigen."""
        hum = self.humidity
        now = dt_util.utcnow()
        # Nach einem echten Lüftvorgang ist der Deckel wieder frei: das Fenster war zu,
        # also hat der Hinweis gewirkt. Kurzes Auf- und Zumachen zählt nicht.
        open_now = bool(self.c.window_open)
        if open_now:
            self._open_minutes_last = self.open_minutes
        elif self._was_open and self._open_minutes_last >= AIRING_CAP_RESET_MINUTES:
            self._reset_caps()
        self._was_open = open_now
        if hum is not None and hum >= self.humidity_limit:
            if self.humidity_high_since is None:
                self.humidity_high_since = now
        elif hum is not None and hum < self.humidity_limit - HUMIDITY_HYSTERESIS:
            self.humidity_high_since = None
        pm = self.c.current_pm25
        if pm is not None and pm >= PM25_LIMIT:
            if self.pm25_high_since is None:
                self.pm25_high_since = now
        elif pm is not None and pm < PM25_DONE:
            self.pm25_high_since = None
        high_minutes = (
            (now - self.humidity_high_since).total_seconds() / 60 if self.humidity_high_since else 0.0
        )
        pm_high_minutes = (
            (now - self.pm25_high_since).total_seconds() / 60 if self.pm25_high_since else 0.0
        )
        new = evaluate(
            VentInput(
                window_open=self.c.window_open,
                open_minutes=self.open_minutes,
                room_temp=self.c.current_temperature,
                temp_at_open=self.temp_at_open,
                humidity=hum,
                humidity_high_minutes=high_minutes,
                humidity_limit=self.humidity_limit,
                humidity_hysteresis=HUMIDITY_HYSTERESIS,
                min_temp=self.min_temp,
                max_drop=self.max_drop,
                duration=self.duration,
                dries=self.dries,
                co2=self.c.current_co2,
                co2_limit=self._co2_limit(),
                pm25=self.c.current_pm25,
                min_minutes=self._min_minutes(),
                pm25_high_minutes=pm_high_minutes,
                high_delay_minutes=HIGH_DELAY_MINUTES,
                done_reported=self._done_for is not None and self._done_for == self.window_open_since,
                humid_target=self.humid_target,
            )
        )
        changed = new != self.state
        self.state = new
        if new == VENT_DONE:
            # Merken, für welche Öffnung „du kannst schließen" schon raus ist – danach
            # nicht mehr zum Schließen mahnen (Widerspruch, Issue-Fall Gästezimmer).
            self._done_for = self.window_open_since
        if new == VENT_PLEASE_OPEN and changed:
            self.reason = self._current_reason()
        self._check_window_away()
        if self.c.night_airing:
            self._night_update(now, changed)
        elif self.c.window_virtual and new in (VENT_PLEASE_CLOSE, VENT_DONE):
            pass  # nur geschätzt offen: nicht zum Schließen auffordern
        elif new in MESSAGES and self._activity_quiet(new, changed):
            pass  # Lüften gewollt (Sport, Dunstabzug): nicht zum Schließen mahnen
        elif new in MESSAGES:
            if new == VENT_PLEASE_CLOSE and self.phase in ("planned", "learned", "long"):
                # Geplantes, gewohntes oder langes Lüften: nicht alle paar Minuten mahnen.
                self._check_long_airing()
                if changed:
                    self._clear_phone_notification()
            else:
                self._maybe_send(new, changed)
        elif changed and new in (VENT_OK, VENT_AIRING):
            self._clear_phone_notification()
        if changed:
            self.live.update(new)
        # Wechselt die Lüft-Phase (kurz → Dauerlüftung), muss die Karte neu zeichnen,
        # auch wenn sich am Lüft-Zustand selbst nichts ändert.
        phase = self.phase
        if phase != self._last_phase:
            self._last_phase = phase
            self.c.notify_listeners()

        shown = self.shown_state
        if shown != self._last_shown:
            self._last_shown = shown
            self.c.fire_event("ventilation", {"state": shown, "reason": self.reason if shown == VENT_PLEASE_OPEN else None})
            self.c.notify_listeners()
        elif changed:
            self.c.notify_listeners()

    def _activity_quiet(self, new: str, changed: bool) -> bool:
        """Läuft ein „Lüften gewollt“-Gerät, keine Schließ-/Kälte-Hinweise – außer im Kälte-Notfall."""
        if new not in (VENT_PLEASE_CLOSE, VENT_TOO_COLD, VENT_DONE) or not self.window_open_since:
            return False
        name = self.activity()
        if not name:
            self._activity_logged = None
            return False
        if new == VENT_TOO_COLD:
            hub = self.c.hub
            alarm = float((hub.opt(CONF_NIGHT_ALARM) if hub else None) or NIGHT_ALARM_TEMP)
            temp = self.c.current_temperature
            if temp is not None and temp < alarm:
                return False  # Notfall: trotzdem warnen
        if getattr(self, "_activity_logged", None) != self.window_open_since:
            self._activity_logged = self.window_open_since
            self.log_airing(tr("Lüften gewollt: {name} aktiv", name=name), tr("keine Hinweise zum Schließen, solange es läuft"))
        if changed:
            self._clear_phone_notification()
        return True

    def _check_long_airing(self) -> None:
        """Beim langen Lüften einmal informieren – und optional spät noch einmal leise."""
        hub = self.c.hub
        since = self.window_open_since
        if hub is None or not self.enabled or since is None:
            return
        if self._long_notice_for != since:
            self._long_notice_for = since
            self.log_airing(
                tr("Langes Lüften: {m} min offen", m=f"{self.open_minutes:.0f}"),
                tr("Erinnerungen pausiert, bis das Fenster zu ist"),
            )
            hub.notify(
                KIND_WINDOW_AWAY,
                tr("🪟 {room}: Fenster bleibt offen", room=self.c.name),
                tr(
                    "Seit {m} min offen – ich erinnere nicht mehr. Heizung bleibt aus, bis das Fenster zu ist.",
                    m=f"{self.open_minutes:.0f}",
                ),
                data={"tag": f"{self._tag()}_long", "group": "raumklima", "push": {"interruption-level": "passive"}},
                speak=False,
                room=self.c,
            )
            return
        limit = self.long_airing_remind
        if limit > 0 and self.open_minutes >= limit and self._late_notice_for != since:
            self._late_notice_for = since
            hub.notify(
                KIND_WINDOW_AWAY,
                tr("🪟 {room}: immer noch offen", room=self.c.name),
                tr("Seit {m} min – nur ein leiser Hinweis, ich mahne nicht weiter.", m=f"{self.open_minutes:.0f}"),
                data={"tag": f"{self._tag()}_long", "group": "raumklima", "push": {"interruption-level": "passive"}},
                speak=False,
                room=self.c,
            )

    # ------------------------------------------------------------ Lüft-Erfolg (#131)
    def _cancel_effect_check(self) -> None:
        if self._effect_unsub is not None:
            self._effect_unsub()
            self._effect_unsub = None

    def _schedule_effect_check(self, minutes: float | None = None) -> None:
        """Beim Schließen die Feuchte merken und in 30 min nachsehen, was das Lüften gebracht hat."""
        self._cancel_effect_check()
        if self._air_open is None or self._air_open[0] is None:
            return
        self._air_close = (self.abs_humidity, self.humidity)
        self._air_minutes = minutes
        self._effect_at = dt_util.utcnow() + timedelta(minutes=AIRING_EFFECT_MINUTES)
        self._effect_unsub = async_call_later(self.hass, AIRING_EFFECT_MINUTES * 60, self._check_effect)

    @callback
    def _check_effect(self, _now: Any = None) -> None:
        self._effect_unsub = None
        before, rh_before = self._air_open or (None, None)
        at_close = (self._air_close or (None, None))[0]
        after, rh_after = self.abs_humidity, self.humidity
        verdict = airing_effect(before, at_close, after)
        self._air_open = self._air_close = None
        if verdict is None or before is None or after is None:
            return
        self.last_effect = {
            "verdict": verdict,
            "before": round(before, 1),
            "at_close": round(at_close, 1) if at_close is not None else None,
            "after": round(after, 1),
            "rh_before": round(rh_before) if rh_before is not None else None,
            "rh_after": round(rh_after) if rh_after is not None else None,
            "outdoor": round(self.outdoor_abs_humidity, 1) if self.outdoor_abs_humidity is not None else None,
            "at": dt_util.utcnow().isoformat(),
        }
        values = tr(
            "Vorher {a} g/m³ Wasser in der Luft ({ra} %), 30 min nach dem Schließen {b} g/m³ ({rb} %).",
            a=dec(before), b=dec(after),
            ra=f"{rh_before:.0f}" if rh_before is not None else "–",
            rb=f"{rh_after:.0f}" if rh_after is not None else "–",
        )
        if verdict == "good":
            msg = tr("Lüften hat {d} g/m³ Wasser aus der Luft geholt", d=dec(before - after))
            why = values
            if rh_before is not None and rh_after is not None and rh_after >= rh_before:
                why += " " + tr(
                    "Die relative Feuchte ist trotzdem gleich oder höher, weil der Raum kühler ist – "
                    "es ist aber weniger Wasser in der Luft."
                )
        elif verdict == "short":
            msg = tr("Lüften hat nur kurz gewirkt")
            why = values + " " + tr(
                "Die Feuchte kam aus Wänden, Möbeln oder Wäsche schnell nach. Besser zwei- bis dreimal "
                "kurz lüften als einmal lang."
            )
        else:
            msg = tr("Lüften hat kaum Wasser aus der Luft geholt")
            why = values + " " + tr("Die Außenluft war fast so feucht wie die Raumluft.")
        self.log_airing(msg, why)
        hub = getattr(self.c, "hub", None)
        if hub is not None and getattr(hub, "insights", None) is not None:
            hub.insights.add_airing_effect(self.c.entry.entry_id, before - after, getattr(self, "_air_minutes", None), verdict)
            self._stats_at = None
        self.c.notify_listeners()

    @property
    def airing_stats(self) -> dict[str, Any] | None:
        """Lüft-Statistik der letzten 30 Tage, alle 10 min neu gerechnet."""
        now = dt_util.utcnow()
        at = getattr(self, "_stats_at", None)
        if at is None or now - at > timedelta(minutes=10):
            hub = getattr(self.c, "hub", None)
            ins = getattr(hub, "insights", None) if hub is not None else None
            try:
                self._stats = ins.airing_stats(self.c.entry.entry_id) if ins is not None else None
            except Exception:  # noqa: BLE001 – Statistik ist nur Anzeige
                self._stats = None
            self._stats_at = now
        return getattr(self, "_stats", None)

    def log_airing(self, msg: str, why: str) -> None:
        """Ins Entscheidungsprotokoll schreiben (Kategorie Fenster)."""
        self.c.log("window", msg, why)

    # ------------------------------------------------------------ Nachtlüften
    def _night_update(self, now: datetime, changed: bool) -> None:
        """Schlafen bei offenem Fenster: keine Lüft-Hinweise, nur Kälte-Notfall und Morgengruß."""
        if changed and self.state in (VENT_PLEASE_CLOSE, VENT_TOO_COLD):
            self._clear_phone_notification()
        hub = self.c.hub
        if not self.enabled or hub is None:
            return
        temp = self.c.current_temperature
        alarm = float(hub.opt(CONF_NIGHT_ALARM) or NIGHT_ALARM_TEMP)
        if temp is not None and temp < alarm and not self._night_alarm_sent:
            self._night_alarm_sent = True
            hub.notify(
                KIND_TOO_COLD,
                tr("🌙 {room}: sehr kalt", room=self.c.name),
                tr("Das Fenster ist offen und es sind nur noch {temp} °C. Vielleicht doch schließen?", temp=dec(temp)),
                data={"tag": f"{self._tag()}_night", "group": "raumklima", "push": {"interruption-level": "passive"}},
                speak=False,
                room=self.c,
            )
        if self.muted_until and now < self.muted_until:
            return
        if self.snooze_until and now < self.snooze_until:
            return
        since = self.c.night_since
        if since is None:
            return
        since_local = dt_util.as_local(since)
        morning = dt_util.as_utc(hub.morning_after(since_local))
        if now < morning and not hub.woke_after(since_local):
            return
        last = self._night_morning_sent
        if last and now - last < NIGHT_MORNING_REPEAT:
            return
        self._night_morning_sent = now
        self.hass.async_create_task(
            self._send(
                VENT_PLEASE_CLOSE,
                tr("☀️ {room}: Fenster noch offen", room=self.c.name),
                tr("Guten Morgen! Die Heizung wartet – sobald das Fenster zu ist, wird der Raum wieder warm."),
                speak=False,
            )
        )


    # ------------------------------------------------------------ Einstellen
    def set_value(self, key: str, value: float) -> None:
        setattr(self, key, float(value))
        self.c.save()
        self.update()
        self.c.notify_listeners()

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = enabled
        if enabled:
            self.muted_until = None
            self.snooze_until = None
        self.c.save()
        self.c.notify_listeners()

    @property
    def shown_state(self) -> str:
        """Was Karten, Sensor und Ereignisse zeigen: beim Schlafen mit offenem Fenster kein Lüft-Hinweis."""
        if self.c.night_airing and self.state != VENT_PLEASE_OPEN:
            return VENT_OK
        return self.state

    def attributes(self) -> dict[str, Any]:
        shown = self.shown_state
        return {
            "ventilation": shown,
            "ventilation_reason": self.reason if shown == VENT_PLEASE_OPEN else None,
            "co2": self.c.current_co2,
            "co2_limit": self._co2_limit() if self.c.co2_sensor else None,
            "notify_cap": self._cap(),
            "pm25": self.c.current_pm25,
            "pm25_limit": PM25_LIMIT if self.c.pm25_sensor else None,
            "humidity_limit": self.humidity_limit,
            # Nicht „min_temp“: das ist bei climate-Entitäten die kleinste einstellbare Temperatur
            # (vom Thermostat) – unter diesem Namen überschrieb die Lüften-Grenze sie (#28).
            "airing_min_temp": self.min_temp,
            "dew_point": self.dew_point,
            "abs_humidity": self.abs_humidity,
            "outdoor_temperature": self.outdoor_temp,
            "outdoor_humidity": self.outdoor_humidity,
            "outdoor_abs_humidity": self.outdoor_abs_humidity,
            "airing_dries": self.dries,
            "recommended_minutes": self.duration,
            "window_open_since": self.window_open_since.isoformat() if self.window_open_since else None,
            "airing_remaining_s": self.remaining_seconds,
            "mold_risk": self.mold_risk,
            "notifications": self.enabled,
            "airing_phase": self.phase,
            "airing_effect": self.last_effect,
            "airing_stats": self.airing_stats,
            "airing_check_at": self._effect_at.isoformat() if self._effect_unsub and self._effect_at else None,
            "airing_learned": self.c.airing_count(dt_util.now()) if self.learn_airing else None,
            "snoozed_until": self.snooze_until.isoformat() if self.snooze_until else None,
            "muted_until": self.muted_until.isoformat() if self.muted_until else None,
        }

    def diagnostics(self) -> dict[str, Any]:
        return {
            **self.attributes(),
            "room_type": self.room_type,
            "weather": self.weather,
            "notify_targets": self.notify_targets,
            "tts_targets": self.tts_targets,
            "quiet": [self.quiet_start, self.quiet_end],
            "humidity_high_since": self.humidity_high_since.isoformat() if self.humidity_high_since else None,
            "last_sent": {k: v.isoformat() for k, v in self._last_sent.items()},
            "humidity_sensor": self.c.config.get(CONF_HUMIDITY_SENSOR),
            "airing_effect": self.last_effect,
        }
