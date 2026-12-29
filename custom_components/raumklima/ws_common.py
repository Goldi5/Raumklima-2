"""Gemeinsames der Karten-Schnittstelle: Prüfregeln für Änderungen, Hilfsfunktionen."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import Any

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
import homeassistant.helpers.config_validation as cv
import voluptuous as vol

from .const import (
    BOOST_SOURCE_MODES,
    BUILDING_TYPES,
    CALIBRATION_MODES_ALL,
    CO2_LIMIT_OPTIONS,
    CONF_AC_COP,
    CONF_AC_HEAT,
    CONF_AC_MIN_OFF,
    CONF_AC_MIN_ON,
    CONF_AIRING_ACTIVITY,
    CONF_AIRING_ACTIVITY_AFTER,
    CONF_AIRING_ACTIVITY_W,
    CONF_AIRING_MIN_MINUTES,
    CONF_AIRING_OCCUPIED_ONLY,
    CONF_AIRING_WINDOWS,
    CONF_AWAY_DELAY,
    CONF_BOOST_MINUTES,
    CONF_BOOST_SOURCES,
    CONF_BOOST_TEMP,
    CONF_BUILDING,
    CONF_CALENDAR,
    CONF_CALENDAR_AWAY,
    CONF_CALENDAR_HOME,
    CONF_CALIBRATION_MODE,
    CONF_CO2_LIMIT,
    CONF_COLD_SNAP_TEMP,
    CONF_COMFORT_TEMP,
    CONF_COOL_SETPOINT,
    CONF_COOLING,
    CONF_DEBUG_LOG,
    CONF_DEHUMIDIFIER,
    CONF_DEHUMIDIFIER_DELAY,
    CONF_DEHUMIDIFIER_ENERGY,
    CONF_DEHUMIDIFIER_OFF,
    CONF_DEHUMIDIFIER_ON,
    CONF_DEHUMIDIFIER_POWER,
    CONF_ELECTRIC_PRICE,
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
    CONF_FROST_FLOOR,
    CONF_FROST_NIGHT,
    CONF_FROST_TEMP,
    CONF_GAS_PRICE,
    CONF_GUESTS_ROOMS,
    CONF_HEAT_SOURCES,
    CONF_HEATING_LIMIT,
    CONF_HIDE_TRV_SENSOR,
    CONF_HOME,
    CONF_HOME_OFFICE_CHECK,
    CONF_HOME_OFFICE_CHECK_KM,
    CONF_HOME_OFFICE_CHECK_MINUTES,
    CONF_HOME_OFFICE_ENTITY,
    CONF_HOME_OFFICE_FROM,
    CONF_HOME_OFFICE_ROOMS,
    CONF_HOME_OFFICE_TO,
    CONF_HOME_SENSORS,
    CONF_HYSTERESIS_K,
    CONF_KEEP_MODE,
    CONF_LATITUDE,
    CONF_LEARN_AIRING,
    CONF_LEARN_SHIFT,
    CONF_LIGHT_SIGNALS,
    CONF_LIGHTS,
    CONF_LONG_AIRING,
    CONF_LONG_AIRING_REMIND,
    CONF_LONG_AWAY_HOURS,
    CONF_LONGITUDE,
    CONF_LOOK_DARK,
    CONF_MOLD_CAP,
    CONF_MOLD_MODE,
    CONF_NIGHT_AIRING,
    CONF_NIGHT_ALARM,
    CONF_NIGHT_END,
    CONF_NIGHT_ENTITY,
    CONF_NIGHT_LEVEL,
    CONF_NIGHT_START,
    CONF_NOTIFY_CAP,
    CONF_NOTIFY_PRESENT_ONLY,
    CONF_OFF_METHOD,
    CONF_OFF_TEMP,
    CONF_OFFSET_STEADY,
    CONF_ON_PRESET,
    CONF_OVERRIDE_MINUTES,
    CONF_PARTY_HOURS,
    CONF_PARTY_MEMBER,
    CONF_PARTY_TEMP,
    CONF_PLAN_SELECTOR,
    CONF_PREHEAT_ETA_KM,
    CONF_PREHEAT_KM,
    CONF_PREHEAT_LEAD,
    CONF_PREHEAT_MODE,
    CONF_PREHEAT_NOT_BEFORE,
    CONF_PRESENCE,
    CONF_PRESENCE_DELAY,
    CONF_PRESENCE_KIND,
    CONF_PRESENCE_LEARN,
    CONF_PRESENCE_LIGHTS,
    CONF_PRESENCE_OFF,
    CONF_PRESENCE_PIR,
    CONF_PRESENCE_RELEASE,
    CONF_PRESENCE_SOURCE,
    CONF_PRESENCE_TARGET,
    CONF_PV_ENTITY,
    CONF_PV_SELF_USE,
    CONF_QUIET_MODE,
    CONF_QUIET_SETBACK,
    CONF_RECIPIENTS,
    CONF_REPORT_METRIC,
    CONF_RESIDENTS,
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
    CONF_SCHEDULE_USERS,
    CONF_SCHEDULES,
    CONF_SCHOOL_CALENDAR,
    CONF_SCHOOL_SHIFT,
    CONF_SEASON_END,
    CONF_SEASON_MODE,
    CONF_SEASON_START,
    CONF_SENSOR_OFFSET,
    CONF_SETBACK_LONG,
    CONF_SETBACK_SHORT,
    CONF_SHADING_MANUAL_MINUTES,
    CONF_SHADING_MIN_TEMP,
    CONF_SHADING_MODE,
    CONF_SHADING_NIGHT,
    CONF_SHADING_OUTDOOR_MIN,
    CONF_SHADING_POSITION,
    CONF_SHOW_BATTERY,
    CONF_SMTP_NOTIFY,
    CONF_SOLAR,
    CONF_SOLAR_FACADE,
    CONF_STORM_GUST,
    CONF_STORM_RAIN,
    CONF_STORM_WARNING,
    CONF_TRV_INTERVAL,
    CONF_TTS,
    CONF_VACATION_HOURS,
    CONF_VACATION_KM,
    CONF_VALVE_CARE,
    CONF_VALVE_CONTROL,
    CONF_VENT_FROM,
    CONF_VENT_TO,
    CONF_VIRT_COARSE,
    CONF_VIRTUAL_WINDOW,
    CONF_WALL,
    CONF_WINDOW_BUTTON,
    CONF_WINDOW_CLOSE_DELAY,
    CONF_WINDOW_OPEN_DELAY,
    CONF_WORK_ZONE_MINUTES,
    CONF_WORK_ZONES,
    CONF_ZONE,
    DOMAIN,
    ENERGY_BASE_SHARES,
    ENERGY_METER_SCOPES,
    ENERGY_SOURCE_BASES,
    ENERGY_SOURCE_TYPES,
    ENERGY_SOURCES,
    HOME_SENSOR_MODES,
    KINDS,
    LIGHT_SIGNALS,
    LOOK_DARK_MODES,
    MOLD_MODES,
    NIGHT_LEVELS,
    NOTIFY_CAP_OPTIONS,
    OFF_METHODS,
    PREHEAT_MODES,
    PRESENCE_KINDS,
    PRESENCE_SOURCES,
    QUIET_MODES,
    REPORT_METRICS,
    ROOM_ECO_MODES,
    ROOM_TYPE_OPTIONS,
    SCHEDULE_FALLBACKS,
    SCHEDULE_MAX,
    SCHEDULE_TEMP_MAX,
    SCHEDULE_TEMP_MIN,
    SEASON_MODES,
    SHADING_MODES,
    SHOW_BATTERY_MODES,
    SOLAR_FACADE_OPTIONS,
    VALVE_CONTROL_MODES,
    VERSION,
    WALL_OPTIONS,
)
from .holidays_de import STATES
from .hub import RaumklimaHub
from .mailer import (
    BUILTIN as MAIL_BUILTIN,
    SECURITY as MAIL_SECURITY,
)
from .msg import tr
from .notify_targets import notify_choices
from .occupancy import sensor_kind
from .planning import NIGHT_MODES, VIRT_MODES
from .report_data import REPORT_KINDS
from .reports import CONF_REPORT_EMAIL, CONF_REPORT_PDF, URL as REPORT_URL
from .shared import get_hub

_KINDS = [vol.In(KINDS)]
from .fields import NUM


def num_schema(key: str) -> vol.All | vol.Any:
    """Prüfregel einer Zahl-Einstellung aus fields.py (Typ und Grenzen an einer Stelle)."""
    field = NUM[key]
    rule = vol.All(vol.Coerce(int if field.kind == "int" else float), vol.Range(field.lo, field.hi))
    return vol.Any(None, rule) if field.nullable else rule



_TARGETS = vol.Schema({str: _KINDS})


def _hub_or_error(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> RaumklimaHub | None:
    """Zentrale der gewünschten Wohnung – oder Fehler an die Karte senden."""
    hub = get_hub(hass, msg.get("home"))
    if hub is None:
        connection.send_error(msg["id"], "no_hub", tr("Raumklima Allgemein ist nicht eingerichtet"))
    return hub


def _md(value: Any) -> str:
    """'MM-TT' prüfen (Saisonbeginn/-ende)."""
    text = str(value)
    month, _, day = text.partition("-")
    if not (month.isdigit() and day.isdigit() and 1 <= int(month) <= 12 and 1 <= int(day) <= 31):
        raise vol.Invalid(tr("Format MM-TT erwartet"))
    return f"{int(month):02d}-{int(day):02d}"


def _time(value: Any) -> str:
    """'HH:MM' oder 'HH:MM:SS' prüfen."""
    parts = str(value).split(":")
    if len(parts) not in (2, 3) or not all(p.isdigit() for p in parts):
        raise vol.Invalid(tr("Format HH:MM erwartet"))
    h, m = int(parts[0]), int(parts[1])
    if not (0 <= h < 24 and 0 <= m < 60):
        raise vol.Invalid(tr("Ungültige Uhrzeit"))
    return f"{h:02d}:{m:02d}:00"


ENERGY_SOURCE_SCHEMA = vol.Schema(
    {
        vol.Required("id"): vol.All(str, vol.Length(max=40)),
        vol.Required("name"): vol.All(str, vol.Length(max=80)),
        vol.Required("type"): vol.In(ENERGY_SOURCE_TYPES),
        vol.Optional("basis"): vol.In(ENERGY_SOURCE_BASES),
        vol.Optional("meter"): vol.Any(None, cv.entity_id),
        vol.Optional("heat_entity"): vol.Any(None, cv.entity_id),
        vol.Optional("tariff"): vol.Any(None, cv.entity_id),
        vol.Optional("factor"): vol.All(vol.Coerce(float), vol.Range(0, 1000)),
        vol.Optional("efficiency"): vol.All(vol.Coerce(float), vol.Range(0, 10)),
        vol.Optional("price"): vol.All(vol.Coerce(float), vol.Range(0, 10)),
    }
)


HUB_CHANGES = vol.Schema(
    {
        vol.Optional(CONF_RECIPIENTS): _TARGETS,
        vol.Optional(CONF_TTS): _TARGETS,
        vol.Optional(CONF_NOTIFY_PRESENT_ONLY): bool,
        vol.Optional(CONF_STORM_WARNING): bool,
        vol.Optional(CONF_SCHEDULE_USERS): bool,
        vol.Optional(CONF_LOOK_DARK): vol.In(LOOK_DARK_MODES),
        vol.Optional(CONF_SHOW_BATTERY): vol.In(SHOW_BATTERY_MODES),
        vol.Optional(CONF_PRESENCE_OFF): bool,
        vol.Optional(CONF_STORM_GUST): num_schema("storm_gust_kmh"),
        vol.Optional(CONF_STORM_RAIN): num_schema("storm_rain_mm"),
        vol.Optional("quiet_start"): _time,
        vol.Optional("quiet_end"): _time,
        vol.Optional("quiet_end_weekend"): _time,
        vol.Optional(CONF_VENT_FROM): _time,
        vol.Optional(CONF_VENT_TO): _time,
        vol.Optional("learn_times"): bool,
        vol.Optional(CONF_LEARN_SHIFT): bool,
        vol.Optional(CONF_QUIET_SETBACK): bool,
        vol.Optional(CONF_NIGHT_LEVEL): vol.In(NIGHT_LEVELS),
        vol.Optional(CONF_VACATION_KM): num_schema("vacation_km"),
        vol.Optional(CONF_VACATION_HOURS): num_schema("vacation_hours"),
        vol.Optional("name"): str,
        vol.Optional("dashboard"): str,
        vol.Optional(CONF_REPORT_METRIC): vol.In(REPORT_METRICS),
        # nur notify.<entität> oder leer – ein früher gespeichertes „undefined“ (#82) wird so abgewiesen
        vol.Optional(CONF_SMTP_NOTIFY): vol.Any(None, "", vol.Match(r"^notify\.\w+$")),
        vol.Optional("holiday_state"): vol.Any(None, vol.In(["", *STATES])),
        vol.Optional("sleep_signals"): [str],
        vol.Optional("repeat_minutes"): vol.All(vol.Coerce(float), vol.Range(1, 120)),
        vol.Optional(CONF_GUESTS_ROOMS): vol.All([str], vol.Length(max=30)),
        vol.Optional(CONF_HOME_OFFICE_FROM): vol.Match(r"^\d{1,2}:\d{2}$"),
        vol.Optional(CONF_HOME_OFFICE_TO): vol.Match(r"^\d{1,2}:\d{2}$"),
        vol.Optional(CONF_HOME_OFFICE_ROOMS): vol.All([str], vol.Length(max=30)),
        vol.Optional(CONF_HOME_OFFICE_CHECK): bool,
        vol.Optional(CONF_HOME_OFFICE_CHECK_KM): num_schema("home_office_check_km"),
        vol.Optional(CONF_HOME_OFFICE_CHECK_MINUTES): num_schema("home_office_check_minutes"),
        vol.Optional(CONF_NIGHT_ENTITY): vol.Any(None, cv.entity_id),
        vol.Optional(CONF_HOME_OFFICE_ENTITY): vol.Any(None, cv.entity_id),
        vol.Optional("weather_entity"): vol.Any(None, str),
        vol.Optional("outdoor_temp_entity"): vol.Any(None, str),
        vol.Optional("outdoor_humidity_entity"): vol.Any(None, str),
        vol.Optional("notify_on_failure"): bool,
        vol.Optional(CONF_RESIDENTS): [str],
        vol.Optional(CONF_ZONE): vol.Any(None, str),
        vol.Optional(CONF_AWAY_DELAY): num_schema("away_delay"),
        vol.Optional(CONF_PRESENCE_SOURCE): vol.In(PRESENCE_SOURCES),
        vol.Optional(CONF_WORK_ZONES): vol.All([cv.entity_id], vol.Length(max=10)),
        vol.Optional(CONF_WORK_ZONE_MINUTES): num_schema("work_zone_minutes"),
        vol.Optional(CONF_LONG_AWAY_HOURS): num_schema("long_away_hours"),
        vol.Optional(CONF_PREHEAT_KM): num_schema("preheat_km"),
        vol.Optional(CONF_PREHEAT_ETA_KM): num_schema("preheat_eta_km"),
        vol.Optional(CONF_LATITUDE): vol.Any(None, vol.All(vol.Coerce(float), vol.Range(-90, 90))),
        vol.Optional(CONF_LONGITUDE): vol.Any(None, vol.All(vol.Coerce(float), vol.Range(-180, 180))),
        vol.Optional(CONF_BUILDING): vol.In(BUILDING_TYPES),
        vol.Optional(CONF_SEASON_MODE): vol.In(SEASON_MODES),
        vol.Optional(CONF_SEASON_START): _md,
        vol.Optional(CONF_SEASON_END): _md,
        vol.Optional(CONF_HEATING_LIMIT): num_schema("heating_limit"),
        vol.Optional(CONF_ENERGY_ENABLED): bool,
        vol.Optional(CONF_ENERGY_SOURCE): vol.In(ENERGY_SOURCES),
        vol.Optional(CONF_ENERGY_SOURCES): vol.All([ENERGY_SOURCE_SCHEMA], vol.Length(max=8)),
        vol.Optional(CONF_ENERGY_BUFFER_ENTITY): vol.Any(None, cv.entity_id),
        vol.Optional(CONF_ENERGY_BUFFER_CAPACITY): num_schema("energy_buffer_capacity"),
        vol.Optional(CONF_ENERGY_METER): vol.Any(None, str),
        vol.Optional(CONF_ENERGY_TARIFF): vol.Any(None, str),
        vol.Optional(CONF_ENERGY_TARIFF_DYNAMIC): bool,
        vol.Optional(CONF_ENERGY_PRICE_BASIS): vol.In(("gross", "net")),
        vol.Optional(CONF_ENERGY_VAT): num_schema("energy_vat"),
        vol.Optional(CONF_ENERGY_EXTRA_FEE): num_schema("energy_extra_fee"),
        vol.Optional(CONF_ENERGY_CHEAP_PRICE): num_schema("energy_cheap_price"),
        vol.Optional(CONF_ENERGY_PREHEAT_CHEAP): bool,
        vol.Optional(CONF_ENERGY_HEAT_ENTITY): vol.Any(None, cv.entity_id),
        vol.Optional(CONF_ENERGY_WW_METER): vol.Any(None, cv.entity_id),
        vol.Optional(CONF_ENERGY_WW_HEAT): vol.Any(None, cv.entity_id),
        vol.Optional(CONF_ENERGY_TARIFF_FALLBACKS): vol.All([cv.entity_id], vol.Length(max=5)),
        vol.Optional(CONF_ENERGY_HOUSE): vol.Any(None, cv.entity_id),
        vol.Optional(CONF_ENERGY_GRID): vol.Any(None, cv.entity_id),
        vol.Optional(CONF_ENERGY_BATT_IN): vol.Any(None, cv.entity_id),
        vol.Optional(CONF_ENERGY_BATT_OUT): vol.Any(None, cv.entity_id),
        vol.Optional(CONF_ENERGY_FEED): vol.Any(None, cv.entity_id),
        vol.Optional(CONF_ENERGY_HEAT_ELEC): vol.Any(None, cv.entity_id),
        vol.Optional(CONF_ENERGY_FEED_PRICE): num_schema("energy_feed_price"),
        vol.Optional(CONF_ENERGY_CMP_GAS): num_schema("energy_compare_gas"),
        vol.Optional(CONF_ENERGY_CMP_OIL): num_schema("energy_compare_oil"),
        vol.Optional(CONF_ENERGY_CMP_POWER): num_schema("energy_compare_power"),
        vol.Optional(CONF_ENERGY_BASE_SHARE): vol.In(ENERGY_BASE_SHARES),
        vol.Optional(CONF_ENERGY_METER_SCOPE): vol.In(ENERGY_METER_SCOPES),
        vol.Optional(CONF_PV_ENTITY): vol.Any(None, str),
        vol.Optional(CONF_ENERGY_BASE): num_schema("energy_base"),
        vol.Optional(CONF_ENERGY_PRICE): num_schema("energy_price"),
        vol.Optional(CONF_AC_COP): num_schema("ac_cop"),
        vol.Optional(CONF_GAS_PRICE): num_schema("gas_price"),
        vol.Optional(CONF_ELECTRIC_PRICE): num_schema("electric_price"),
        vol.Optional(CONF_ENERGY_FACTOR): num_schema("energy_factor"),
        vol.Optional(CONF_ENERGY_EFFICIENCY): num_schema("energy_efficiency"),
        vol.Optional(CONF_ENERGY_OIL_PRICE): num_schema("energy_oil_price"),
        vol.Optional(CONF_ENERGY_OIL_MARKET): vol.Any(None, cv.entity_id),
        vol.Optional(CONF_ENERGY_OIL_FACTOR): num_schema("energy_oil_factor"),
        vol.Optional(CONF_ENERGY_OIL_WINTER_LITERS): num_schema("energy_oil_winter_liters"),
        vol.Optional(CONF_ENERGY_OIL_WINTER_DAYS): num_schema("energy_oil_winter_days"),
        vol.Optional(CONF_ENERGY_TANK_ENTITY): vol.Any(None, cv.entity_id),
        vol.Optional(CONF_ENERGY_TANK_CAPACITY): num_schema("energy_tank_capacity"),
        vol.Optional(CONF_ENERGY_TANK_MIN): num_schema("energy_tank_min"),
        vol.Optional(CONF_PV_SELF_USE): num_schema("pv_self_use"),
        vol.Optional(CONF_COLD_SNAP_TEMP): num_schema("cold_snap_temp"),
        vol.Optional(CONF_FROST_FLOOR): num_schema("frost_floor"),
        vol.Optional(CONF_VALVE_CARE): bool,
        vol.Optional(CONF_DEBUG_LOG): bool,
        vol.Optional(CONF_NIGHT_START): _time,
        vol.Optional(CONF_NIGHT_END): _time,
        vol.Optional(CONF_NIGHT_ALARM): num_schema("night_alarm_temp"),
        vol.Optional(CONF_CALENDAR): vol.Any(None, str),
        vol.Optional(CONF_CALENDAR_AWAY): vol.All(str, vol.Length(max=300)),
        vol.Optional(CONF_CALENDAR_HOME): vol.All(str, vol.Length(max=300)),
        vol.Optional(CONF_SCHOOL_CALENDAR): vol.Any(None, str),
        vol.Optional(CONF_PLAN_SELECTOR): vol.Any(None, vol.Match(r"^(input_select|select|input_boolean)\.\w+$")),
        vol.Optional(CONF_SCHOOL_SHIFT): num_schema("school_shift_minutes"),
        vol.Optional(CONF_FROST_NIGHT): bool,
        vol.Optional(CONF_HOME_SENSORS): vol.In(HOME_SENSOR_MODES),
        vol.Optional(CONF_REPORT_PDF): [vol.In(REPORT_KINDS)],
        vol.Optional(CONF_REPORT_EMAIL): vol.Any(None, MAIL_BUILTIN, vol.Match(r"^notify\.\w+$")),
        vol.Optional("mail_server"): vol.All(str, vol.Length(max=200)),
        vol.Optional("mail_port"): vol.Any(None, vol.All(vol.Coerce(int), vol.Range(1, 65535))),
        vol.Optional("mail_security"): vol.In(MAIL_SECURITY),
        vol.Optional("mail_auth"): bool,
        vol.Optional("mail_user"): vol.All(str, vol.Length(max=200)),
        vol.Optional("mail_password"): vol.All(str, vol.Length(max=300)),
        vol.Optional("mail_from"): vol.All(str, vol.Length(max=200)),
        vol.Optional("mail_to"): vol.All(str, vol.Length(max=500)),
        vol.Optional("annual_cost"): vol.Any(None, vol.All(vol.Coerce(float), vol.Range(0, 20000))),
    }
)


ROOM_CHANGES = vol.Schema(
    {
        vol.Optional(CONF_COMFORT_TEMP): num_schema("comfort_temperature"),
        vol.Optional(CONF_FROST_TEMP): num_schema("frost_temperature"),
        vol.Optional(CONF_OFF_TEMP): num_schema("off_temperature"),
        vol.Optional(CONF_SENSOR_OFFSET): num_schema("sensor_offset"),
        vol.Optional(CONF_KEEP_MODE): bool,
        vol.Optional(CONF_OFFSET_STEADY): bool,
        vol.Optional(CONF_VIRT_COARSE): bool,
        vol.Optional(CONF_WINDOW_BUTTON): bool,
        vol.Optional(CONF_SCHEDULE_BUTTON): bool,
        vol.Optional(CONF_HIDE_TRV_SENSOR): bool,
        vol.Optional(CONF_OFF_METHOD): vol.In(OFF_METHODS),
        vol.Optional(CONF_ROOM_TYPE): vol.In(ROOM_TYPE_OPTIONS),
        vol.Optional(CONF_CALIBRATION_MODE): vol.In(CALIBRATION_MODES_ALL),
        vol.Optional(CONF_HYSTERESIS_K): num_schema("hysteresis_k"),
        vol.Optional(CONF_SCHEDULE_ENTITY): vol.Any(None, vol.Match(r"^schedule\.\w+$")),
        vol.Optional(CONF_SCHEDULE_FROM): vol.Any(None, vol.All(str, vol.Length(max=64))),
        vol.Optional(CONF_SCHEDULE_BY_PLAN): vol.All(
            {vol.All(str, vol.Length(max=100)): vol.Any("own", "always", "never", vol.Match(r"^schedule\.\w+$"))},
            vol.Length(max=20),
        ),
        vol.Optional(CONF_TRV_INTERVAL): vol.Any(None, vol.All(vol.Coerce(float), vol.Range(0, 60))),
        vol.Optional(CONF_VALVE_CONTROL): vol.In(VALVE_CONTROL_MODES),
        vol.Optional(CONF_CO2_LIMIT): vol.All(vol.Coerce(int), vol.In(CO2_LIMIT_OPTIONS)),
        vol.Optional(CONF_NOTIFY_CAP): vol.All(vol.Coerce(int), vol.In(NOTIFY_CAP_OPTIONS)),
        vol.Optional(CONF_WALL): vol.In(WALL_OPTIONS),
        vol.Optional(CONF_SETBACK_SHORT): num_schema("setback_short"),
        vol.Optional(CONF_SETBACK_LONG): num_schema("setback_long"),
        vol.Optional(CONF_WINDOW_OPEN_DELAY): num_schema("window_open_delay"),
        vol.Optional(CONF_WINDOW_CLOSE_DELAY): num_schema("window_close_delay"),
        vol.Optional(CONF_NIGHT_AIRING): vol.In(NIGHT_MODES),
        vol.Optional(CONF_AIRING_MIN_MINUTES): num_schema("airing_min_minutes"),
        vol.Optional(CONF_AIRING_ACTIVITY): vol.All(cv.ensure_list, [cv.entity_id], vol.Length(max=8)),
        vol.Optional(CONF_AIRING_ACTIVITY_W): num_schema("airing_activity_watts"),
        vol.Optional(CONF_AIRING_ACTIVITY_AFTER): num_schema("airing_activity_after"),
        vol.Optional(CONF_MOLD_MODE): vol.In(MOLD_MODES),
        vol.Optional(CONF_COOLING): bool,
        vol.Optional(CONF_COOL_SETPOINT): num_schema("cool_setpoint"),
        vol.Optional(CONF_AC_MIN_ON): num_schema("ac_min_on"),
        vol.Optional(CONF_AC_MIN_OFF): num_schema("ac_min_off"),
        vol.Optional(CONF_AC_HEAT): bool,
        vol.Optional(CONF_QUIET_MODE): vol.In(QUIET_MODES),
        vol.Optional(CONF_ROOM_PERSONS): vol.All([cv.entity_id], vol.Length(max=20)),
        vol.Optional(CONF_PREHEAT_MODE): vol.In(PREHEAT_MODES),
        vol.Optional(CONF_PREHEAT_LEAD): num_schema("preheat_lead_min"),
        vol.Optional(CONF_PRESENCE_TARGET): num_schema("presence_target"),
        vol.Optional(CONF_PRESENCE_DELAY): num_schema("presence_delay_min"),
        vol.Optional(CONF_PRESENCE_RELEASE): num_schema("presence_release_min"),
        vol.Optional(CONF_PRESENCE_PIR): bool,
        vol.Optional(CONF_HOME_OFFICE_ENTITY): vol.Any(None, cv.entity_id),
        vol.Optional(CONF_PRESENCE_LEARN): bool,
        vol.Optional(CONF_PRESENCE_LIGHTS): vol.All(cv.ensure_list, [cv.entity_id], vol.Length(max=12)),
        vol.Optional(CONF_HEAT_SOURCES): vol.All(
            [
                vol.Schema(
                    {
                        vol.Required("entity"): vol.Match(r"^climate\."),
                        vol.Optional("id"): str,
                        vol.Optional("name"): str,
                        vol.Optional("type"): vol.In(("trv", "ac")),
                        vol.Optional("offset"): vol.All(vol.Coerce(float), vol.Range(-5, 5)),
                        vol.Optional("trigger"): str,
                        vol.Optional("untouched"): bool,
                    }
                )
            ],
            vol.Length(max=10),
        ),
        vol.Optional(CONF_ROOM_SENSORS): vol.All(
            [vol.Schema({vol.Required("entity"): vol.Match(r"^sensor\."), vol.Optional("trv"): vol.Any("", vol.Match(r"^climate\.")), vol.Optional("offset"): num_schema("sensor_offset")})],
            vol.Length(max=6),
        ),
        vol.Optional(CONF_BOOST_SOURCES): vol.In(BOOST_SOURCE_MODES),
        vol.Optional(CONF_PREHEAT_NOT_BEFORE): vol.Match(r"^\d{1,2}:\d{2}$"),
        vol.Optional(CONF_MOLD_CAP): num_schema("mold_cap"),
        vol.Optional(CONF_DEHUMIDIFIER): vol.Any(None, cv.entity_id),
        vol.Optional(CONF_DEHUMIDIFIER_POWER): vol.Any(None, cv.entity_id),
        vol.Optional(CONF_DEHUMIDIFIER_ENERGY): vol.Any(None, cv.entity_id),
        vol.Optional(CONF_DEHUMIDIFIER_ON): num_schema("dehumidifier_on"),
        vol.Optional(CONF_DEHUMIDIFIER_OFF): num_schema("dehumidifier_off"),
        vol.Optional(CONF_DEHUMIDIFIER_DELAY): num_schema("dehumidifier_delay"),
        vol.Optional(CONF_SCHEDULE_FALLBACK): vol.In(SCHEDULE_FALLBACKS),
        vol.Optional(CONF_VIRTUAL_WINDOW): vol.In(VIRT_MODES),
        vol.Optional(CONF_HOME): vol.Any(None, str),
        vol.Optional(CONF_SOLAR): bool,
        vol.Optional(CONF_SOLAR_FACADE): vol.In(SOLAR_FACADE_OPTIONS),
        vol.Optional(CONF_SHADING_MODE): vol.In(SHADING_MODES),
        vol.Optional(CONF_SHADING_POSITION): num_schema("shading_position"),
        vol.Optional(CONF_SHADING_MIN_TEMP): num_schema("shading_min_temp"),
        vol.Optional(CONF_SHADING_OUTDOOR_MIN): num_schema("shading_outdoor_min"),
        vol.Optional(CONF_SHADING_NIGHT): bool,
        vol.Optional(CONF_SHADING_MANUAL_MINUTES): num_schema("shading_manual_minutes"),
        vol.Optional(CONF_FLOOR_HEATING): bool,
        vol.Optional(CONF_FLOOR_MAX_TEMP): num_schema("floor_max_temp"),
        vol.Optional(CONF_FLOOR_MIN_TEMP): num_schema("floor_min_temp"),
        vol.Optional(CONF_FLOOR_BAND): num_schema("floor_band"),
        vol.Optional(CONF_FLOOR_CYCLE_MIN): num_schema("floor_cycle_min"),
        vol.Optional(CONF_FLOOR_LEAD_MIN): num_schema("floor_lead_min"),
        vol.Optional(CONF_FLOOR_FLOW_MIN): num_schema("floor_flow_min"),
        vol.Optional(CONF_LIGHTS): vol.All([vol.Match(r"^light\.")], vol.Length(max=10)),
        vol.Optional(CONF_LIGHT_SIGNALS): [vol.In(LIGHT_SIGNALS)],
        # Melder: Binärsensoren, Helfer und Schalter (#70) – Helfer/Schalter zählen wie ein PIR
        vol.Optional(CONF_PRESENCE): vol.All([vol.Match(r"^(binary_sensor|input_boolean|switch)\.")], vol.Length(max=6)),
        vol.Optional(CONF_PRESENCE_KIND): vol.In(PRESENCE_KINDS),
        vol.Optional(CONF_ROOM_ECO): vol.In(ROOM_ECO_MODES),
        vol.Optional(CONF_ROOM_ECO_AFTER): num_schema("room_eco_after"),
        vol.Optional(CONF_EXT_HEAT): vol.Any(None, "", vol.Match(r"^(binary_sensor|input_boolean|switch)\.")),
        vol.Optional(CONF_EXT_HEAT_AFTER): num_schema("external_heat_after"),
        vol.Optional(CONF_ROOM_ECO_DROP): num_schema("room_eco_drop"),
        # Zeitpläne: {days: [0..6], start: "HH:MM", end: "HH:MM", temperature: °C}
        vol.Optional(CONF_SCHEDULES): vol.Any(
            None,
            vol.All(
                [
                    {
                        vol.Required("start"): vol.Match(r"^\d{1,2}:\d{2}$"),
                        vol.Required("end"): vol.Match(r"^\d{1,2}:\d{2}$"),
                        vol.Required("temperature"): vol.All(
                            vol.Coerce(float), vol.Range(SCHEDULE_TEMP_MIN, SCHEDULE_TEMP_MAX)
                        ),
                        vol.Optional("days", default=[]): [
                            vol.All(vol.Coerce(int), vol.Range(0, 6))
                        ],
                        vol.Optional("sources", default=[]): [str],
                        # Fenster gilt auch, wenn niemand da ist (Abwesenheit senkt nicht ab)
                        vol.Optional("always", default=False): vol.Boolean(),
                    }
                ],
                vol.Length(max=SCHEDULE_MAX),
            ),
        ),
        vol.Optional(CONF_ON_PRESET): vol.Any(None, str),
        vol.Optional(CONF_BOOST_TEMP): num_schema("boost_temperature"),
        vol.Optional(CONF_BOOST_MINUTES): num_schema("boost_minutes"),
        vol.Optional(CONF_PARTY_MEMBER): bool,
        vol.Optional(CONF_PARTY_TEMP): num_schema("party_temperature"),
        vol.Optional(CONF_PARTY_HOURS): num_schema("party_hours"),
        # Lüften ohne Erinnerung: Dauerlüftung, Zeitfenster, gewohntes Lüften
        vol.Optional(CONF_LONG_AIRING): num_schema("long_airing_minutes"),
        vol.Optional(CONF_LONG_AIRING_REMIND): num_schema("long_airing_remind"),
        vol.Optional(CONF_LEARN_AIRING): vol.Boolean(),
        vol.Optional(CONF_FAST_POLL): vol.Boolean(),
        vol.Optional(CONF_AIRING_OCCUPIED_ONLY): vol.Boolean(),
        vol.Optional(CONF_OVERRIDE_MINUTES): num_schema("override_minutes"),
        vol.Optional(CONF_AIRING_WINDOWS): vol.Any(
            None,
            vol.All(
                [
                    {
                        vol.Required("start"): vol.Match(r"^\d{1,2}:\d{2}$"),
                        vol.Required("end"): vol.Match(r"^\d{1,2}:\d{2}$"),
                        vol.Optional("days", default=[]): [vol.All(vol.Coerce(int), vol.Range(0, 6))],
                    }
                ],
                vol.Length(max=6),
            ),
        ),
    }
)


MAIL_PLATFORMS = ("smtp", "google_mail", "mailgun", "sendgrid")


def _mail_services(hass: HomeAssistant) -> list[str]:
    """Nur echte Mail-Dienste (SMTP & Co.) – nicht Alexa, Handys oder Fernseher."""
    try:
        from homeassistant.components.notify.legacy import NOTIFY_SERVICES
    except ImportError:  # ältere/neuere HA-Version
        return []
    services = hass.data.get(NOTIFY_SERVICES, {})
    out = []
    for platform in MAIL_PLATFORMS:
        for svc in services.get(platform, []):
            name = getattr(svc, "_service_name", None)
            if name:
                out.append(f"notify.{name}")
    return sorted(set(out))


def _smtp_entities(hass: HomeAssistant) -> list[dict[str, str]]:
    """notify-Entitäten der (neuen, per Oberfläche eingerichteten) SMTP-Integration (#82).

    Die SMTP-Integration legt seit 2026 je Empfänger eine notify-*Entität* an und versendet
    über ``smtp.send_message``. Bevorzugt werden Entitäten der Mail-Plattformen; gibt es keine,
    stehen alle notify-Entitäten zur Wahl, damit man nie vor einer leeren Liste sitzt.
    """
    registry = er.async_get(hass)
    items: list[dict[str, str]] = []
    others: list[dict[str, str]] = []
    for state in hass.states.async_all("notify"):
        entry = registry.async_get(state.entity_id)
        item = {"id": state.entity_id, "name": state.name or state.entity_id}
        (items if entry is not None and entry.platform in MAIL_PLATFORMS else others).append(item)
    chosen = items or others
    return sorted(chosen, key=lambda x: x["name"].lower())


def _known_dashboards(hass: HomeAssistant) -> list[str]:
    """Alle Dashboards, die Home Assistant kennt (auch ohne Seitenleiste).

    Die Karte kann sich nicht auf ``hass.dashboards`` verlassen – je nach Stand und
    Benutzer ist die Liste im Browser leer, dann wäre der Wohnungs-Umschalter dauerhaft
    ausgegraut. Hier fragen wir die Wahrheit der Zentrale ab.
    """
    data = hass.data.get("lovelace")
    known = getattr(data, "dashboards", None) if data is not None else None
    return sorted(str(p) for p in (known or {}) if p)


def _virtual_climates(hass: HomeAssistant) -> set[str]:
    """Virtuelle Raum-Thermostate, die nicht als Gerät angeboten werden dürfen."""
    entry_ids = {entry.entry_id for entry in hass.config_entries.async_entries(DOMAIN)}
    if not entry_ids:
        return set()
    registry = er.async_get(hass)
    return {
        entity.entity_id
        for entity in registry.entities.values()
        if entity.domain == "climate" and entity.config_entry_id in entry_ids
    }


_TOTAL = ("total", "total_increasing")
_PV_TERMS = ("pv", "solar", "erzeug", "einspeis", "produktion", "production", "lifetime", "lebensdauer", "yield")


def _unit(state: Any, euro: bool = False) -> str:
    """Einheit klein; Mengen mit ³ → 3, Preise mit € → eur."""
    unit = str(state.attributes.get("unit_of_measurement") or "").strip().lower()
    return unit.replace("€", "eur") if euro else unit.replace("³", "3")


def _raw_unit(state: Any) -> str:
    return str(state.attributes.get("unit_of_measurement") or "").lower()


def _dc(state: Any) -> Any:
    return state.attributes.get("device_class")


def _total(state: Any) -> bool:
    return state.attributes.get("state_class") in _TOTAL


def _by_name(items: Iterable[dict[str, str]]) -> list[dict[str, str]]:
    return sorted(items, key=lambda x: x["name"].lower())


def _pick(
    hass: HomeAssistant,
    domains: str | tuple[str, ...],
    keep: Callable[[Any], bool] | None = None,
    kind: Callable[[Any], str] | None = None,
) -> list[dict[str, str]]:
    """Entitäten der Domänen (gefiltert), nach Name sortiert – für die Auswahllisten der Karte."""
    out = []
    for domain in (domains,) if isinstance(domains, str) else domains:
        for s in hass.states.async_all(domain):
            if keep is None or keep(s):
                item = {"id": s.entity_id, "name": s.name}
                if kind is not None:
                    item["kind"] = kind(s)
                out.append(item)
    return _by_name(out)


def _choices(hass: HomeAssistant) -> dict[str, Any]:
    """Auswahllisten für die Einstellungskarte (Entitäten je Zweck)."""
    notify = notify_choices(hass)
    virtual_climates = _virtual_climates(hass)

    def ents(domain: str) -> list[dict[str, str]]:
        return _pick(hass, domain)

    def kind_of(s: Any) -> str:
        return sensor_kind(_dc(s))

    return {
        "notify": notify,
        "persons": ents("person"),
        # „Gilt für Personen“ auch mit Schaltern und Präsenz-Sensoren (Issue #53)
        "room_switches": ents("input_boolean") + _pick(hass, "binary_sensor", lambda s: _dc(s) in ("presence", "occupancy")),
        "schedules": ents("schedule"),
        "plan_selectors": ents("input_select") + ents("select") + ents("input_boolean"),
        "zones": ents("zone"),
        "weather": ents("weather"),
        "climate": [item for item in ents("climate") if item["id"] not in virtual_climates],
        "calendars": ents("calendar"),
        "signals": ents("light") + ents("switch") + ents("input_boolean"),
        "lights": ents("light"),
        # Anwesenheit im Raum: Lampen und Steckdosen/Schalter (z. B. PC-Steckdose, #72)
        "presence_lights": ents("light") + ents("switch"),
        # Lüften gewollt, solange aktiv: Schalter/Helfer (an) oder Leistung einer Steckdose
        "airing_activity": _by_name(
            _pick(hass, ("switch", "input_boolean", "binary_sensor", "fan"))
            + _pick(hass, "sensor", lambda s: _dc(s) == "power" or _raw_unit(s) in ("w", "kw"))
        ),
        "mail": _mail_services(hass),
        "smtp_entities": _smtp_entities(hass),
        "presence": _pick(hass, "binary_sensor", lambda s: _dc(s) in ("motion", "occupancy", "presence"), kind_of),
        "presence_devices": _by_name(
            _pick(hass, "binary_sensor", kind=kind_of)
            + _pick(hass, ("input_boolean", "switch"), kind=lambda _s: "pir")
        ),
        "home_office": ents("input_boolean") + ents("switch"),
        "external_heat": _pick(hass, ("input_boolean", "switch", "binary_sensor")),
        "outdoor": _pick(hass, "sensor", lambda s: _dc(s) == "temperature"),
        "outdoor_humidity": _pick(hass, "sensor", lambda s: _dc(s) == "humidity"),
        "tank": _pick(hass, "sensor", lambda s: _unit(s) in ("l", "liter", "liters", "%", "m3", "m^3")),
        "oil_market": _pick(
            hass, "sensor", lambda s: _unit(s, euro=True) in ("eur/l", "eur/liter", "ct/l", "ct/liter", "eur/m3", "eur/m^3")
        ),
        "dehumidifier": _pick(hass, ("switch", "fan", "humidifier", "input_boolean")),
        "dehumidifier_power": _pick(hass, "sensor", lambda s: _dc(s) == "power" or _raw_unit(s) in ("w", "kw")),
        "dehumidifier_energy": _pick(hass, "sensor", lambda s: _dc(s) == "energy" or _raw_unit(s) in ("kwh", "wh")),
        "humidity": _pick(hass, "sensor", lambda s: _dc(s) == "humidity"),
        "windows": _by_name(
            _pick(hass, "binary_sensor", lambda s: _dc(s) in ("window", "door", "opening")) + _pick(hass, "cover")
        ),
        "covers": _pick(hass, "cover"),
        "states": [{"id": k, "name": v} for k, v in STATES.items()],
        "energy": _pick(hass, "sensor", lambda s: _dc(s) in ("energy", "gas") and _total(s)),
        "oil": _pick(hass, "sensor", lambda s: _unit(s) in ("l", "liter", "liters", "m3", "m^3") and _total(s)),
        "heat": _pick(hass, "sensor", lambda s: _dc(s) == "energy" and _total(s)),
        "pv": _pick(
            hass,
            "sensor",
            lambda s: _dc(s) == "energy"
            and _total(s)
            and any(term in s.entity_id.lower() or term in str(s.name).lower() for term in _PV_TERMS),
        ),
        "tariff": _pick(
            hass,
            "sensor",
            lambda s: any(word in s.entity_id.lower() for word in ("tariff", "price", "preis"))
            or _unit(s, euro=True) in ("eur/kwh", "ct/kwh", "eur/m3", "eur/m^3", "eur/l", "ct/l"),
        ),
    }


def _installed_version() -> str:
    """Version der laufenden Installation (kommt aus ``const``, ohne Datei-I/O)."""
    return VERSION


def _pdf_entry(entry: dict, hub: RaumklimaHub | None = None) -> dict:
    url = (hub.pdf.signed_url(entry["file"]) if hub else None) or f"{REPORT_URL}/{entry['file']}"
    return {k: v for k, v in entry.items() if not k.startswith("_") and k != "token"} | {"url": url}
