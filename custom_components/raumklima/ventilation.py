"""Lüftungslogik ohne Home-Assistant-Abhängigkeit (separat testbar).

Grundlagen:
- Lüftdauer nach Außentemperatur, Rückfall auf Monatstabelle (co2online / UBA)
- Mindesttemperatur: Wohnräume 18 °C, Schlafräume/selten genutzt 16 °C (UBA, LAUG)
- Lüften trocknet nur, wenn die absolute Feuchte draußen niedriger ist als drinnen
"""

from __future__ import annotations

from dataclasses import dataclass
import math

from .msg import N_

# Lüftdauer (Minuten) nach Außentemperatur: (obere Grenze °C, Minuten)
DURATION_BY_OUTDOOR = [(0.0, 4), (5.0, 5), (10.0, 10), (15.0, 15), (20.0, 20)]
DURATION_HOT = 30
# Monatstabelle co2online (Jan..Dez)
DURATION_BY_MONTH = [5, 5, 10, 15, 20, 30, 30, 30, 15, 20, 10, 5]

ROOM_TYPES = {
    # typ: (Mindesttemperatur beim Lüften °C, Feuchte-Grenze %)
    "living": (18.0, 70.0),
    "kitchen": (18.0, 70.0),
    "bedroom": (16.0, 70.0),
    "bathroom": (18.0, 75.0),  # nach dem Duschen darf es feuchter sein
    "children": (18.0, 70.0),
    "office": (18.0, 70.0),  # man sitzt dabei – nicht zu weit auskühlen
    "guest": (16.0, 70.0),
    "hallway": (15.0, 70.0),
    "gym": (16.0, 70.0),
    "rarely_used": (16.0, 70.0),
}
DEFAULT_ROOM_TYPE = "living"

# Wunschtemperatur je Raumtyp (UBA-Empfehlungen)
COMFORT_BY_ROOM = {
    "living": 20.0,
    "children": 20.0,
    "kitchen": 19.0,
    "bathroom": 22.0,
    "office": 20.0,  # UBA: Wohnbereich möglichst nicht über 20 °C
    "guest": 18.0,
    "hallway": 18.0,
    "gym": 19.0,
    "bedroom": 17.0,
    "rarely_used": 17.0,
}
MIN_USEFUL_TARGET = 12.0  # darunter gilt ein Sollwert als "aus"-Rest (z. B. 5 °C)

# CO₂ (UBA/Pettenkofer): unter 1000 ppm unbedenklich, 1000–2000 auffällig
CO2_LIMIT = 1000.0  # ab hier „Bitte lüften“
CO2_DONE = 800.0  # darunter ist die Luft beim Lüften ausgetauscht
# Feinstaub PM2,5 in µg/m³: WHO-Zwischenziel 35, „wieder gut“ ab 15
PM25_LIMIT = 35.0
PM25_DONE = 15.0


def comfort_temperature(configured: float | None, room_type: str | None) -> float:
    """Wunschtemperatur: eingestellt oder Standard des Raumtyps."""
    if configured not in (None, "", 0):
        return float(configured)
    return COMFORT_BY_ROOM.get(room_type or DEFAULT_ROOM_TYPE, 20.0)

VENT_OK = "ok"
VENT_PLEASE_OPEN = "please_open"
VENT_AIRING = "airing"
VENT_DONE = "done"
VENT_PLEASE_CLOSE = "please_close"
VENT_TOO_COLD = "too_cold"
VENT_STATES = [VENT_OK, VENT_PLEASE_OPEN, VENT_AIRING, VENT_DONE, VENT_PLEASE_CLOSE, VENT_TOO_COLD]


def dew_point(temp: float | None, rel_humidity: float | None) -> float | None:
    """Taupunkt nach Magnus-Formel (°C)."""
    if temp is None or rel_humidity is None or rel_humidity <= 0:
        return None
    a, b = (17.62, 243.12) if temp >= 0 else (22.46, 272.62)
    gamma = math.log(rel_humidity / 100.0) + a * temp / (b + temp)
    return round(b * gamma / (a - gamma), 1)


def absolute_humidity(temp: float | None, rel_humidity: float | None) -> float | None:
    """Absolute Feuchte in g/m³."""
    if temp is None or rel_humidity is None:
        return None
    sat = 6.112 * math.exp(17.62 * temp / (243.12 + temp))  # hPa
    return round(216.7 * (rel_humidity / 100.0 * sat) / (273.15 + temp), 1)


def recommended_duration(outdoor_temp: float | None, month: int) -> int:
    """Empfohlene Stoßlüft-Dauer in Minuten."""
    if outdoor_temp is not None:
        for limit, minutes in DURATION_BY_OUTDOOR:
            if outdoor_temp < limit:
                return minutes
        return DURATION_HOT
    return DURATION_BY_MONTH[(month - 1) % 12]


# Kürzeste sinnvolle Lüftungsdauer. „Luft ausgetauscht" heißt sonst schon nach zwei Minuten,
# sobald der Fühler frische Luft sieht – ein Fühler nahe am Fenster sieht die aber früher als der Raum.
AIRING_MIN_MINUTES = 4
AIRING_MIN_FACTOR = 0.6


def min_airing_minutes(duration: int) -> int:
    """Kürzeste Lüftungsdauer (Minuten), abhängig von der empfohlenen Dauer.

    Die empfohlene Dauer richtet sich nach der Außentemperatur (kalt = schnellerer Luftwechsel).
    Mindestens 60 % davon – und nie unter vier Minuten.
    """
    return max(AIRING_MIN_MINUTES, round(max(int(duration or 0), 1) * AIRING_MIN_FACTOR))


# Ab diesem Unterschied (g/m³) lohnt Lüften gegen Feuchte. Bei 1,0 kam bei milder, feuchter Luft
# eine Aufforderung, nach der die Feuchte gleich wieder stand (#131).
AIRING_DRY_MARGIN = 1.5
# So lange nach dem Schließen wird geprüft, ob das Lüften gewirkt hat.
AIRING_EFFECT_MINUTES = 30


def airing_effect(before: float | None, at_close: float | None, after: float | None) -> str | None:
    """Hat das Lüften Wasser aus der Luft geholt? (absolute Feuchte in g/m³, #131)

    good  – 30 min nach dem Schließen mindestens 1 g/m³ weniger als vorher
    short – beim Schließen deutlich weniger, aber danach fast wieder so feucht (Wände, Möbel, Dusche)
    none  – kaum Unterschied
    """
    if before is None or after is None:
        return None
    if before - after >= 1.0:
        return "good"
    if at_close is not None and before - at_close >= 1.0:
        return "short"
    return "none"


def airing_dries(indoor_abs: float | None, outdoor_abs: float | None, margin: float = AIRING_DRY_MARGIN) -> bool:
    """Trocknet Lüften den Raum? Ohne Außenwerte: ja (Winterfall)."""
    if indoor_abs is None or outdoor_abs is None:
        return True
    return outdoor_abs + margin < indoor_abs


@dataclass
class VentInput:
    """Momentaufnahme für die Bewertung."""

    window_open: bool
    open_minutes: float
    room_temp: float | None
    temp_at_open: float | None
    humidity: float | None
    humidity_high_minutes: float
    humidity_limit: float
    humidity_hysteresis: float
    min_temp: float
    max_drop: float
    duration: int
    dries: bool
    high_delay_minutes: float = 15.0
    min_minutes: int | None = None  # feste Mindestdauer; None = aus der Empfehlung ableiten
    pm25_high_minutes: float = 0.0  # wie lange Feinstaub schon über der Grenze liegt
    co2: float | None = None
    co2_limit: float = CO2_LIMIT
    co2_done: float = CO2_DONE
    pm25: float | None = None
    pm25_limit: float = PM25_LIMIT
    pm25_done: float = PM25_DONE
    # Für **diesen** Lüftvorgang wurde bereits „Luft ausgetauscht" gemeldet – dann nicht
    # nachträglich zum Schließen mahnen (der Manager setzt das je Fensteröffnung).
    done_reported: bool = False
    # Ab dieser Feuchte ist die Luft beim Lüften noch nicht trocken genug (Bad: 60 %). None =
    # Grenze minus Hysterese wie bisher.
    humid_target: float | None = None


# Ist der Raum beim Lüften noch feucht und trocknet die Außenluft, darf das Fenster länger offen
# bleiben als die Empfehlung nach Außentemperatur – sonst kam im Bad nach dem Duschen „bitte
# schließen“, obwohl die Feuchte noch hoch war. Auskühlen hat weiter Vorrang.
HUMID_AIRING_MAX_MINUTES = 30
BATHROOM_HUMID_TARGET = 60.0


def humid_goal(v: VentInput) -> float:
    """Unter dieser Feuchte gilt die Luft beim Lüften als ausgetauscht."""
    return v.humid_target if v.humid_target is not None else v.humidity_limit - v.humidity_hysteresis


def close_after_minutes(v: VentInput) -> float:
    """Nach so vielen Minuten offen kommt „bitte schließen“ – länger, solange es noch feucht ist."""
    if v.humidity is not None and v.dries and v.humidity >= humid_goal(v):
        return float(max(v.duration, HUMID_AIRING_MAX_MINUTES))
    return float(v.duration)


def evaluate(v: VentInput) -> str:
    """Lüftungszustand bestimmen (Priorität: Auskühlen > Schließen > ...)."""
    if v.window_open:
        if v.room_temp is not None:
            if v.room_temp < v.min_temp:
                return VENT_TOO_COLD
            if v.temp_at_open is not None and v.temp_at_open - v.room_temp >= v.max_drop:
                return VENT_TOO_COLD
        # Zeitgrenze nur, solange wir für diesen Lüftvorgang noch nicht „Luft ausgetauscht"
        # gemeldet haben: sonst kommt eine Minute nach „du kannst schließen" die Mahnung
        # „Fenster schließen" – und danach alle paar Minuten erneut.
        # Solange es noch feucht ist (und draußen trockener), verschiebt sich die Grenze (Bad nach dem Duschen).
        if v.open_minutes >= close_after_minutes(v) and not v.done_reported:
            return VENT_PLEASE_CLOSE
        # Fertig erst, wenn die Luft auch wirklich ausgetauscht ist: Mindestdauer nach
        # Außentemperatur (Empfehlung) UND Feuchte/CO₂ im grünen Bereich.
        minimum = v.min_minutes if v.min_minutes is not None else min_airing_minutes(v.duration)
        if v.open_minutes >= minimum and air_exchanged(v):
            return VENT_DONE
        return VENT_AIRING
    # Feinstaub: erst nach der Verzögerung melden – eine Kerze oder ein Toaster reicht sonst
    if v.pm25 is not None and v.pm25 >= v.pm25_limit and v.pm25_high_minutes >= v.high_delay_minutes:
        return VENT_PLEASE_OPEN
    if v.co2 is not None and v.co2 >= v.co2_limit:
        return VENT_PLEASE_OPEN  # verbrauchte Luft: lüften hilft immer, auch wenn es draußen feucht ist
    if (
        v.humidity is not None
        and v.humidity >= v.humidity_limit
        and v.humidity_high_minutes >= v.high_delay_minutes
        and v.dries
    ):
        return VENT_PLEASE_OPEN
    return VENT_OK


def air_exchanged(v: VentInput) -> bool:
    """Beim Lüften: sind alle vorhandenen Werte (Feuchte, CO₂) wieder gut?"""
    if v.humidity is None and v.co2 is None and v.pm25 is None:
        return False
    if v.humidity is not None and v.humidity >= humid_goal(v):
        return False
    if v.pm25 is not None and v.pm25 >= v.pm25_done:
        return False
    return v.co2 is None or v.co2 < v.co2_done


def vent_reason(v: VentInput) -> str:
    """Warum „Bitte lüften“? „co2“ oder „humidity“."""
    if v.pm25 is not None and v.pm25 >= v.pm25_limit and v.pm25_high_minutes >= v.high_delay_minutes:
        return "pm25"
    return "co2" if v.co2 is not None and v.co2 >= v.co2_limit else "humidity"


def mold_risk(humidity: float | None, room_temp: float | None, high_hours: float) -> bool:
    """Grobe Schimmel-Warnung: dauerhaft > 70 % oder kalter, feuchter Raum."""
    if humidity is None:
        return False
    if humidity >= 70 and high_hours >= 3:
        return True
    return room_temp is not None and room_temp < 16 and humidity >= 65


def in_quiet_hours(hour: int, minute: int, start: str, end: str) -> bool:
    """Liegt die Uhrzeit in den Ruhezeiten (z. B. 22:00–07:00)?"""
    def parse(value: str) -> int:
        h, m = (value or "0:0").split(":")[:2]
        return int(h) * 60 + int(m)

    now = hour * 60 + minute
    s, e = parse(start), parse(end)
    if s == e:
        return False
    return s <= now < e if s < e else now >= s or now < e


def done_text(reason: str | None, humidity_known: bool) -> str | None:
    """Passender Text für „fertig gelüftet" – nach dem Grund der Aufforderung.

    Vorher stand immer die Luftfeuchte da, auch wenn wegen CO₂ gelüftet wurde.
    """
    if reason == "co2":
        return N_("CO₂ wieder {co2} ppm – du kannst schließen.")
    if reason == "pm25":
        return N_("Feinstaub wieder unter {pm25} µg/m³ – du kannst schließen.")
    if humidity_known:
        return None  # Standardtext nennt die Luftfeuchte
    return N_("Die Luft ist wieder frisch – du kannst schließen.")


def open_allowed(occupied: bool | None, has_presence: bool, only_when_occupied: bool) -> bool:
    """Darf „bitte lüften" rausgehen, wenn niemand im Raum ist?

    Mit Präsenzmelder im Raum und eingeschalteter Option: nein, solange der Raum
    nachweislich leer ist. Ohne Melder bleibt es bei der Wohnungs-Anwesenheit.
    """
    if not only_when_occupied or not has_presence:
        return True
    return occupied is not False
