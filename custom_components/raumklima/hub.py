"""Zentrale „Allgemein“: Empfänger, Anwesenheit, Heizsaison – gilt für alle Räume.

Aufgeteilt in hub_presence (Anwesenheit), hub_sleep (Schlafenszeiten),
hub_season (Heizsaison) und hub_notify (Benachrichtigungen).
"""

from __future__ import annotations

from collections import deque
from collections.abc import Callable
from datetime import date, datetime, time, timedelta
import logging
from typing import TYPE_CHECKING, Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import (
    async_track_state_change_event,
    async_track_time_change,
    async_track_time_interval,
)
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    CONF_AC_COP,
    CONF_BUILDING,
    CONF_CALENDAR,
    CONF_DEBUG_LOG,
    CONF_ELECTRIC_PRICE,
    CONF_ENERGY_CHEAP_PRICE,
    CONF_ENERGY_EXTRA_FEE,
    CONF_ENERGY_FACTOR,
    CONF_ENERGY_METER,
    CONF_ENERGY_OIL_FACTOR,
    CONF_ENERGY_OIL_PRICE,
    CONF_ENERGY_PREHEAT_CHEAP,
    CONF_ENERGY_PRICE,
    CONF_ENERGY_PRICE_BASIS,
    CONF_ENERGY_SOURCE,
    CONF_ENERGY_TARIFF,
    CONF_ENERGY_TARIFF_DYNAMIC,
    CONF_ENERGY_TARIFF_FALLBACKS,
    CONF_ENERGY_VAT,
    CONF_FROST_FLOOR,
    CONF_GAS_PRICE,
    CONF_HOME_OFFICE_CHECK,
    CONF_HOME_OFFICE_ENTITY,
    CONF_HOME_OFFICE_FROM,
    CONF_HOME_OFFICE_ROOMS,
    CONF_HOME_OFFICE_TO,
    CONF_NIGHT_ENTITY,
    CONF_PLAN_SELECTOR,
    CONF_RESIDENTS,
    CONF_SCHOOL_CALENDAR,
    CONF_ZONE,
    DOMAIN,
    HEAT_DEMAND_MIN,
    HEAT_FLOW_BASE,
    HEAT_FLOW_MAX,
    HEAT_FLOW_PER_K,
    HUB_DEFAULTS,
    HUB_UNIQUE_ID,
)
from .decision_log import (
    CAT_MANUAL,
    CAT_SETTINGS,
    SECRET_KEYS,
    DecisionLog,
)
from .energy_calc import tariff_to_kwh
from .hub_notify import NotifyMixin
from .hub_presence import PresenceMixin
from .hub_season import SeasonMixin
from .hub_sleep import SleepMixin
from .hub_storm import StormMixin
from .hub_visit import VisitMixin
from .insights import Insights
from .msg import tr
from .planning import (
    BUILDING_FRSI,
    CAL_HOME,
    STAGE_HOME,
    STAGE_PREHEAT,
    ForecastHour,
    SeasonState,
    TrackerFilter,
)
from .presence_profile import PresenceProfile
from .repairs import clear_repairs, sync_repairs
from .reports import PdfReports
from .shared import domain_data, iso, parse_dt
from .sleep import SignalTracker, SleepLearner

if TYPE_CHECKING:
    from .controller import RaumklimaController

_LOGGER = logging.getLogger(__name__)
STORAGE_VERSION = 1
PRESENCE_INTERVAL = timedelta(seconds=60)
SAMPLE_INTERVAL = timedelta(minutes=10)
FORECAST_INTERVAL = timedelta(minutes=30)
REPAIRS_INTERVAL = timedelta(minutes=5)  # Reparatur-Meldungen abgleichen


def _short(value: Any) -> str:
    text = str(value)
    return text if len(text) <= 40 else text[:37] + "…"


# Optionsnamen, die im Protokoll lesbar stehen sollen (Schlüssel bleiben unverändert)
OPTION_LABELS: dict[str, str] = {
    "comfort_temperature": "Wunschtemperatur",
    "frost_temperature": "Frostschutz",
    "setback_short": "Absenkung kurz",
    "setback_long": "Absenkung lang",
    "room_eco": "Leeren Raum absenken",
    "room_eco_after": "Absenken nach Minuten",
    "room_eco_drop": "Absenkung um",
    "presence_sensors": "Präsenzmelder",
    "presence_kind": "Melder-Art",
    "window_open_delay": "Fenster offen ab Sekunden",
    "boost_minutes": "Boost-Dauer",
    "override_minutes": "Handbetrieb gilt Minuten",
    "target_via": "Sollwert schreiben über",
    "valve_sensor": "Ventilsensor",
    "temperature_sensor": "Temperaturfühler",
    "humidity_sensor": "Feuchtefühler",
    "room_sensors": "Weitere Raumfühler",
    "co2_sensor": "CO₂-Fühler",
    "trv": "Thermostat",
    "extra_trvs": "Zusatz-Thermostate",
    "windows": "Fensterkontakte",
    "schedules": "Zeitplan",
    "schedule_button": "Uhr-Symbol in den Karten",
    "schedule_users": "Zeitpläne dürfen alle Benutzer ändern",
    "room_type": "Raumtyp",
    "debug_log": "Debug-Protokoll",
}


def _change_text(key: str, old: Any, new: Any) -> str:
    """Eine Zeile für das Protokoll – Geheimnisse (Passwort) nie im Klartext."""
    if key in SECRET_KEYS:
        if not new:
            return f"{tr(OPTION_LABELS.get(key, key))}: {tr('entfernt')}"
        return f"{tr(OPTION_LABELS.get(key, key))}: {tr('gesetzt') if not old else tr('geändert')}"
    if key == "room_sensors":  # Liste mit Zuordnung und Korrektur: im Protokoll nur die Fühler mit Korrektur (#137)
        items = ", ".join(f"{z.get('entity')} ({float(z.get('offset') or 0):+.1f} K)" for z in new or [])
        return f"{tr(OPTION_LABELS[key])}: {items or tr('entfernt')}"
    return f"{tr(OPTION_LABELS.get(key, key))}: {_short(old)} → {_short(new)}"


def dashboard_slug(name: str) -> str:
    """Standard-Dashboardpfad einer Wohnung: „heizung-<name>", „Allgemein" → „heizung"."""
    slug = "".join(
        c if c.isalnum() else "-"
        for c in (name or "").lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    ).strip("-")
    return f"heizung-{slug}" if slug and slug != "allgemein" else "heizung"


def _clock(value: Any, fallback: int) -> time:
    """„HH:MM“ aus den Optionen lesen; Unsinn → Standardstunde."""
    text = str(value or "").strip()
    hour, _sep, minute = text.partition(":")
    try:
        return time(int(hour), int(minute or 0))
    except (TypeError, ValueError):
        return time(fallback, 0)


class RaumklimaHub(PresenceMixin, VisitMixin, SleepMixin, SeasonMixin, StormMixin, NotifyMixin):
    """Einstellungen und Zustände, die für die ganze Wohnung gelten."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.config: dict[str, Any] = {}
        self.load_config()
        self.is_default = entry.unique_id in (None, HUB_UNIQUE_ID)
        self.store_suffix = "" if self.is_default else f"_{entry.entry_id}"
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, f"{DOMAIN}.hub{self.store_suffix}")
        self._listeners: list[Callable[[], None]] = []
        self._unsubs: list[Callable[[], None]] = []
        # Anwesenheit
        self.vacation = False
        self.guests = False
        self._init_visits()  # Besuche über den Gastzugang
        self.home_office = False  # Schalter „Homeoffice“: Wunsch statt Zeitplan im Fenster
        self.home_office_skip = False  # #130: Kalender-Homeoffice für den laufenden Termin abgeschaltet
        self.last_present: datetime | None = None
        self.stage = STAGE_HOME
        self.persons: dict[str, dict[str, Any]] = {}
        self.sensed: list[str] = []  # Räume, in denen ein Präsenzmelder jemanden sieht
        self._filters: dict[str, TrackerFilter] = {}
        self._seen: dict[str, datetime] = {}
        self._history: dict[str, deque[tuple[datetime, float]]] = {}
        self._was_present: bool | None = None
        self._work_since: dict[str, Any] = {}
        self._work_bypass = False
        self._blind_logged: datetime | None = None
        # Kurz nach dem Start melden die Handys noch nicht – dann nicht „keine Ortung“ rufen
        self._presence_since: datetime | None = None
        self._preheat_until: datetime | None = None
        self._preheat_by: str | None = None
        self._preheat_reason: str | None = None
        self.calendar_mode: str | None = None  # laufender Termin: away / home
        self.calendar_summary: str | None = None
        self.calendar_source: str | None = None  # Kalender-Entität, die den Termin liefert
        # Kalender sagt „jemand ist zu Hause“: nach einer Weile ohne Anwesenheit prüfen,
        # ob wirklich niemand da ist (nicht dauerhaft speichern – nach dem Start neu prüfen).
        self._cal_home_away_since: datetime | None = None
        self._cal_home_expired = False
        self.school_holiday: str | None = None  # laufender Schulferien-Termin
        self.school_holiday_dates: set[date] = set()  # Ferientage für Zeitplan-Vorlauf
        self._calendar_fetched = None  # letzter get_events-Abruf (datetime)
        self._calendar_fetch_pending = False
        self._calendar_last_events: list[dict[str, Any]] = []
        self._calendar_upcoming: list[dict[str, Any]] = []
        # Heizsaison
        self.season = SeasonState()
        self.decision = "heating"
        self.heat_today_until: datetime | None = None
        self.party_until: datetime | None = None  # Party-Modus der Wohnung (#118) – gilt in den Räumen, die mitmachen
        self.samples: list[tuple[datetime, float]] = []
        self.mean_past: float | None = None
        self.mean_forecast: float | None = None
        self.forecast_hourly: list[ForecastHour] = []
        self.insights = Insights(hass, self)
        self.pdf = PdfReports(hass, self)
        self.log = DecisionLog(hass, self.store_suffix)
        self._reject_logged: dict[str, datetime] = {}
        # Kurze Gesamtausfälle aller Thermostate (Verbindung, nicht Geräte)
        self._blips: dict[str, datetime] = {}
        self.connection_blips: deque[tuple[datetime, float]] = deque(maxlen=500)
        self._blip_logged: datetime | None = None
        # Schlafenszeiten
        self.sleep = SleepLearner()
        self.presence_profile = PresenceProfile()
        self.signals = SignalTracker()
        self._woke_night: str | None = None  # Nacht, in der Signale „aufgestanden“ gemeldet haben

    # ------------------------------------------------------------ Konfiguration
    def load_config(self) -> None:
        self.config = {**HUB_DEFAULTS, **self.entry.data, **self.entry.options}

    @property
    def home_office_active(self) -> bool:
        """Homeoffice läuft: Schalter an oder Kalendertermin, und gerade im Fenster.

        Aus dem Kalender gilt es nur, wenn jemand da ist — ein Termin allein reicht nicht
        (man kann im Büro sitzen und den Termin trotzdem im Kalender haben). Der Schalter
        dagegen wird bewusst gedrückt und gilt ohne Prüfung. Abschaltbar über
        ``home_office_check``.
        """
        from_calendar = self.calendar_mode == "home" and not self.home_office_skip
        manual = self.home_office or self.home_office_entity_on()
        if not (manual or from_calendar):
            return False
        if (
            from_calendar
            and not manual
            and self.opt(CONF_HOME_OFFICE_CHECK)
            and not self.someone_present()
        ):
            return False
        start = _clock(self.opt(CONF_HOME_OFFICE_FROM), 8)
        end = _clock(self.opt(CONF_HOME_OFFICE_TO), 17)
        if start is None or end is None:
            return True
        now = dt_util.now().time()
        if start <= end:
            return start <= now < end
        return now >= start or now < end  # Fenster über Mitternacht

    def entity_on(self, key: str) -> bool:
        """Externer HA-Schalter (``switch``, ``input_boolean``, ``binary_sensor``) an?"""
        entity = self.opt(key)
        state = self.hass.states.get(entity) if entity else None
        return bool(state and state.state == "on")

    def night_entity_on(self) -> bool:
        return self.entity_on(CONF_NIGHT_ENTITY)

    def home_office_entity_on(self) -> bool:
        return self.entity_on(CONF_HOME_OFFICE_ENTITY)

    @property
    def home_office_on(self) -> bool:
        """#130: Für den Schalter – von Hand an oder über den Kalender (ohne Zeitfenster-Prüfung)."""
        return (
            self.home_office
            or self.home_office_entity_on()
            or (self.calendar_mode == "home" and not self.home_office_skip)
        )

    def someone_present(self) -> bool:
        """Ist gerade jemand zu Hause? (Ortung, sonst Präsenzmelder)"""
        if not self.presence_configured:
            return True
        return any(p.get("present") for p in self.persons.values()) or bool(self.sensed)

    def home_office_applies(self, entry_id: str) -> bool:
        """Gilt Homeoffice für diesen Raum? (leere Auswahl = alle Räume)"""
        if not self.home_office_active:
            return False
        rooms = list(self.opt(CONF_HOME_OFFICE_ROOMS) or [])
        return not rooms or entry_id in rooms

    def opt(self, key: str) -> Any:
        return self.config.get(key, HUB_DEFAULTS.get(key))

    @property
    def residents(self) -> list[str]:
        return list(self.opt(CONF_RESIDENTS) or [])

    @property
    def zone(self) -> str | None:
        return self.opt(CONF_ZONE) or None

    @property
    def presence_configured(self) -> bool:
        return bool(self.residents and self.zone)

    @property
    def calendar_home(self) -> bool:
        """Kalender sagt „jemand ist zu Hause“ – und die Prüfung hat ihn nicht verworfen."""
        return self.calendar_mode == CAL_HOME and not self._cal_home_expired

    @property
    def frsi(self) -> float:
        return BUILDING_FRSI.get(self.opt(CONF_BUILDING), 0.70)

    @property
    def frost_floor(self) -> float:
        return float(self.opt(CONF_FROST_FLOOR))

    @property
    def weather(self) -> str | None:
        weather = self.opt("weather_entity")
        if weather:
            return weather
        for room in self.rooms.values():  # Rückfall: Wetter aus einem Raum
            if room.config.get("weather_entity"):
                return room.config["weather_entity"]
        return None

    @property
    def rooms(self) -> dict[str, RaumklimaController]:
        """Räume dieser Wohnung."""
        return {eid: r for eid, r in domain_data(self.hass)["rooms"].items() if r.hub is self}

    @property
    def name(self) -> str:
        return str(self.opt("name") or "") or ("Allgemein" if self.is_default else self.entry.title)

    @property
    def dashboard(self) -> str:
        if self.opt("dashboard"):
            return str(self.opt("dashboard")).strip("/")
        return dashboard_slug(self.name)

    # ------------------------------------------------------------ Lebenszyklus
    async def async_start(self) -> None:
        await self.log.async_load()
        stored = await self._store.async_load() or {}
        self._loaded = True
        self.vacation = bool(stored.get("vacation", False))
        self._storm_notified = stored.get("storm_notified") or None
        self.guests = bool(stored.get("guests", False))
        self._load_visits(stored.get("visits"))
        self.home_office = bool(stored.get("home_office", False))
        self.home_office_skip = bool(stored.get("home_office_skip", False))
        self.last_present = parse_dt(stored.get("last_present"))
        self._cal_home_away_since = parse_dt(stored.get("cal_home_away_since"))
        self._cal_home_expired = bool(stored.get("cal_home_expired", False))
        self.heat_today_until = parse_dt(stored.get("heat_today_until"))
        self.party_until = parse_dt(stored.get("party_until"))
        season = stored.get("season") or {}
        self.season = SeasonState(
            heating=season.get("heating"),
            mild_since=parse_dt(season.get("mild_since")),
            cold_since=parse_dt(season.get("cold_since")),
            cold_snap=bool(season.get("cold_snap", False)),
        )
        self.decision = stored.get("decision", self.decision)
        self.stage = stored.get("stage", self.stage)
        for when, temp in stored.get("samples", []):
            parsed = parse_dt(when)
            if parsed and temp is not None:
                self.samples.append((parsed, float(temp)))
        self.sleep.load(stored.get("sleep"))
        self.presence_profile.load(stored.get("presence_profile"))
        sig = stored.get("signals") or {}
        self.signals.asleep = bool(sig.get("asleep", False))
        self.signals.bed_at = parse_dt(sig.get("bed_at"))
        self._woke_night = sig.get("woke_night")
        self._migrate_kinds()
        self._subscribe()
        await self.insights.async_start()
        self._evaluate_presence(initial=True)
        self._sample_outdoor()
        self.hass.async_create_task(self._async_update_forecast())
        _LOGGER.info("Raumklima Allgemein gestartet (Anwesenheit %s)", "an" if self.presence_configured else "aus")

    def _subscribe(self) -> None:
        tracked: list[str] = []
        for person in self.residents:
            tracked.append(person)
            state = self.hass.states.get(person)
            if state:
                tracked += list(state.attributes.get("device_trackers") or [])
        if self.zone:
            tracked.append(self.zone)
        if self.opt(CONF_CALENDAR):
            tracked.append(self.opt(CONF_CALENDAR))
        for key in (CONF_NIGHT_ENTITY, CONF_HOME_OFFICE_ENTITY):
            if self.opt(key):
                tracked.append(self.opt(key))
        if tracked:
            self._unsubs.append(
                async_track_state_change_event(self.hass, tracked, self._on_tracker_change)
            )
        self._unsubs.append(
            async_track_time_interval(self.hass, self._on_presence_tick, PRESENCE_INTERVAL)
        )
        if self.sleep_signals:
            self._unsubs.append(
                async_track_state_change_event(self.hass, self.sleep_signals, self._on_signal_change)
            )
        if self.opt(CONF_PLAN_SELECTOR):
            # Plan-Umschalter (z. B. „Arbeitszeit“ / „Nicht-Arbeitszeit“): Räume neu planen
            self._unsubs.append(
                async_track_state_change_event(
                    self.hass, [self.opt(CONF_PLAN_SELECTOR)], lambda _e: self._changed()
                )
            )
        self._unsubs.append(
            async_track_time_interval(self.hass, self._on_sample_tick, SAMPLE_INTERVAL)
        )
        self._unsubs.append(
            async_track_time_interval(self.hass, self._on_forecast_tick, FORECAST_INTERVAL)
        )
        self._unsubs.append(
            async_track_time_interval(self.hass, self._on_repairs_tick, REPAIRS_INTERVAL)
        )
        # Sommerpflege: mittwochs 11:00 Ventile kurz bewegen
        self._unsubs.append(
            async_track_time_change(self.hass, self._on_valve_care, hour=11, minute=0, second=0)
        )

    def _unsubscribe(self) -> None:
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()

    def _migrate_kinds(self) -> None:
        """Neue Nachrichtenarten (Gesundheit, Bericht) bei bisherigen Push-Empfängern ergänzen."""
        if int(self.entry.options.get("kinds_version", 1)) >= 2:
            return
        recipients = {
            t: sorted(set(k or []) | {"health", "report"}) for t, k in (self.opt("recipients") or {}).items()
        }
        self.hass.config_entries.async_update_entry(
            self.entry, options={**self.entry.options, "recipients": recipients, "kinds_version": 2}
        )
        self.load_config()

    @callback
    def _on_repairs_tick(self, now=None) -> None:
        """Batterie-, Fühler- und Thermostatprobleme in die Reparaturen spiegeln."""
        sync_repairs(self.hass, self)

    @callback
    def notify_entities(self) -> None:
        """Nur die Entitäten der Zentrale aktualisieren."""
        self._changed(rooms=False)

    async def async_stop(self) -> None:
        clear_repairs(self.hass, self)
        await self.insights.async_stop()
        await self.log.async_save()
        self._unsubscribe()
        if getattr(self, "_loaded", False):
            await self._store.async_save(self._stored())

    async def async_options_updated(self) -> None:
        """Einstellungen geändert: neu laden, ohne die Räume neu zu starten."""
        old = dict(self.config)
        self.load_config()
        from . import debug_log

        debug_log.install(bool(self.config.get(CONF_DEBUG_LOG, True)))
        changed = sorted(k for k in set(old) | set(self.config) if old.get(k) != self.config.get(k))
        if changed:
            self.log.add(
                CAT_SETTINGS,
                tr("Einstellungen geändert"),
                ", ".join(_change_text(k, old.get(k), self.config.get(k)) for k in changed[:8]),
            )
        self._unsubscribe()
        self._filters.clear()
        self._seen.clear()
        if CONF_CALENDAR in changed or CONF_SCHOOL_CALENDAR in changed:
            self._calendar_fetched = None
        self._subscribe()
        self._evaluate_presence()
        self._evaluate_season()
        self._changed()

    def _stored(self) -> dict[str, Any]:
        cutoff = dt_util.utcnow() - timedelta(hours=72)
        return {
            "vacation": self.vacation,
            "guests": self.guests,
            "visits": self._dump_visits(),
            "home_office": self.home_office,
            "home_office_skip": self.home_office_skip,
            "storm_notified": getattr(self, "_storm_notified", None),
            "last_present": iso(self.last_present),
            "cal_home_away_since": iso(getattr(self, "_cal_home_away_since", None)),
            "cal_home_expired": bool(getattr(self, "_cal_home_expired", False)),
            "heat_today_until": iso(self.heat_today_until),
            "party_until": iso(self.party_until),
            "stage": self.stage,
            "decision": self.decision,
            "season": {
                "heating": self.season.heating,
                "mild_since": iso(self.season.mild_since),
                "cold_since": iso(self.season.cold_since),
                "cold_snap": self.season.cold_snap,
            },
            "samples": [[iso(w), t] for w, t in self.samples if w >= cutoff],
            "sleep": self.sleep.dump(),
            "presence_profile": self.presence_profile.dump(),
            "signals": {"asleep": self.signals.asleep, "bed_at": iso(self.signals.bed_at), "woke_night": self._woke_night},
        }

    def _save(self) -> None:
        if getattr(self, "_loaded", False):
            self._store.async_delay_save(self._stored, 10)

    # ------------------------------------------------------------ Listener
    @callback
    def async_add_listener(self, update: Callable[[], None]) -> Callable[[], None]:
        self._listeners.append(update)

        @callback
        def remove() -> None:
            self._listeners.remove(update)

        return remove

    @callback
    def party_active_until(self) -> datetime | None:
        """Läuft der Party-Modus der Wohnung noch?"""
        if self.party_until is not None and dt_util.utcnow() >= self.party_until:
            self.party_until = None
        return self.party_until

    def set_party(self, hours: float | None) -> None:
        """Party-Modus der Wohnung (#118): Räume mit „bei Party mitmachen“ nehmen ihre Party-Temperatur."""
        if not hours:
            if self.party_until is None:
                return
            self.party_until = None
            self.log.add(CAT_MANUAL, tr("Party-Modus beendet"))
        else:
            hours = max(1.0, min(24.0, float(hours)))
            self.party_until = dt_util.utcnow() + timedelta(hours=hours)
            self.log.add(CAT_MANUAL, tr("Party-Modus für {h} h", h=f"{hours:g}"), tr("gilt in den Räumen, die mitmachen"))
        self._save()
        self._changed()

    def _changed(self, rooms: bool = True) -> None:
        for update in list(self._listeners):
            update()
        if rooms:
            for room in list(self.rooms.values()):
                room.on_hub_change()

    # ------------------------------------------------------------ Anwesenheit


    # ------------------------------------------------------------ Schlafenszeiten






















    # ------------------------------------------------------------ Heizsaison















    # ------------------------------------------------------------ Benachrichtigen






    # ------------------------------------------------------------ Energie
    def plan_now(self) -> str | None:
        """Aktueller Wert des Plan-Umschalters (Issue #52) – None ohne Umschalter."""
        entity = self.opt(CONF_PLAN_SELECTOR)
        state = self.hass.states.get(entity) if entity else None
        if state is None or state.state in ("unknown", "unavailable", ""):
            return None
        return str(state.state)

    def plan_options(self) -> list[str]:
        """Mögliche Werte des Plan-Umschalters – für die Auswahl je Raum."""
        entity = self.opt(CONF_PLAN_SELECTOR)
        state = self.hass.states.get(entity) if entity else None
        if state is None:
            return []
        if entity.startswith("input_boolean."):
            return ["on", "off"]
        return [str(o) for o in (state.attributes.get("options") or [])]

    def tariff_entities(self) -> list[str]:
        """Preisquellen in Reihenfolge: Hauptquelle, dann die Reserven."""
        out: list[str] = []
        for eid in [self.opt(CONF_ENERGY_TARIFF), *(self.opt(CONF_ENERGY_TARIFF_FALLBACKS) or [])]:
            if eid and eid not in out:
                out.append(eid)
        return out

    def tariff_value(self, entity: str | None) -> float | None:
        """Preis einer Quelle in €/kWh brutto – oder None, wenn sie gerade nichts liefert."""
        state = self.hass.states.get(entity) if entity else None
        if state is None:
            return None
        try:
            value = float(state.state)
        except (TypeError, ValueError):
            return None
        if value <= 0:
            return None
        raw = self.opt(CONF_ENERGY_OIL_FACTOR) if self.energy_source() == "oil" else self.opt(CONF_ENERGY_FACTOR)
        factor = float(raw or 10.0)
        return tariff_to_kwh(
            value,
            state.attributes.get("unit_of_measurement"),
            factor,
            str(self.opt(CONF_ENERGY_PRICE_BASIS) or "gross"),
            float(self.opt(CONF_ENERGY_VAT) or 0),
            float(self.opt(CONF_ENERGY_EXTRA_FEE) or 0),
        ) or None

    def energy_price_now(self) -> float:
        """Aktuellen Arbeitspreis in €/kWh – gleiche Rechnung wie im Bericht.

        Erste Preisquelle, die einen Wert liefert; sonst der feste Preis (Öl: €/L umgerechnet).
        """
        for entity in self.tariff_entities():
            value = self.tariff_value(entity)
            if value is not None:
                return round(value, 4)
        if self.energy_source() == "oil":
            oil = float(self.opt(CONF_ENERGY_OIL_PRICE) or 0)
            factor = float(self.opt(CONF_ENERGY_OIL_FACTOR) or 10.0)
            return round(oil / factor, 4) if oil > 0 and factor > 0 else 0.0
        return float(self.opt(CONF_ENERGY_PRICE) or 0)

    def _price_source_name(self) -> str | None:
        """Name der Preisquelle, die gerade den Preis liefert (None = fester Preis)."""
        for entity in self.tariff_entities():
            if self.tariff_value(entity) is not None:
                state = self.hass.states.get(entity)
                return state.name if state is not None else entity
        return None

    def energy_cheap_now(self) -> bool:
        """Ist der Strom gerade günstig genug für Vorheizen?"""
        if not self.opt(CONF_ENERGY_PREHEAT_CHEAP):
            return False
        price = self.electric_price_now()
        cheap = float(self.opt(CONF_ENERGY_CHEAP_PRICE) or 0)
        return price > 0 and cheap > 0 and price <= cheap

    def energy_source(self) -> str:
        """Was der Zähler misst: gas / district / electric / heatpump („auto“ nach Geräteklasse)."""
        source = str(self.opt(CONF_ENERGY_SOURCE) or "auto")
        if source != "auto":
            return source
        meter = self.opt(CONF_ENERGY_METER)
        state = self.hass.states.get(meter) if meter else None
        if state is None:
            return "electric"
        if state.attributes.get("device_class") == "gas":
            return "gas"
        unit = str(state.attributes.get("unit_of_measurement") or "").strip().lower().replace("³", "3")
        if unit in ("l", "liter", "liters", "litre", "litres"):
            return "oil"
        return "electric"

    def electric_price_now(self) -> float:
        """Strompreis in €/kWh – bei Gas/Fernwärme ist der Tarif-Sensor *nicht* Strom.

        Früher wurde immer der Tarif-Sensor genommen: in Gas-Haushalten also der Gaspreis,
        und die Klimaanlage galt bei jedem COP über 1 als günstiger.
        """
        if self.energy_source() in ("gas", "district", "oil"):
            return float(self.opt(CONF_ELECTRIC_PRICE) or 0)
        return self.energy_price_now()

    def ac_heat_cheaper(self) -> bool:
        """Klimaanlage als Wärmepumpe günstiger als Gas? (COP, Gas- und Strompreis nötig)"""
        source = self.energy_source()
        if source in ("gas", "oil", "district"):
            fuel = self.energy_price_now()  # ein Preis für alles – kein doppelter Gaspreis mehr
        else:
            fuel = float(self.opt(CONF_GAS_PRICE) or 0)
        cop = float(self.opt(CONF_AC_COP) or 0)
        electric = self.electric_price_now()
        return fuel > 0 and cop > 0 and electric > 0 and (electric / cop) < fuel

    # ------------------------------------------------------------ Wärmeanforderung
    def heat_summary(self) -> dict[str, Any]:
        """Summe über alle Räume: braucht die Anlage Wärme, und welcher Vorlauf passt?"""
        rooms: list[dict[str, Any]] = []
        sum_deficit = 0.0
        for ctrl in self.rooms.values():
            if ctrl.monitor:
                continue
            cur = ctrl.room_temperature
            target = ctrl.effective_target
            on = bool(ctrl.hvac_on and not ctrl.paused and not ctrl.window_open and ctrl.peek_plan()[0])
            deficit = max(0.0, target - cur) if cur is not None else 0.0
            if not on or deficit < HEAT_DEMAND_MIN:
                continue
            sum_deficit += deficit
            rooms.append({
                "entry_id": ctrl.entry.entry_id,
                "name": ctrl.name,
                "current": round(cur, 1),
                "target": round(target, 1),
                "deficit": round(deficit, 1),
            })
        flow = HEAT_FLOW_BASE + sum_deficit * HEAT_FLOW_PER_K
        flow = round(max(HEAT_FLOW_BASE, min(HEAT_FLOW_MAX, flow)), 1)
        return {
            "active": bool(rooms),
            "rooms_heating": len(rooms),
            "rooms": rooms,
            "sum_deficit": round(sum_deficit, 1),
            "flow_target": flow if rooms else None,
            "base": HEAT_FLOW_BASE,
            "max": HEAT_FLOW_MAX,
        }

    # ------------------------------------------------------------ Anzeige
    def summary(self) -> dict[str, Any]:
        return {
            "stage": self.stage,
            "vacation": self.vacation,
            "guests": self.guests,
            "visit_until": iso(self.visit_until),
            "persons": self.persons,
            "sensed": self.sensed,
            "last_present": iso(self.last_present),
            "preheat_by": self._preheat_by if self.stage == STAGE_PREHEAT else None,
            "presence_configured": self.presence_configured,
            "presence_profile": self.presence_profile.summary(),
            "presence_tip": self.presence_profile.typical(),
            "calendar": self.calendar_debug() if self.opt(CONF_CALENDAR) else None,
            "school_holiday": self.school_holiday,
            "school_holiday_dates": sorted(d.isoformat() for d in self.school_holiday_dates),
            "school_calendar": self.opt(CONF_SCHOOL_CALENDAR),
            "school_shift_minutes": self.school_shift_minutes,
            "decision": self.decision,
            "heating_allowed": self.heating_allowed,
            "in_season": self.in_season,
            "mean_past": self.mean_past,
            "mean_forecast": self.mean_forecast,
            "mean_combined": self.mean_combined,
            "heat_today_until": iso(self.heat_today_until),
            "party_until": iso(self.party_active_until()),
            "party_rooms": sorted(
                r.entry.entry_id for r in self.rooms.values() if r.config.get("party_member")
            ),
            "outdoor_temperature": self.outdoor_temp(),
            "frsi": self.frsi,
            "issues": self.insights.all_issues(),
            "sleep": self.sleep_summary(),
            "heat": self.heat_summary(),
            "plan": {"now": self.plan_now(), "options": self.plan_options()},
            "energy": {
                "price": self.energy_price_now(),
                "source_name": self._price_source_name(),
                "cheap": self.energy_cheap_now(),
                "dynamic": bool(self.opt(CONF_ENERGY_TARIFF_DYNAMIC)),
                "preheat_cheap": bool(self.opt(CONF_ENERGY_PREHEAT_CHEAP)),
                "ac_heat_cheaper": self.ac_heat_cheaper(),
            },
        }


    def diagnostics(self) -> dict[str, Any]:
        return {
            "config": self.config,
            **self.summary(),
            "season_state": {
                "heating": self.season.heating,
                "mild_since": iso(self.season.mild_since),
                "cold_since": iso(self.season.cold_since),
                "cold_snap": self.season.cold_snap,
            },
            "samples": len(self.samples),
            "decision_log": self.log.query(limit=300),
            # Ortungsfilter ohne Koordinaten: nur Entfernung zum Zuhause, Zeit und Genauigkeit –
            # die Diagnose wird geteilt und darf nicht verraten, wo jemand wohnt.
            "filters": {
                t: {
                    "accepted": {
                        "km_from_home": self._km_from_home(f.accepted.lat, f.accepted.lon),
                        "when": iso(f.accepted.when),
                        "accuracy_m": round(f.accepted.accuracy) if f.accepted.accuracy else None,
                    } if f.accepted else None,
                    "pending": bool(f.pending),
                }
                for t, f in self._filters.items()
            },
        }
