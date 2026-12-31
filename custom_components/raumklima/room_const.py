"""Gründe, Rangfolge und feste Werte des Raum-Reglers (gemeinsam für controller.py und seine Mixins)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

from .const import (
    CONF_AC_HEAT,
    CONF_AC_MIN_OFF,
    CONF_AC_MIN_ON,
    CONF_AIRING_ACTIVITY,
    CONF_AIRING_ACTIVITY_AFTER,
    CONF_AIRING_ACTIVITY_W,
    CONF_AIRING_MIN_MINUTES,
    CONF_AIRING_OCCUPIED_ONLY,
    CONF_AIRING_WINDOWS,
    CONF_BOOST_MINUTES,
    CONF_BOOST_TEMP,
    CONF_CALIBRATION_ENTITY,
    CONF_CALIBRATION_MODE,
    CONF_CO2_LIMIT,
    CONF_COMFORT_TEMP,
    CONF_COOL_SETPOINT,
    CONF_COOLING,
    CONF_DEHUMIDIFIER,
    CONF_DEHUMIDIFIER_DELAY,
    CONF_DEHUMIDIFIER_ENERGY,
    CONF_DEHUMIDIFIER_OFF,
    CONF_DEHUMIDIFIER_ON,
    CONF_DEHUMIDIFIER_POWER,
    CONF_EXT_HEAT,
    CONF_EXT_HEAT_AFTER,
    CONF_FAST_POLL,
    CONF_FLOOR_BAND,
    CONF_FLOOR_CYCLE_MIN,
    CONF_FLOOR_FLOW_MIN,
    CONF_FLOOR_HEATING,
    CONF_FLOOR_LEAD_MIN,
    CONF_FLOOR_MAX_TEMP,
    CONF_FLOOR_MIN_TEMP,
    CONF_FROST_TEMP,
    CONF_HEAT_SOURCES,
    CONF_HIDE_TRV_SENSOR,
    CONF_HOME,
    CONF_HYSTERESIS_K,
    CONF_KEEP_MODE,
    CONF_LEARN_AIRING,
    CONF_LIGHT_SIGNALS,
    CONF_LIGHTS,
    CONF_LONG_AIRING,
    CONF_LONG_AIRING_REMIND,
    CONF_MOLD_CAP,
    CONF_MOLD_MODE,
    CONF_NIGHT_AIRING,
    CONF_NOTIFY_CAP,
    CONF_OFF_METHOD,
    CONF_OFF_TEMP,
    CONF_OFFSET_STEADY,
    CONF_OVERRIDE_MINUTES,
    CONF_PARTY_HOURS,
    CONF_PARTY_MEMBER,
    CONF_PARTY_TEMP,
    CONF_PREHEAT_LEAD,
    CONF_PREHEAT_MODE,
    CONF_PREHEAT_NOT_BEFORE,
    CONF_PRESENCE,
    CONF_PRESENCE_DELAY,
    CONF_PRESENCE_KIND,
    CONF_PRESENCE_LEARN,
    CONF_PRESENCE_LIGHTS,
    CONF_PRESENCE_PIR,
    CONF_PRESENCE_RELEASE,
    CONF_PRESENCE_TARGET,
    CONF_QUIET_MODE,
    CONF_ROOM_ECO,
    CONF_ROOM_ECO_AFTER,
    CONF_ROOM_ECO_DROP,
    CONF_ROOM_PERSONS,
    CONF_ROOM_SENSORS,
    CONF_ROOM_TYPE,
    CONF_SCHEDULE_BUTTON,
    CONF_SCHEDULE_BY_PLAN,
    CONF_SCHEDULE_ENTITY,
    CONF_SCHEDULE_FALLBACK,
    CONF_SCHEDULE_FROM,
    CONF_SCHEDULES,
    CONF_SENSOR_OFFSET,
    CONF_SETBACK_LONG,
    CONF_SETBACK_SHORT,
    CONF_SHADING_MANUAL_MINUTES,
    CONF_SHADING_MIN_TEMP,
    CONF_SHADING_MODE,
    CONF_SHADING_NIGHT,
    CONF_SHADING_OUTDOOR_MIN,
    CONF_SHADING_POSITION,
    CONF_SOLAR,
    CONF_SOLAR_FACADE,
    CONF_TRV_INTERVAL,
    CONF_VALVE_CONTROL,
    CONF_VIRT_COARSE,
    CONF_VIRTUAL_WINDOW,
    CONF_WALL,
    CONF_WINDOW_BUTTON,
    CONF_WINDOW_CLOSE_DELAY,
    CONF_WINDOW_OPEN_DELAY,
    DEFAULT_LIGHT_SIGNALS,
    DEFAULTS,
)
from .msg import N_

STORAGE_VERSION = 1
VALVE_CARE = timedelta(minutes=3)

TRV_OUTAGE_SECONDS = 60  # kürzere Aussetzer gelten nicht als Ausfall
REASON_NORMAL = "normal"
REASON_MONITOR = "monitor"
REASON_MANUAL = "manual"
# Feuchtequelle: ab diesem Zuwachs (hPa) in 6 h gilt die Feuchte als „entsteht im Raum"
MESSAGE_MOISTURE_DRY = (
    N_("💧 {room}: Feuchte steigt – lüften statt heizen"),
    N_(
        "In {hours} h von {from} auf {to} %. Die kalte Außenluft enthält weniger Wasser, auch wenn "
        "ihre relative Feuchte höher ist: einmal kräftig stoßlüften bringt mehr als höher heizen."
    ),
)
MESSAGE_MOISTURE_DAMP = (
    N_("🧺 {room}: Feuchtequelle im Raum"),
    N_(
        "In {hours} h von {from} auf {to} %. Lüften hilft gerade nicht – die Außenluft ist "
        "feuchter. Wäsche, Duschen oder viele Personen im Raum?"
    ),
)
# Ab wie vielen Stunden kritischer Wandfeuchte (in 24 h) der Schutz anhebt
MOLD_MIN_HOURS = 2.0
# Deckel über dem Wunsch: tagsüber 2,5 K, nachts 1,5 K (dann lüftet niemand)
MOLD_CAP_DEFAULT = 1.5  # höchstens Wunsch + 1,5 K (bis 2.0.1b25: 2,5 K, #89)
MOLD_CAP_NIGHT = 0.5  # nachts höchstens + 0,5 K (bis 2.0.1b25: 1,5 K)
# Lüften schlägt Heizen (#89): trocknet die Außenluft deutlich (≥ 2 g/m³ trockener) und liegt die
# Feuchte unter dieser Grenze ohne Schimmelwarnung, heizt der Schimmelschutz nicht gegen die Feuchte.
MOLD_AIRING_MARGIN = 2.0
MOLD_AIRING_RH = 65.0
# Hängender Raumfühler (#94): Notbetrieb erst nach mind. 2 h ohne Meldung und 2,5 K Bewegung am TRV
FROZEN_MIN_MINUTES = 120.0
FROZEN_FALLBACK_DELTA = 2.5
MOISTURE_RISE = 1.2
MOISTURE_RH_RISE = 3  # und die relative Feuchte muss sichtbar steigen (Prozentpunkte)
MOISTURE_COOLDOWN = timedelta(hours=12)
REASON_SEASON = "season"
REASON_FROST = "frost"
REASON_VALVE_CARE = "valve_care"
REASON_SOLAR = "solar"
REASON_COOL = "cool"
REASON_EMPTY = "room_empty"
REASON_SCHEDULE = "schedule"
REASON_BOOST = "boost"
REASON_PARTY = "party"
REASON_GUEST = "guest"  # Besuch über den Gastzugang
REASON_SCHEDULE_PREHEAT = "schedule_preheat"
REASON_PRESENCE_PREHEAT = "presence_preheat"
REASON_SLEEP = "sleep"
REASON_MOLD = "mold"
REASON_SCHEDULE_FALLBACK = "schedule_fallback"
REASON_HOME_OFFICE = "home_office"
REASON_PRESENCE = "presence"
REASON_DEVICE_AUTO = "device_auto"
REASON_EXT_HEAT = "external_heat"  # Kamin/Holzofen heizt den Raum (#83)
# Schimmelschutz-Stufen (Raum-Einstellung)
MOLD_STRICT = "strict"
MOLD_WISH = "wish"
MOLD_OFF = "off"
# Zeitplan: Wert außerhalb der Fenster
SCHEDULE_FALLBACK_WISH = "wish"
SCHEDULE_FALLBACK_SHORT = "short"
SCHEDULE_FALLBACK_LONG = "long"
SCHEDULE_FALLBACK_FROST = "frost"
# Bei diesen Gründen greift der Schimmelschutz nicht ein (bewusste Aktion oder Heizung ohnehin aus)
PlanResult = tuple[bool, float, str] | None

# Rangfolge der Regelkette: die erste Regel mit Ergebnis gewinnt (siehe ``_plan_rules``).
# Danach gilt der Wunsch; der Schimmelschutz hebt jedes Ergebnis als Boden an (``_mold_floor``).
PLAN_RULES: tuple[str, ...] = (
    "_rule_monitor",
    "_rule_device_auto",
    "_rule_valve_care",
    "_rule_cool",
    "_rule_no_hub",
    "_rule_season",
    "_rule_boost",
    "_rule_external_heat",
    "_rule_party",
    "_rule_guest",
    "_rule_presence",
    "_rule_home_office",
    "_rule_away",
    "_rule_expire_manual",
    "_rule_schedule",
    "_rule_night",
    "_rule_preheat",
    "_rule_presence_preheat",
    "_rule_schedule_fallback",
    "_rule_empty_room",
    "_rule_solar",
)


# Lesbare Namen der Regeln für „Warum heizt der Raum (nicht)?“ (Reihenfolge = PLAN_RULES)
RULE_LABELS: dict[str, str] = {
    "_rule_monitor": N_("Nur Messen (kein Thermostat)"),
    "_rule_device_auto": N_("Gerät im Auto-Modus"),
    "_rule_valve_care": N_("Ventilpflege"),
    "_rule_no_hub": N_("Ohne Wohnung"),
    "_rule_season": N_("Heizsaison / Frostschutz"),
    "_rule_boost": N_("Boost"),
    "_rule_external_heat": N_("Fremdwärme (Kamin/Holzofen)"),
    "_rule_party": N_("Party-Modus"),
    "_rule_guest": N_("Besuch (Gastzugang)"),
    "_rule_presence": N_("Jemand im Raum (Präsenzmelder)"),
    "_rule_home_office": N_("Homeoffice"),
    "_rule_away": N_("Niemand zu Hause (Absenkung)"),
    "_rule_expire_manual": N_("Von Hand gestellt"),
    "_rule_schedule": N_("Zeitplan"),
    "_rule_night": N_("Ruhezeit (Schlafraum)"),
    "_rule_preheat": N_("Vorheizen für den Zeitplan"),
    "_rule_presence_preheat": N_("Vorwärmen nach gelernten Zeiten"),
    "_rule_schedule_fallback": N_("Außerhalb der Zeitfenster"),
    "_rule_empty_room": N_("Leerer Raum"),
    "_rule_solar": N_("Sonne erwartet"),
    "_rule_cool": N_("Kühlen"),
}


@dataclass
class _PlanContext:
    """Was alle Regeln eines Durchlaufs gemeinsam sehen."""

    now: datetime  # UTC
    local_now: datetime
    hub: Any
    manual_until: datetime | None = None

    @property
    def manual_active(self) -> bool:
        """Läuft gerade eine Handverstellung?"""
        return bool(self.manual_until and self.now < self.manual_until)


MOLD_EXEMPT = frozenset(
    {REASON_VALVE_CARE, REASON_FROST, REASON_SEASON, REASON_BOOST, REASON_MONITOR, REASON_MOLD, REASON_COOL, REASON_EXT_HEAT}
)
# Diese Einstellungen wirken sofort, ohne den Raum neu zu laden
LIVE_OPTIONS = frozenset(
    {
        CONF_PRESENCE_LEARN,
        CONF_PRESENCE_LIGHTS,
        CONF_PRESENCE_TARGET,
        CONF_PRESENCE_DELAY,
        CONF_PRESENCE_RELEASE,
        CONF_PRESENCE_PIR,
        CONF_COMFORT_TEMP,
        CONF_FROST_TEMP,
        CONF_SETBACK_SHORT,
        CONF_SETBACK_LONG,
        CONF_WINDOW_OPEN_DELAY,
        CONF_WINDOW_CLOSE_DELAY,
        CONF_NIGHT_AIRING,
        CONF_VIRTUAL_WINDOW,
        CONF_HOME,
        CONF_SOLAR,
        CONF_SOLAR_FACADE,
        CONF_FLOOR_HEATING,
        CONF_FLOOR_MAX_TEMP,
        CONF_FLOOR_MIN_TEMP,
        CONF_FLOOR_BAND,
        CONF_FLOOR_CYCLE_MIN,
        CONF_FLOOR_LEAD_MIN,
        CONF_FLOOR_FLOW_MIN,
        CONF_LIGHTS,
        CONF_LIGHT_SIGNALS,
        CONF_PRESENCE,
        CONF_PRESENCE_KIND,
        CONF_EXT_HEAT,
        CONF_EXT_HEAT_AFTER,
        CONF_SENSOR_OFFSET,
        CONF_OFF_TEMP,
        CONF_KEEP_MODE,
        CONF_OFFSET_STEADY,
        CONF_VIRT_COARSE,
        CONF_WINDOW_BUTTON,
        CONF_SCHEDULE_BUTTON,
        CONF_HIDE_TRV_SENSOR,
        CONF_OFF_METHOD,
        CONF_ROOM_ECO,
        CONF_ROOM_ECO_AFTER,
        CONF_ROOM_ECO_DROP,
        CONF_SCHEDULES,
        CONF_SCHEDULE_ENTITY,
        CONF_SCHEDULE_FROM,
        CONF_SCHEDULE_BY_PLAN,
        CONF_HYSTERESIS_K,
        CONF_BOOST_TEMP,
        CONF_BOOST_MINUTES,
        CONF_PARTY_MEMBER,
        CONF_PARTY_TEMP,
        CONF_PARTY_HOURS,
        CONF_OVERRIDE_MINUTES,
        CONF_AIRING_OCCUPIED_ONLY,
        CONF_FAST_POLL,
        CONF_LONG_AIRING,
        CONF_LONG_AIRING_REMIND,
        CONF_AIRING_WINDOWS,
        CONF_AIRING_ACTIVITY,
        CONF_AIRING_ACTIVITY_W,
        CONF_AIRING_ACTIVITY_AFTER,
        CONF_LEARN_AIRING,
        CONF_AIRING_MIN_MINUTES,
        CONF_TRV_INTERVAL,
        CONF_VALVE_CONTROL,
        CONF_CO2_LIMIT,
        CONF_NOTIFY_CAP,
        CONF_MOLD_CAP,
        CONF_MOLD_MODE,
        CONF_DEHUMIDIFIER,
        CONF_DEHUMIDIFIER_ON,
        CONF_DEHUMIDIFIER_OFF,
        CONF_DEHUMIDIFIER_DELAY,
        CONF_DEHUMIDIFIER_POWER,
        CONF_DEHUMIDIFIER_ENERGY,
        CONF_COOLING,
        CONF_COOL_SETPOINT,
        CONF_AC_MIN_ON,
        CONF_AC_MIN_OFF,
        CONF_AC_HEAT,
        CONF_PREHEAT_LEAD,
        CONF_PREHEAT_MODE,
        CONF_PREHEAT_NOT_BEFORE,
        CONF_QUIET_MODE,
        CONF_ROOM_PERSONS,
        CONF_WALL,
        CONF_SCHEDULE_FALLBACK,
        CONF_SHADING_MODE,
        CONF_SHADING_POSITION,
        CONF_SHADING_MIN_TEMP,
        CONF_SHADING_OUTDOOR_MIN,
        CONF_SHADING_NIGHT,
        CONF_SHADING_MANUAL_MINUTES,
    }
)

# Werte, die das Backend nicht in DEFAULTS führt, aber als „unverändert“ gelten.
# Ohne diese Liste würde z. B. „Schimmel-Deckel 2,5“ als Raum-Override gezählt.
IMPLICIT_DEFAULTS: dict[str, Any] = {
    CONF_SOLAR: False,
    CONF_SOLAR_FACADE: "",
    CONF_LIGHT_SIGNALS: list(DEFAULT_LIGHT_SIGNALS),
    CONF_MOLD_CAP: MOLD_CAP_DEFAULT,
    CONF_WALL: "auto",
    CONF_CO2_LIMIT: 1000,
    CONF_NOTIFY_CAP: 3,
    CONF_TRV_INTERVAL: 0,
    CONF_PRESENCE_KIND: "auto",
    CONF_ROOM_ECO: "auto",
    CONF_VIRTUAL_WINDOW: "auto",
    CONF_NIGHT_AIRING: "auto",
}

# Alle Raum-Einstellungen, die „Auf Standard zurücksetzen“ betreffen – auch die,
# die nicht in DEFAULTS stehen. CONF_HOME bleibt Struktur und wird nicht zurückgesetzt.
ROOM_RESET_KEYS = frozenset(DEFAULTS) | (LIVE_OPTIONS - {CONF_HOME})


# Sichere Werte für benannte Raum-Vorlagen (Phase 6.1).
ROOM_TEMPLATE_KEYS = (
    CONF_COMFORT_TEMP, CONF_SETBACK_SHORT, CONF_SETBACK_LONG,
    CONF_WINDOW_OPEN_DELAY, CONF_WINDOW_CLOSE_DELAY,
    CONF_PREHEAT_MODE, CONF_PREHEAT_LEAD, CONF_PREHEAT_NOT_BEFORE, CONF_QUIET_MODE,
    CONF_NIGHT_AIRING, CONF_VIRTUAL_WINDOW, CONF_SOLAR,
    CONF_MOLD_MODE, CONF_MOLD_CAP, CONF_DEHUMIDIFIER_ON, CONF_DEHUMIDIFIER_OFF, CONF_DEHUMIDIFIER_DELAY, CONF_WALL,
    CONF_COOLING, CONF_COOL_SETPOINT, CONF_AC_MIN_ON, CONF_AC_MIN_OFF, CONF_AC_HEAT,
    CONF_CO2_LIMIT, CONF_NOTIFY_CAP,
    CONF_PRESENCE_TARGET, CONF_PRESENCE_DELAY, CONF_PRESENCE_RELEASE, CONF_PRESENCE_PIR, CONF_PRESENCE_LEARN,
    CONF_ROOM_ECO, CONF_ROOM_ECO_AFTER, CONF_ROOM_ECO_DROP,
    CONF_LONG_AIRING, CONF_LONG_AIRING_REMIND, CONF_AIRING_MIN_MINUTES, CONF_AIRING_OCCUPIED_ONLY,
    CONF_FAST_POLL, CONF_TRV_INTERVAL, CONF_VALVE_CONTROL, CONF_SCHEDULE_FALLBACK,
    CONF_BOOST_TEMP, CONF_BOOST_MINUTES, CONF_OVERRIDE_MINUTES,
    CONF_PARTY_MEMBER, CONF_PARTY_TEMP, CONF_PARTY_HOURS,
    CONF_SHADING_MODE, CONF_SHADING_POSITION, CONF_SHADING_MIN_TEMP,
    CONF_SHADING_OUTDOOR_MIN, CONF_SHADING_NIGHT, CONF_SHADING_MANUAL_MINUTES,
    CONF_FLOOR_HEATING, CONF_FLOOR_MAX_TEMP, CONF_FLOOR_MIN_TEMP, CONF_FLOOR_BAND,
    CONF_FLOOR_CYCLE_MIN, CONF_FLOOR_LEAD_MIN, CONF_FLOOR_FLOW_MIN,
)


def _reset_value(key: str) -> Any:
    """Standardwert einer Raum-Einstellung – auch für Schlüssel außerhalb von DEFAULTS."""
    if key in DEFAULTS:
        return DEFAULTS[key]
    if key in IMPLICIT_DEFAULTS:
        value = IMPLICIT_DEFAULTS[key]
        return list(value) if isinstance(value, list) else value
    if key in {
        CONF_SCHEDULES, CONF_PRESENCE, CONF_LIGHTS, CONF_HEAT_SOURCES,
        CONF_ROOM_PERSONS, CONF_AIRING_WINDOWS, CONF_PRESENCE_LIGHTS, CONF_AIRING_ACTIVITY,
    }:
        return []
    return None


# Bleiben beim Zurücksetzen stehen (#102): Raumtyp und Kalibrierart gehören zur Einrichtung
# (welcher Raum, welches Gerät), nicht zu den Feineinstellungen. Weitere Raumfühler (#137) ebenso.
RESET_KEEP = frozenset({CONF_ROOM_TYPE, CONF_CALIBRATION_MODE, CONF_CALIBRATION_ENTITY, CONF_ROOM_SENSORS})


def reset_room_options(options: dict[str, Any], data: dict[str, Any] | None = None) -> dict[str, Any]:
    """Einstellungen auf Standard setzen, ohne Struktur (Namen, Geräte, Sensoren) anzutasten.

    Raumtyp und Kalibrierart bleiben; Komfort und Absenkungen bekommen die Standards des Raumtyps
    (ein Bad behält also seine 24 °C statt der 18 °C eines Wohnraums).
    """
    from .plan_const import setback_defaults
    from .ventilation import COMFORT_BY_ROOM, DEFAULT_ROOM_TYPE

    out = dict(options)
    for key in ROOM_RESET_KEYS - RESET_KEEP:
        out.pop(key, None)
    for key in ROOM_RESET_KEYS - RESET_KEEP:
        out[key] = _reset_value(key)
    room_type = out.get(CONF_ROOM_TYPE) or (data or {}).get(CONF_ROOM_TYPE) or DEFAULT_ROOM_TYPE
    short, long_ = setback_defaults(room_type)
    out[CONF_SETBACK_SHORT] = short
    out[CONF_SETBACK_LONG] = long_
    out[CONF_COMFORT_TEMP] = COMFORT_BY_ROOM.get(room_type, 20.0)
    return out
