"""Konstanten für die Raumklima-Integration."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Final

DOMAIN: Final = "raumklima"

# Version der laufenden Installation – einmal beim Import gelesen (der Import des Pakets läuft
# im Executor). Weder das Setup noch ein WebSocket-Aufruf darf dafür eine Datei öffnen: beides
# läuft im Event-Loop und wird von Home Assistant als „blocking call" gemeldet (Issue #36).
def _read_version() -> str:
    """Version aus der manifest.json neben diesem Modul."""
    try:
        return str(json.loads((Path(__file__).parent / "manifest.json").read_text(encoding="utf-8")).get("version") or "0")
    except (OSError, ValueError):  # pragma: no cover – nur bei kaputter Installation
        return "0"


VERSION: Final = _read_version()
PLATFORMS: Final = ["climate", "sensor", "binary_sensor", "switch", "button", "number"]
HUB_PLATFORMS: Final = ["sensor", "switch", "select", "button"]

# Eintragsarten: ein Raum oder die Zentrale „Allgemein“ (einmal)
CONF_ENTRY_TYPE: Final = "entry_type"
ENTRY_HUB: Final = "hub"
HUB_UNIQUE_ID: Final = "raumklima_hub"
CONF_HOME: Final = "home"  # Raum → Zentrale (entry_id) der Wohnung

# --- Geräte (config entry data) ---
CONF_NAME: Final = "name"
CONF_TRV: Final = "trv"
CONF_TEMP_SENSOR: Final = "temperature_sensor"
CONF_HUMIDITY_SENSOR: Final = "humidity_sensor"
CONF_ROOM_SENSORS: Final = "room_sensors"  # weitere Raumfühler (#137): {entity, trv: zugeordnetes Thermostat oder ""}
CONF_DEHUMIDIFIER: Final = "dehumidifier_entity"  # switch/fan/humidifier – Raum-Option
CONF_DEHUMIDIFIER_ON: Final = "dehumidifier_on"  # eigene Einschaltschwelle; leer = Feuchtegrenze
CONF_DEHUMIDIFIER_OFF: Final = "dehumidifier_off"  # eigene Ausschaltschwelle; leer = 5 % darunter
CONF_DEHUMIDIFIER_DELAY: Final = "dehumidifier_delay"  # Minuten über der Schwelle, bevor eingeschaltet wird
CONF_DEHUMIDIFIER_POWER: Final = "dehumidifier_power"  # optionaler Leistungssensor (W)
CONF_DEHUMIDIFIER_ENERGY: Final = "dehumidifier_energy"  # optionaler Zähler (kWh)
CONF_CO2_SENSOR: Final = "co2_sensor"
CONF_PM25_SENSOR: Final = "pm25_sensor"
# Feinstaub (PM2,5): WHO-Zwischenwert 35 µg/m³, „wieder gut“ ab 15 µg/m³
PM25_LIMIT: Final = 35.0
PM25_DONE: Final = 15.0
CONF_WINDOWS: Final = "window_sensors"
CONF_EXTRA_TRVS: Final = "extra_trvs"  # weitere Thermostate im selben Raum (laufen mit dem Haupt-Thermostat mit)
CONF_HEAT_SOURCES: Final = "heat_sources"  # Heizquellen: {id, entity, name, type: trv|ac, offset, trigger, untouched}
CONF_BOOST_SOURCES: Final = "boost_sources"  # Boost: selected / all / first
BOOST_SOURCE_MODES: Final = ("selected", "all", "first")
CONF_CALIBRATION_MODE: Final = "calibration_mode"
CONF_CALIBRATION_ENTITY: Final = "calibration_entity"
CONF_OFF_METHOD: Final = "off_method"

# --- Einstellungen (options) ---
CONF_WINDOW_OPEN_DELAY: Final = "window_open_delay"
CONF_WINDOW_CLOSE_DELAY: Final = "window_close_delay"
CONF_OFFSET_THRESHOLD: Final = "offset_threshold"
CONF_OFFSET_MIN_INTERVAL: Final = "offset_min_interval"
CONF_SENSOR_STALE_MINUTES: Final = "sensor_stale_minutes"
# Korrektur des Raumfühlers in K (#98): Raumklima rechnet mit Messwert + Korrektur
CONF_SENSOR_OFFSET: Final = "sensor_offset"
# „Aus“ als fester Sollwert (#99) und: Betriebsart des Geräts nie umschalten (ganze Anlage)
CONF_OFF_TEMP: Final = "off_temperature"
CONF_KEEP_MODE: Final = "keep_mode"
# Beta (#28): Offset nur im eingeschwungenen Zustand, aus einem Mittelwert nachführen
CONF_OFFSET_STEADY: Final = "offset_steady"
# Beta (#102): Fenster-Erkennung bei groben Fühlern (0,5/1-K-Stufen) erst ab zwei Messungen
CONF_VIRT_COARSE: Final = "virtual_coarse"
CONF_WINDOW_BUTTON: Final = "window_button"
CONF_HIDE_TRV_SENSOR: Final = "hide_trv_sensor"
OFF_TEMP_DEFAULT: Final = 16.0
# Wie der Sollwert ans Thermostat geht: über den Sollwert selbst oder über eine
# Zahl-Entität (Tuya TRV602Z: preset "comfort" + comfort_temperature).
CONF_TARGET_VIA: Final = "target_via"
TARGET_VIA_MODES: Final = ["auto", "setpoint", "comfort_temperature"]
CONF_SYNC_VERIFY_DELAY: Final = "sync_verify_delay"
CONF_SYNC_MAX_RETRIES: Final = "sync_max_retries"
CONF_FOLLOW_TRV: Final = "follow_trv_changes"
CONF_NOTIFY: Final = "notify_on_failure"

# --- Lüften & Benachrichtigung (v0.2) ---
CONF_ROOM_TYPE: Final = "room_type"
# Bauart des Raums: bestimmt, wie kalt die kälteste Wandstelle wird (fRsi).
# "auto" = wie die Wohnung (Gebäudetyp).
CONF_WALL: Final = "wall"
WALL_OPTIONS: Final = ["auto", "corner", "wall", "interior"]
WALL_FRSI: Final = {"corner": 0.62, "wall": 0.70, "interior": 0.82}
CONF_WEATHER: Final = "weather_entity"
CONF_OUTDOOR_TEMP: Final = "outdoor_temp_entity"
CONF_OUTDOOR_HUMIDITY: Final = "outdoor_humidity_entity"  # eigene Außenfeuchte (D#122, z. B. Ecowitt)
CONF_NOTIFY_TARGETS: Final = "notify_targets"
CONF_TTS_TARGETS: Final = "tts_targets"
CONF_QUIET_START: Final = "quiet_start"
CONF_QUIET_END: Final = "quiet_end"
CONF_LEARN_SHIFT: Final = "learn_shift"  # Schichtdienst: Tagschlaf mitlernen
CONF_QUIET_SETBACK: Final = "quiet_setback"  # Ruhezeit senkt Schlafräume ab
CONF_PREHEAT_MODE: Final = "preheat_mode"  # auto / lead (frühestens X min vorher) / clock (frühestens ab) / off
PREHEAT_MODES: Final = ("auto", "lead", "clock", "off")
CONF_PREHEAT_LEAD: Final = "preheat_lead_min"  # Minuten vor dem Zeitfenster (lead)
CONF_PREHEAT_NOT_BEFORE: Final = "preheat_not_before"  # "HH:MM" (clock)
CONF_VACATION_KM: Final = "vacation_km"  # ab dieser Entfernung gilt Urlaub automatisch (0 = aus)
CONF_VACATION_HOURS: Final = "vacation_hours"  # … und erst nach so vielen Stunden
CONF_ROOM_PERSONS: Final = "room_persons"  # person.*, die diesen Raum nutzen (leer = alle)
CONF_QUIET_MODE: Final = "quiet_mode"  # je Raum: auto (nach Raumtyp) / on / off
QUIET_MODES: Final = ("auto", "on", "off")
CONF_NIGHT_LEVEL: Final = "night_level"  # Ziel der Nachtabsenkung: short / long / frost
NIGHT_LEVELS: Final = ("short", "long", "frost")
CONF_REPEAT_MINUTES: Final = "repeat_minutes"
CONF_LONG_AIRING: Final = "long_airing_minutes"  # ab so vielen Minuten Dauerlüftung still
CONF_LONG_AIRING_REMIND: Final = "long_airing_remind"  # eine stille Erinnerung danach (0 = aus)
# Lüften gewollt, solange ein Gerät läuft (z. B. Crosstrainer, Dunstabzug): keine Schließ-Hinweise
CONF_AIRING_ACTIVITY: Final = "airing_activity"
CONF_AIRING_ACTIVITY_W: Final = "airing_activity_watts"
CONF_AIRING_ACTIVITY_AFTER: Final = "airing_activity_after"
CONF_AIRING_WINDOWS: Final = "airing_windows"  # [{days:[0..6], start:"HH:MM", end:"HH:MM", quiet:bool}]
CONF_LEARN_AIRING: Final = "learn_airing"  # gewohntes Lüften erkennen
CONF_AIRING_MIN_MINUTES: Final = "airing_min_minutes"  # Mindestdauer Lüften (0 = automatisch)
# Wie weit der Schimmelschutz über den Wunsch anheben darf. Heizen löst kein
# Feuchteproblem – ohne Deckel fordert die Rechnung in kalten Nächten 24–25 °C.
CONF_MOLD_CAP: Final = "mold_cap"
MOLD_CAP_MAX: Final = 6.0
CONF_MOLD_MODE: Final = "mold_mode"
CONF_COOLING: Final = "cooling"
CONF_COOL_SETPOINT: Final = "cool_setpoint"  # ab dieser Temperatur kühlt die Klimaanlage
CONF_AC_MIN_ON: Final = "ac_min_on"  # Mindestlaufzeit der Klimaanlage in Minuten
CONF_AC_MIN_OFF: Final = "ac_min_off"  # Mindestpause der Klimaanlage in Minuten
CONF_AC_HEAT: Final = "ac_heat"  # Klimaanlage auch zum Heizen nutzen
CONF_AC_COP: Final = "ac_cop"  # Jahresarbeitszahl der Klimaanlage als Wärmepumpe
CONF_GAS_PRICE: Final = "gas_price"  # Gaspreis in €/kWh für den Quellenvergleich
CONF_ELECTRIC_PRICE: Final = "electric_price"  # Strompreis in €/kWh, wenn der Zähler Gas/Fernwärme misst
CONF_SCHEDULE_ENTITY: Final = "schedule_entity"  # HA-Zeitplan-Helfer (schedule.*) statt eigener Zeitfenster
CONF_HYSTERESIS_K: Final = "hysteresis_k"  # Breite der Hysterese in K (Regelart „hysteresis“)
CONF_SCHEDULE_FALLBACK: Final = "schedule_fallback"  # außerhalb der Zeitfenster: wish/short/long/frost
MOLD_MODES: Final = ("strict", "wish", "off")
SCHEDULE_FALLBACKS: Final = ("wish", "short", "long", "frost")
CONF_GUESTS_ROOMS: Final = "guests_rooms"  # Räume, für die „Gäste da" gilt (leer = alle)
CONF_FAST_POLL: Final = "fast_poll"  # Thermostat alle 2 min aktiv abfragen (träge Geräte)
CONF_OVERRIDE_MINUTES: Final = "override_minutes"
CONF_AIRING_OCCUPIED_ONLY: Final = "airing_occupied_only"  # nur erinnern, wenn der Raum belegt war  # Zeitplan so lange pausieren, wenn jemand von Hand stellt
CONF_COMFORT_TEMP: Final = "comfort_temperature"
CONF_FROST_TEMP: Final = "frost_temperature"
FROST_TEMP_DEFAULT: Final = 5.0
NOTIFY_ACTION_EVENT: Final = "mobile_app_notification_action"
EVENT_RAUMKLIMA: Final = "raumklima_event"
ROOM_TYPE_OPTIONS: Final = [
    "living",
    "kitchen",
    "bedroom",
    "bathroom",
    "children",
    "office",
    "guest",
    "hallway",
    "gym",
    "rarely_used",
]

# --- Zentrale „Allgemein“ (v0.3) ---
CONF_STORM_WARNING: Final = "storm_warning"
CONF_STORM_GUST: Final = "storm_gust_kmh"
CONF_STORM_RAIN: Final = "storm_rain_mm"
CONF_NOTIFY_PRESENT_ONLY: Final = "notify_present_only"  # Lüfthinweise nur an anwesende Personen
CONF_RECIPIENTS: Final = "recipients"  # {"notify.x": [Nachrichtenarten]}
CONF_TTS: Final = "tts"  # {"notify.alexa_x": [Nachrichtenarten]}
CONF_RESIDENTS: Final = "residents"  # person.*
CONF_ZONE: Final = "zone"  # zone.* der Wohnung
CONF_AWAY_DELAY: Final = "away_delay"  # min
CONF_LONG_AWAY_HOURS: Final = "long_away_hours"  # h
CONF_LATITUDE: Final = "latitude"  # je Wohnung: Koordinaten für den Sonnenstand
CONF_LONGITUDE: Final = "longitude"
CONF_WORK_ZONES: Final = "work_zones"  # zone.* die als Arbeitsplatz gelten
CONF_WORK_ZONE_MINUTES: Final = "work_zone_minutes"  # min dort, bevor „definitiv weg“ gilt
CONF_PREHEAT_KM: Final = "preheat_km"
CONF_PREHEAT_ETA_KM: Final = "preheat_eta_km"  # max. Entfernung für Vorheizen nach Ankunftszeit, 0 = aus
CONF_BUILDING: Final = "building_type"  # unrenovated / renovated / new
CONF_SEASON_MODE: Final = "season_mode"
# Optik: „auto" folgt dem Theme des Nutzers (hass.themes.darkMode), sonst erzwingt der Wert.
CONF_LOOK_DARK: Final = "look_dark"
CONF_SCHEDULE_BUTTON: Final = "schedule_button"  # #138: Uhr-Symbol in den Karten dieses Raums
CONF_SCHEDULE_USERS: Final = "schedule_users"  # #138: auch Benutzer ohne Admin-Rechte dürfen Zeitfenster ändern
CONF_DEBUG_LOG: Final = "debug_log"
CONF_SHOW_BATTERY: Final = "show_battery"  # Batterie in den Raumkarten: nur schwache oder immer
SHOW_BATTERY_MODES: Final = ["low", "always"]
LOOK_DARK_MODES: Final = ["auto", "on", "off"]  # auto / always / pause
CONF_SEASON_START: Final = "season_start"  # "10-01"
CONF_SEASON_END: Final = "season_end"  # "04-30"
CONF_HEATING_LIMIT: Final = "heating_limit"  # °C Tagesmittel
CONF_COLD_SNAP_TEMP: Final = "cold_snap_temp"
CONF_FROST_FLOOR: Final = "frost_floor"
CONF_VALVE_CARE: Final = "valve_care"
CONF_HOME_OFFICE_FROM: Final = "home_office_from"  # Homeoffice-Fenster: von
CONF_HOME_OFFICE_TO: Final = "home_office_to"  # Homeoffice-Fenster: bis
CONF_HOME_OFFICE_ROOMS: Final = "home_office_rooms"  # Räume (leer = alle mit Thermostat)
CONF_HOME_OFFICE_CHECK: Final = "home_office_check"  # Kalender-Homeoffice nur, wenn jemand da ist
CONF_HOME_OFFICE_CHECK_KM: Final = "home_office_check_km"  # … und alle weiter als so viele km weg sind
CONF_HOME_OFFICE_CHECK_MINUTES: Final = "home_office_check_minutes"  # … und das schon so viele Minuten
CONF_NIGHT_ENTITY: Final = "night_entity"  # HA-Schalter, der die Nachtruhe schaltet
CONF_HOME_OFFICE_ENTITY: Final = "home_office_entity"  # HA-Schalter, der Homeoffice schaltet
CONF_PRESENCE_TARGET: Final = "presence_target"  # °C, solange jemand im Raum ist (0 = aus)
CONF_PRESENCE_DELAY: Final = "presence_delay_min"  # Wartezeit, bis die Anwesenheits-Temperatur gilt
CONF_PRESENCE_RELEASE: Final = "presence_release_min"  # so lange ohne Belegung, dann wieder der Wert von vorher
CONF_PRESENCE_PIR: Final = "presence_pir"  # Bewegungsmelder (PIR) zählen für die Anwesenheits-Temperatur
CONF_PRESENCE_LEARN: Final = "presence_learn"  # vor gelernten Belegungszeiten vorwärmen
CONF_PRESENCE_LIGHTS: Final = "presence_lights"  # Lampen, deren „an“ als Anwesenheit im Raum zählt
PRESENCE_PREHEAT_GRACE: Final = 30  # min: so lange nach dem gelernten Beginn wird auf jemanden gewartet
PRESENCE_PREHEAT_DEFAULT: Final = 30  # min Vorlauf, solange die Aufheizzeit noch nicht gelernt ist
CONF_CALENDAR: Final = "calendar_entity"  # Termine wie „Urlaub“ / „Homeoffice“
CONF_CALENDAR_AWAY: Final = "calendar_away_words"
CONF_CALENDAR_HOME: Final = "calendar_home_words"
CONF_SCHOOL_CALENDAR: Final = "school_calendar_entity"  # Ganztägige Schulferien-Termine
CONF_PLAN_SELECTOR: Final = "plan_selector"  # Plan-Umschalter (input_select/select/input_boolean) – Issue #52
CONF_SCHEDULE_BY_PLAN: Final = "schedule_by_plan"  # je Raum: Planwert → Zeitplan-Quelle
PLAN_OWN: Final = "own"  # eigene Zeitfenster des Raums
PLAN_ALWAYS: Final = "always"  # ganztägig Zeitfenster (Wunschtemperatur)
PLAN_NEVER: Final = "never"  # kein Zeitfenster (es gilt „außerhalb der Zeitfenster“)
CONF_SCHOOL_SHIFT: Final = "school_shift_minutes"  # Morgen-Zeitfenster später starten
CONF_FROST_NIGHT: Final = "frost_night"  # in Frostnächten weniger absenken
CONF_SOLAR: Final = "solar_gain"  # pro Raum: Sonne heizt mit
CONF_SOLAR_FACADE: Final = "solar_facade"  # pro Raum: Fassade für den Sonnenabzug ("" = nur Vorhersage)
SOLAR_FACADE_OPTIONS: Final = ["", "N", "NO", "O", "SO", "S", "SW", "W", "NW"]
# Verschattung: Rollläden/Jalousien fahren bei Sonne herunter, nachts zu oder morgens auf.
CONF_SHADING_COVERS: Final = "shading_covers"
CONF_SHADING_MODE: Final = "shading_mode"  # off / advise / auto
CONF_SHADING_POSITION: Final = "shading_position"  # % geschlossen
CONF_SHADING_MIN_TEMP: Final = "shading_min_temp"  # °C Raumtemperatur, ab der geschlossen wird
CONF_SHADING_OUTDOOR_MIN: Final = "shading_outdoor_min"  # °C außen, ab der geschlossen wird
CONF_SHADING_NIGHT: Final = "shading_night"  # nachts schließen
CONF_SHADING_MANUAL_MINUTES: Final = "shading_manual_minutes"  # Handbedienung pausiert Automatik
SHADING_MODES: Final = ("off", "advise", "auto")
SHADING_INTERVAL: Final = 300  # s
SHADING_SETTLE_SECONDS: Final = 90  # s, in denen eine Fahrt nicht als Handbedienung gilt
# Fußbodenheizung: eigene Charakteristik statt TRV-Logik, optional Vor-/Rücklauf.
CONF_FLOOR_HEATING: Final = "floor_heating"
CONF_FLOOR_SUPPLY: Final = "floor_supply"
CONF_FLOOR_RETURN: Final = "floor_return"
CONF_FLOOR_MAX_TEMP: Final = "floor_max_temp"
CONF_FLOOR_MIN_TEMP: Final = "floor_min_temp"
CONF_FLOOR_BAND: Final = "floor_band"
CONF_FLOOR_CYCLE_MIN: Final = "floor_cycle_min"
CONF_FLOOR_LEAD_MIN: Final = "floor_lead_min"
CONF_FLOOR_FLOW_MIN: Final = "floor_flow_min"
# Ventilsteuerung: Stellglied (number) direkt fahren statt nur Sollwert am Thermostat.
CONF_VALVE_CONTROL: Final = "valve_control"  # off / auto / on
VALVE_MIN_STEP: Final = 5.0  # % – kleinere Änderungen der Ventilöffnung werden nicht gefunkt
VALVE_CONTROL_MODES: Final = ("off", "auto", "on")
CONF_LIGHTS: Final = "signal_lights"  # pro Raum: Lampen, die Lüft-Hinweise anzeigen
CONF_LIGHT_SIGNALS: Final = "light_signals"  # welche Hinweise blinken
LIGHT_SIGNALS: Final = ["open", "close", "done", "problem"]
DEFAULT_LIGHT_SIGNALS: Final = ["open", "close"]
CONF_PRESENCE: Final = "presence_sensors"  # pro Raum: Präsenz-/Bewegungsmelder
CONF_PRESENCE_KIND: Final = "presence_kind"  # auto / mmwave / pir
CONF_ROOM_ECO: Final = "room_eco"  # leeren Raum absenken: auto / on / off
CONF_EXT_HEAT: Final = "external_heat_entity"  # pro Raum: Kamin/Holzofen brennt (Schalter/Helfer, #83)
CONF_EXT_HEAT_AFTER: Final = "external_heat_after"  # min Nachlauf, nachdem der Ofen aus ist
EXT_HEAT_AFTER: Final = 30.0
CONF_ROOM_ECO_AFTER: Final = "room_eco_after"  # min leer, bevor abgesenkt wird
CONF_ROOM_ECO_DROP: Final = "room_eco_drop"  # °C weniger
CONF_HOME_SENSORS: Final = "home_sensors"
CONF_PRESENCE_SOURCE: Final = "presence_source"  # Zentrale: „zu Hause“ über GPS, WLAN/Router oder beides (#79)
PRESENCE_SOURCE_BOTH: Final = "both"
PRESENCE_SOURCE_GPS: Final = "gps"
PRESENCE_SOURCE_WIFI: Final = "wifi"
PRESENCE_SOURCES: Final = [PRESENCE_SOURCE_BOTH, PRESENCE_SOURCE_GPS, PRESENCE_SOURCE_WIFI]
CONF_PRESENCE_OFF: Final = "presence_off"  # Zentrale: welche Melder zählen für „jemand da“ (mmwave / all / off)
PRESENCE_KINDS: Final = ["auto", "mmwave", "pir"]
ROOM_ECO_MODES: Final = ["auto", "on", "off"]
HOME_SENSOR_MODES: Final = ["mmwave", "all", "off"]
# pro Raum
CONF_SETBACK_SHORT: Final = "setback_short"
CONF_SETBACK_LONG: Final = "setback_long"
CONF_NIGHT_AIRING: Final = "night_airing"
CONF_VIRTUAL_WINDOW: Final = "virtual_window"
CONF_NIGHT_START: Final = "night_start"
CONF_NIGHT_END: Final = "night_end"
CONF_NIGHT_ALARM: Final = "night_alarm_temp"
# Zeitpläne und Boost (pro Raum)
CONF_SCHEDULE_FROM: Final = "schedule_from"  # Zeitplan eines anderen Raums übernehmen
CONF_SCHEDULES: Final = "schedules"  # Liste: {days: [0..6], start: "HH:MM", end: "HH:MM", temperature: °C}
CONF_BOOST_TEMP: Final = "boost_temperature"  # Zusatz zur Wunschtemperatur in K
CONF_BOOST_MINUTES: Final = "boost_minutes"  # Dauer eines Boosts in Minuten
CONF_PARTY_MEMBER: Final = "party_member"  # Raum macht beim Party-Modus der Wohnung mit (#118)
CONF_PARTY_TEMP: Final = "party_temperature"  # Temperatur im Party-Modus (°C, wärmer oder kühler)
CONF_PARTY_HOURS: Final = "party_hours"  # Dauer des Party-Modus in Stunden
SCHEDULE_MAX: Final = 30  # Zeitfenster je Raum (die Karte begrenzt nicht – Grenze nur gegen Unsinn)
SCHEDULE_TEMP_MIN: Final = 5.0
SCHEDULE_TEMP_MAX: Final = 30.0
BOOST_TEMP_MIN: Final = 0.5
BOOST_TEMP_MAX: Final = 5.0
BOOST_MINUTES_MIN: Final = 5
BOOST_MINUTES_MAX: Final = 240
PREHEAT_MARGIN_MINUTES: Final = 10  # Puffer, damit es pünktlich warm ist

BUILDING_TYPES: Final = ["unrenovated", "renovated", "new"]
SEASON_MODES: Final = ["auto", "always", "pause"]

# Nachrichtenarten
KIND_VENT_OPEN: Final = "vent_open"
KIND_VENT_CLOSE: Final = "vent_close"
KIND_TOO_COLD: Final = "too_cold"
KIND_VENT_DONE: Final = "vent_done"
KIND_WINDOW_AWAY: Final = "window_away"
KIND_WINDOW_CLOSED: Final = "window_closed"  # Fenster wieder zu – Rückmeldung für Abwesende (#107)
KIND_PRESENCE: Final = "presence"
KIND_SEASON: Final = "season"
KIND_TRV_FAILURE: Final = "trv_failure"
KIND_HEALTH: Final = "health"
KIND_REPORT: Final = "report"
KIND_STORM: Final = "storm"  # Sturm/Starkregen bei offenem Fenster
KIND_MOISTURE: Final = "moisture"  # Feuchtequelle im Raum (Wäsche, Duschen)
KIND_LIVE: Final = "live"  # Lüft-Countdown als Live-Aktivität (nur Handy-App)
KINDS: Final = [
    KIND_VENT_OPEN,
    KIND_VENT_CLOSE,
    KIND_TOO_COLD,
    KIND_VENT_DONE,
    KIND_WINDOW_AWAY,
    KIND_WINDOW_CLOSED,
    KIND_PRESENCE,
    KIND_SEASON,
    KIND_TRV_FAILURE,
    KIND_HEALTH,
    KIND_REPORT,
    KIND_STORM,
    KIND_MOISTURE,
    KIND_LIVE,
]
DEFAULT_PUSH_KINDS: Final = [k for k in KINDS if k not in (KIND_PRESENCE, KIND_LIVE)]
DEFAULT_TTS_KINDS: Final = [KIND_TOO_COLD]
# Diese kommen auch in der Ruhezeit (Push laut)
# Hinweise, die nur anwesende Personen betreffen (nur an sie gesendet)
PRESENT_ONLY_KINDS: Final = (KIND_VENT_OPEN, KIND_VENT_CLOSE, KIND_VENT_DONE)
URGENT_KINDS: Final = (KIND_TOO_COLD, KIND_WINDOW_AWAY, KIND_TRV_FAILURE, KIND_STORM)
# Lüfthinweise hängen an der Uhr: nachts weckt niemand gern, um zu lüften. Gilt zusätzlich
# zur Ruhezeit – „Raum kühlt aus", Frost und Gerätefehler sind davon nicht betroffen.
VENT_HINT_KINDS: Final = (KIND_VENT_OPEN, KIND_VENT_CLOSE, KIND_VENT_DONE)
CONF_VENT_FROM: Final = "vent_from"
CONF_VENT_TO: Final = "vent_to"
VENT_FROM_DEFAULT: Final = "08:00:00"
VENT_TO_DEFAULT: Final = "21:00:00"

HUB_DEFAULTS: Final = {
    CONF_STORM_WARNING: True,
    CONF_STORM_GUST: 70.0,
    CONF_STORM_RAIN: 8.0,
    CONF_NOTIFY_PRESENT_ONLY: True,
    CONF_RECIPIENTS: {},
    CONF_TTS: {},
    "quiet_start": "22:00:00",
    "quiet_end": "07:00:00",
    "quiet_end_weekend": "09:00:00",
    CONF_VENT_FROM: VENT_FROM_DEFAULT,
    CONF_VENT_TO: VENT_TO_DEFAULT,
    "learn_times": True,
    CONF_LEARN_SHIFT: False,
    CONF_QUIET_SETBACK: False,
    CONF_NIGHT_LEVEL: "long",
    "name": "",
    "dashboard": "",
    "presence_off": False,
    CONF_PRESENCE_SOURCE: PRESENCE_SOURCE_BOTH,
    "holiday_state": "",
    "sleep_signals": [],
    "repeat_minutes": 5,
    "weather_entity": None,
    "outdoor_temp_entity": None,
    "outdoor_humidity_entity": None,
    "notify_on_failure": True,
    CONF_RESIDENTS: [],
    CONF_ZONE: None,
    CONF_AWAY_DELAY: 30,
    CONF_LONG_AWAY_HOURS: 24,
    CONF_LATITUDE: None,
    CONF_LONGITUDE: None,
    CONF_PREHEAT_KM: 10,
    CONF_PREHEAT_ETA_KM: 150,
    CONF_WORK_ZONES: [],
    CONF_WORK_ZONE_MINUTES: 5,
    CONF_BUILDING: "renovated",
    CONF_SEASON_MODE: "auto",
    CONF_SEASON_START: "10-01",
    CONF_SEASON_END: "04-30",
    CONF_HEATING_LIMIT: 15.0,
    CONF_COLD_SNAP_TEMP: 12.0,
    CONF_FROST_FLOOR: 16.0,
    CONF_VALVE_CARE: True,
    CONF_LOOK_DARK: "auto",
    CONF_SHOW_BATTERY: "low",
    CONF_SCHEDULE_USERS: False,
    CONF_DEBUG_LOG: True,
    CONF_NIGHT_START: "20:00:00",
    CONF_NIGHT_END: "03:00:00",
    CONF_NIGHT_ALARM: 12.0,
    CONF_HOME_OFFICE_FROM: "08:00",
    CONF_HOME_OFFICE_TO: "17:00",
    CONF_HOME_OFFICE_ROOMS: [],
    CONF_HOME_OFFICE_CHECK: True,
    CONF_HOME_OFFICE_CHECK_KM: 1.0,
    CONF_HOME_OFFICE_CHECK_MINUTES: 90,
    CONF_NIGHT_ENTITY: None,
    CONF_HOME_OFFICE_ENTITY: None,
    CONF_CALENDAR: None,
    CONF_CALENDAR_AWAY: "Urlaub, Reise, Dienstreise, verreist, vacation, trip",
    CONF_CALENDAR_HOME: "Homeoffice, Home-Office, zu Hause, home office, wfh",
    CONF_SCHOOL_CALENDAR: None,
    CONF_PLAN_SELECTOR: None,
    CONF_SCHOOL_SHIFT: 60,
    CONF_FROST_NIGHT: True,
    CONF_HOME_SENSORS: "mmwave",
    "report_pdf": ["week", "month", "season"],
    "report_email": None,
    "smtp_notify": None,
    "room_templates": [],
    "annual_cost": None,  # Heizkosten pro Jahr (€) laut Abrechnung – nur für die Euro-Schätzung
    "energy_enabled": False,
    "energy_source": "auto",
    "energy_meter": None,
    "energy_sources": [],
    "energy_buffer_entity": None,
    "energy_buffer_capacity": 0.0,
    "energy_tariff": None,
    "energy_tariff_dynamic": False,
    "energy_price_basis": "gross",
    "energy_vat": 19.0,
    "energy_extra_fee": 0.0,
    "energy_cheap_price": 0.20,
    "energy_preheat_cheap": False,
    "energy_base": 0.0,
    "energy_price": 0.3,
    "energy_factor": 10.0,
    "energy_heat_entity": None,
    "energy_ww_meter": None,
    "energy_ww_heat_entity": None,
    "energy_tariff_fallbacks": [],
    "energy_house_entity": None,
    "energy_grid_entity": None,
    "energy_base_share": "full",
    "energy_meter_scope": "heating",
    "energy_efficiency": 0.0,
    "energy_oil_price": 1.10,
    "energy_oil_factor": 10.0,
    "energy_oil_price_history": [],
    "energy_oil_market_entity": None,
    "energy_oil_winter_liters": 0.0,
    "energy_oil_winter_days": 0,
    "energy_tank_entity": None,
    "energy_tank_capacity": 0.0,
    "energy_tank_min": 20.0,
    "ac_cop": 3.0,
    "gas_price": 0.10,
    "electric_price": 0.0,
    "pv_entity": None,
    "pv_self_use": 0,
    "kinds_version": 2,
}

# Karte (Frontend)
CARD_URL: Final = "/raumklima_static/raumklima-card.js"

# Kalibrierarten
CAL_OFFSET: Final = "offset"
CAL_TARGET: Final = "target"
CAL_NONE: Final = "none"
CALIBRATION_MODES: Final = [CAL_OFFSET, CAL_TARGET, CAL_NONE]
CAL_HYSTERESIS: Final = "hysteresis"  # Ventil ganz auf / ganz zu nach Raumfühler (Issue #54)
# Alle Arten für die Karte – „hysteresis“ gibt es (noch) nicht im Einrichtungsdialog
CALIBRATION_MODES_ALL: Final = [*CALIBRATION_MODES, CAL_HYSTERESIS]

# Wie das TRV ausgeschaltet wird
OFF_AUTO: Final = "auto"
OFF_PRESET: Final = "preset"
OFF_HVAC: Final = "hvac"
OFF_MIN_TEMP: Final = "min_temp"
OFF_SETPOINT: Final = "setpoint"  # fester Sollwert statt Gerätegrenze (#99)
# Integrationen, bei denen „Modus aus“ mehr abschaltet als die Heizung (ViCare: Standby = auch kein
# Warmwasser, #58). „Automatisch“ schaltet dort über die Minimaltemperatur aus.
KEEP_MODE_PLATFORMS: Final = ("vicare",)
OFF_METHODS: Final = [OFF_AUTO, OFF_PRESET, OFF_HVAC, OFF_MIN_TEMP, OFF_SETPOINT]

DEFAULTS: Final = {
    CONF_CALIBRATION_MODE: CAL_OFFSET,
    CONF_FROST_TEMP: FROST_TEMP_DEFAULT,
    CONF_OFF_METHOD: OFF_AUTO,
    "on_preset": "auto_detect",
    CONF_WINDOW_OPEN_DELAY: 10,
    CONF_WINDOW_CLOSE_DELAY: 10,
    CONF_OFFSET_THRESHOLD: 0.3,
    CONF_OFFSET_MIN_INTERVAL: 5,
    CONF_SENSOR_STALE_MINUTES: 60,
    CONF_SENSOR_OFFSET: 0.0,
    CONF_OFF_TEMP: OFF_TEMP_DEFAULT,
    CONF_KEEP_MODE: False,
    CONF_OFFSET_STEADY: False,
    CONF_VIRT_COARSE: False,
    CONF_WINDOW_BUTTON: False,
    CONF_SCHEDULE_BUTTON: False,
    CONF_HIDE_TRV_SENSOR: False,
    CONF_SYNC_VERIFY_DELAY: 20,
    CONF_SYNC_MAX_RETRIES: 5,
    CONF_FOLLOW_TRV: True,
    CONF_NOTIFY: True,
    CONF_SCHEDULES: [],
    CONF_BOOST_TEMP: 2.0,
    CONF_BOOST_MINUTES: 30,
    CONF_PARTY_MEMBER: False,
    CONF_PARTY_TEMP: 19.0,
    CONF_PARTY_HOURS: 4,
    "room_type": "living",
    "quiet_start": "22:00",
    "quiet_end": "07:00",
    "repeat_minutes": 5,
    CONF_LONG_AIRING: 20,
    CONF_LONG_AIRING_REMIND: 90,
    CONF_AIRING_WINDOWS: [],
    CONF_AIRING_ACTIVITY: [],
    CONF_AIRING_ACTIVITY_W: 5,
    CONF_AIRING_ACTIVITY_AFTER: 15,
    CONF_LEARN_AIRING: True,
    CONF_AIRING_MIN_MINUTES: 0,
    CONF_MOLD_MODE: "strict",
    CONF_DEHUMIDIFIER: None,
    CONF_DEHUMIDIFIER_ON: None,
    CONF_DEHUMIDIFIER_OFF: None,
    CONF_DEHUMIDIFIER_DELAY: 0,
    CONF_DEHUMIDIFIER_POWER: None,
    CONF_DEHUMIDIFIER_ENERGY: None,
    CONF_COOLING: False,
    CONF_AC_MIN_ON: 10,
    CONF_AC_MIN_OFF: 10,
    CONF_AC_HEAT: False,
    CONF_COOL_SETPOINT: 26.0,
    CONF_QUIET_MODE: "auto",
    CONF_PREHEAT_MODE: "auto",
    CONF_PREHEAT_LEAD: 90,
    CONF_PREHEAT_NOT_BEFORE: "05:00",
    CONF_VACATION_KM: 0,
    CONF_VACATION_HOURS: 12,
    CONF_ROOM_PERSONS: [],
    CONF_SCHEDULE_FALLBACK: "wish",
    CONF_SCHEDULE_ENTITY: None,
    CONF_SCHEDULE_BY_PLAN: {},
    CONF_HYSTERESIS_K: 0.5,
    CONF_GUESTS_ROOMS: [],
    CONF_FAST_POLL: False,
    CONF_OVERRIDE_MINUTES: 120,
    CONF_PRESENCE_TARGET: 0.0,
    CONF_HEAT_SOURCES: [],
    CONF_ROOM_SENSORS: [],
    CONF_BOOST_SOURCES: "selected",
    CONF_PRESENCE_DELAY: 5.0,
    CONF_PRESENCE_RELEASE: 5.0,
    CONF_PRESENCE_PIR: False,
    CONF_PRESENCE_LEARN: True,
    CONF_PRESENCE_LIGHTS: [],
    CONF_AIRING_OCCUPIED_ONLY: True,
    CONF_SHADING_MODE: "off",
    CONF_SHADING_POSITION: 20,
    CONF_SHADING_MIN_TEMP: 22.0,
    CONF_SHADING_OUTDOOR_MIN: 18.0,
    CONF_SHADING_NIGHT: False,
    CONF_SHADING_MANUAL_MINUTES: 120,
    CONF_FLOOR_HEATING: False,
    CONF_FLOOR_SUPPLY: "",
    CONF_FLOOR_RETURN: "",
    CONF_FLOOR_MAX_TEMP: 27.0,
    CONF_FLOOR_MIN_TEMP: 18.0,
    CONF_FLOOR_BAND: 1.0,
    CONF_FLOOR_CYCLE_MIN: 30,
    CONF_FLOOR_LEAD_MIN: 60,
    CONF_FLOOR_FLOW_MIN: 5.0,
    CONF_VALVE_CONTROL: "off",
}

# Feste Grenzen
OFFSET_MIN: Final = -10.0
OFFSET_MAX: Final = 10.0
OFFSET_STEP: Final = 0.1
OFFSET_MATCH_TOLERANCE: Final = 0.15
# Höchster Abgleich, den ein Gerätefühler auslösen darf (Zusatz-Thermostat, Issue #38).
SETPOINT_SHIFT_LIMIT: Final = 2.0
SETPOINT_MATCH_TOLERANCE: Final = 0.25
# Größter Abgleich zwischen Thermostat- und Raumfühler. Ein Sollwert darf höchstens so weit über dem Ziel liegen.
SHIFT_MAX_K: Final = 4.0
MAX_SENSOR_JUMP: Final = 3.0  # °C – größere Sprünge gelten als Ausreißer
SENSOR_JUMP_WINDOW: Final = 300  # s
RECONCILE_INTERVAL: Final = 600  # s – regelmäßiger Abgleich
CALIBRATION_INTERVAL: Final = 600  # s
SLOW_RETRY_INTERVAL: Final = 300  # s – nach max. Versuchen weiter alle 5 min
PRESET_GRACE_SECONDS: Final = 60  # s – Sollwert-Änderungen nach Preset-Wechsel ignorieren

# Bevorzugte "an"-Presets (Reihenfolge). "on" fehlt: beim Tuya TRV602Z bedeutet es
# "Ventil dauerhaft offen" (gemessen 100 %) – dort regelt "comfort" über comfort_temperature.
ON_PRESET_CANDIDATES: Final = ["manual", "heat", "eco", "comfort", "none"]
ON_PRESET_AVOID: Final = ["on", "off", "antifrost", "auto", "boost", "holiday", "away"]
CONF_ON_PRESET: Final = "on_preset"

# Womit der Bericht „Wärmemenge" misst. Ohne Ventilstellung (z. B. Livisi VRCC, Homematic
# ohne Positionssensor) ist die Ventilöffnung unbekannt – dann zählen Gradstunden.
# Wie lange darf das Thermostat schweigen, ohne als ausgefallen zu gelten?
# 0 = automatisch (aus den beobachteten Funkpausen gelernt), sonst Minuten.
CONF_TRV_INTERVAL: Final = "trv_interval"
TRV_INTERVAL_OPTIONS = [0, 1, 5, 15, 30]

# CO₂-Grenze je Raum. 1000 ppm (Pettenkofer) ist für einen Wohnraum mit mehreren Personen zu
# streng: dort liegt man abends dauerhaft darüber und bekommt die Erinnerung im 30-Minuten-Takt.
CONF_CO2_LIMIT: Final = "co2_limit"
CO2_LIMIT_OPTIONS = [800, 1000, 1200, 1500]
CO2_LIMIT_DEFAULT: Final = 1000

# Wie oft darf dieselbe wiederkehrende Meldung pro Raum und Tag kommen? (0 = unbegrenzt)
# Betrifft nur Sorten, die sich wiederholen, ohne dass etwas Neues passiert – „Fenster schließen"
# und „Luft ausgetauscht" hängen an einer echten Fensteröffnung und bleiben ungedeckelt.
CONF_NOTIFY_CAP: Final = "notify_cap"
NOTIFY_CAP_OPTIONS = [0, 2, 3, 5, 10]
NOTIFY_CAP_DEFAULT: Final = 3
NOTIFY_CAPPED_KINDS: Final = (KIND_VENT_OPEN, KIND_WINDOW_AWAY)

CONF_SMTP_NOTIFY: Final = "smtp_notify"
CONF_REPORT_METRIC: Final = "report_metric"
CONF_ENERGY_ENABLED: Final = "energy_enabled"
CONF_ENERGY_METER: Final = "energy_meter"
CONF_ENERGY_SOURCES: Final = "energy_sources"  # weitere Wärmequellen (Liste)
CONF_ENERGY_BUFFER_ENTITY: Final = "energy_buffer_entity"  # Pufferspeicher, nur Anzeige
CONF_ENERGY_BUFFER_CAPACITY: Final = "energy_buffer_capacity"  # kWh
CONF_ENERGY_TARIFF: Final = "energy_tariff"
CONF_ENERGY_TARIFF_DYNAMIC: Final = "energy_tariff_dynamic"
CONF_ENERGY_PRICE_BASIS: Final = "energy_price_basis"
CONF_ENERGY_VAT: Final = "energy_vat"
CONF_ENERGY_EXTRA_FEE: Final = "energy_extra_fee"
CONF_ENERGY_CHEAP_PRICE: Final = "energy_cheap_price"
CONF_ENERGY_PREHEAT_CHEAP: Final = "energy_preheat_cheap"
CONF_ENERGY_BASE: Final = "energy_base"
CONF_ENERGY_PRICE: Final = "energy_price"
CONF_PV_ENTITY: Final = "pv_entity"
CONF_ENERGY_SOURCE: Final = "energy_source"
CONF_ENERGY_FACTOR: Final = "energy_factor"
CONF_ENERGY_HEAT_ENTITY: Final = "energy_heat_entity"
CONF_ENERGY_EFFICIENCY: Final = "energy_efficiency"
CONF_ENERGY_OIL_PRICE: Final = "energy_oil_price"
CONF_ENERGY_OIL_FACTOR: Final = "energy_oil_factor"
CONF_ENERGY_OIL_PRICE_HISTORY: Final = "energy_oil_price_history"
CONF_ENERGY_OIL_MARKET: Final = "energy_oil_market_entity"
CONF_ENERGY_OIL_WINTER_LITERS: Final = "energy_oil_winter_liters"
CONF_ENERGY_OIL_WINTER_DAYS: Final = "energy_oil_winter_days"
CONF_ENERGY_TANK_ENTITY: Final = "energy_tank_entity"
CONF_ENERGY_TANK_CAPACITY: Final = "energy_tank_capacity"
CONF_ENERGY_TANK_MIN: Final = "energy_tank_min"
CONF_PV_SELF_USE: Final = "pv_self_use"
CONF_ENERGY_WW_METER: Final = "energy_ww_meter"  # Zähler (Strom/Gas) nur für Warmwasser
CONF_ENERGY_WW_HEAT: Final = "energy_ww_heat_entity"  # erzeugte Warmwasser-Wärme (Wärmepumpe)
CONF_ENERGY_TARIFF_FALLBACKS: Final = "energy_tariff_fallbacks"  # Reserve-Preisquellen in Reihenfolge
CONF_ENERGY_HOUSE: Final = "energy_house_entity"  # Hausverbrauch gesamt (kWh)
CONF_ENERGY_GRID: Final = "energy_grid_entity"  # Strombezug aus dem Netz (kWh)
CONF_ENERGY_METER_SCOPE: Final = "energy_meter_scope"  # heating = nur Heizung, total = Heizung + Warmwasser
ENERGY_METER_SCOPES: Final = ("heating", "total")
CONF_ENERGY_BATT_IN: Final = "energy_battery_in_entity"  # Akku geladen gesamt (kWh)
CONF_ENERGY_BATT_OUT: Final = "energy_battery_out_entity"  # Akku entladen gesamt (kWh)
CONF_ENERGY_FEED: Final = "energy_feed_entity"  # Einspeisung ins Netz gesamt (kWh)
CONF_ENERGY_HEAT_ELEC: Final = "energy_heat_elec_entity"  # Strom fürs Heizen laut Wärmepumpe (kWh)
CONF_ENERGY_CMP_GAS: Final = "energy_compare_gas"  # Vergleich: Gaspreis €/kWh
CONF_ENERGY_CMP_OIL: Final = "energy_compare_oil"  # Vergleich: Heizölpreis €/L
CONF_ENERGY_FEED_PRICE: Final = "energy_feed_price"  # Einspeisevergütung €/kWh
CONF_ENERGY_CMP_POWER: Final = "energy_compare_power"  # Vergleich: Strompreis €/kWh für eine Wärmepumpe
CONF_ENERGY_BASE_SHARE: Final = "energy_base_share"  # Grundgebühr: full = ganz Heizung, usage = nach Anteil
ENERGY_BASE_SHARES: Final = ("full", "usage")
ENERGY_SOURCES: Final = ("auto", "electric", "gas", "heatpump", "district", "oil")
ENERGY_SOURCE_TYPES: Final = ("gas", "oil", "electric", "heatpump", "district", "wood", "solar", "other")
ENERGY_SOURCE_BASES: Final = ("input", "heat")
REPORT_METRICS: Final = ["auto", "valve", "deficit", "hours"]  # auto = Ventil, sonst Gradstunden
REPORT_METRIC_DEFAULT: Final = "auto"
ON_PRESET_AUTO: Final = "auto_detect"

# Zustände
INVALID_STATES: Final = ("unavailable", "unknown", None)

STATUS_HEATING: Final = "heating"
STATUS_IDLE: Final = "idle"
STATUS_WAIT: Final = "waiting"  # will heizen, Thermostat meldet aber noch nichts
WAIT_GAP: Final = 0.5  # K unter dem Ziel, ab denen „idle“ als „wartet auf Wärme“ gilt
STATUS_WINDOW: Final = "window_open"
STATUS_OFF: Final = "off"
STATUS_OFF_TRV: Final = "off_trv"  # aus, weil das Thermostat selbst abgeschaltet hat
STATUS_SENSOR: Final = "sensor_unavailable"
STATUS_TRV: Final = "trv_unavailable"
STATUS_MONITOR: Final = "monitor"
# Ab dieser Ventilöffnung gilt der Raum als heizend, auch wenn das Gerät hvac_action: idle meldet (HmIP).
VALVE_HEATING_MIN: Final = 5.0
# Gerät heizt, obwohl der Raum schon warm ist (tado regelt nach dem Fühler am Heizkörper):
# ab so viel über dem Ziel stellt Raumklima den Sollwert am Gerät um OVERHEAT_TRIM_K zurück,
# bis der Raum wieder am Ziel ist.
OVERHEAT_TRIM_AT: Final = 0.5
OVERHEAT_TRIM_K: Final = 1.0
OFFSET_DEAD_K: Final = 3.0  # so weit muss der Offset gewandert sein, bevor „wirkt nicht“ geprüft wird
# Abgleich angehalten (#140): so oft wird mit einem einzelnen Schritt nachgesehen, ob der Offset doch wirkt.
# Ohne Wirkung wird der Schritt zurückgenommen und die Pause verdoppelt.
OFFSET_TRIAL_MIN: Final = 60
OFFSET_TRIAL_MAX_MIN: Final = 24 * 60
OFFSET_TRIAL_STEP_K: Final = 1.0  # kleinere Schritte gehen im Messrauschen unter
SIBLING_ECHO_MINUTES: Final = 15  # Sollwert eines Zusatz-Thermostats, der am Hauptgerät zurückkommt (tado-Raumabgleich)
EXTRA_SETPOINT_HOLD_MIN: Final = 30  # Zusatz-Thermostat: Ein-Stufen-Wackler so lange nicht senden
# Ventilstellung gilt als veraltet, wenn ihr Sensor so lange nichts gemeldet hat (Gerät stumm,
# Batterie leer) – sonst zeigte ein toter Stellantrieb tagelang „heizt mit 25 %“.
VALVE_STALE_MINUTES: Final = 180.0
HEAT_FLOW_BASE: Final = 35.0  # °C Vorlauf ohne Anforderung
HEAT_FLOW_MAX: Final = 55.0  # °C Obergrenze der Anforderung
HEAT_FLOW_PER_K: Final = 5.0  # °C Vorlauf je K summarischer Raumlücke
HEAT_DEMAND_MIN: Final = 0.2  # K, ab wann ein Raum als fordernd zählt
STATUS_SEASON: Final = "season_off"
STATUS_EXT_HEAT: Final = "external_heat"  # Kamin/Holzofen heizt (#83)
STATUS_SETBACK: Final = "setback"
STATUS_NIGHT: Final = "night_airing"
STATUSES: Final = [
    STATUS_HEATING,
    STATUS_IDLE,
    STATUS_WAIT,
    STATUS_WINDOW,
    STATUS_OFF,
    STATUS_OFF_TRV,
    STATUS_SENSOR,
    STATUS_TRV,
    STATUS_SEASON,
    STATUS_EXT_HEAT,
    STATUS_SETBACK,
    STATUS_NIGHT,
    STATUS_MONITOR,
]

# Warum ein Raum aus ist – für die Anzeige („Aus" ist nicht gleich „Aus")
OFF_SOURCE_USER: Final = "user"  # in Home Assistant abgeschaltet
OFF_SOURCE_TRV: Final = "trv"  # am Thermostat abgeschaltet (Zeitplan, Boost, Drehrad)

SYNC_OK: Final = "ok"
SYNC_PENDING: Final = "pending"
SYNC_FAILED: Final = "failed"
SYNC_STATES: Final = [SYNC_OK, SYNC_PENDING, SYNC_FAILED]
