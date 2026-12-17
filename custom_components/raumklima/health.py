"""Gesundheitscheck der Heizung (ohne Home-Assistant-Abhängigkeit, separat testbar)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta

from .msg import sdec, tr

SEV_INFO = "info"
SEV_WARN = "warn"
SEV_ALERT = "alert"

BATTERY_WARN = 20.0
BATTERY_ALERT = 10.0
BATTERY_CLEAR = 25.0  # erst darüber gilt eine gemeldete Batterie wieder als gut (#122: 20 ↔ 19 %)
NOT_WARM_WINDOW = timedelta(hours=2)
NOT_WARM_VALVE = 60.0  # % Ventil im Mittel
NOT_WARM_RISE = 0.3  # K Anstieg in 2 h
FROZEN_HOURS = 12.0
FROZEN_TRV_DELTA = 1.5  # K: TRV hat sich bewegt, der Fühler nicht
RADIO_EVENTS = 3  # Ausfälle in 24 h
# Betriebsarten, in denen ein Thermostat seinen eigenen Zeitplan abarbeitet
TRV_SCHEDULE_MODES = ("auto",)
TRV_SCHEDULE_PRESETS = ("auto", "schedule", "program", "programme", "timed", "timer")
# Dauerzustände: das Gerät heizt dauerhaft oder gar nicht, egal was wir schreiben.
TRV_FIXED_PRESETS = ("off", "antifrost")
# Eigene Abschläge/Aufschläge im Gerät (Tuya: eco/comfort, Bosch: boost).
TRV_OFFSET_PRESETS = ("eco", "comfort", "boost")
# Geräte, deren Integration das Preset nur aus dem Sollwert ableitet (AVM/FRITZ!DECT:
# Sollwert == Komforttemperatur → „comfort"). Dort bedeutet das Preset nichts und darf
# nicht als eigener Abschlag gemeldet werden – sonst warnt Raumklima bei jedem Zusammentreffen.
DERIVED_PRESET_PLATFORMS = ("fritzbox",)
# Tuya TRV602Z: "on" öffnet das Ventil dauerhaft (gemessen 100 %) – ein echter Fehlzustand.
TRV_OPEN_PRESETS = ("on",)
WINDOW_OPEN_HOURS = 24.0
WINDOW_FLIP_LIMIT = 20  # Zustandswechsel pro Tag, ab denen ein Kontakt als defekt gilt
WINDOW_UNAVAILABLE_HOURS = 2.0
# Das Gerät führt den geschriebenen Sollwert nicht: Abweichung zum erwarteten Wert
# (Ziel + gelernter Abgleich), die länger als das hier steht, ist kein Rundungsrest.
SETPOINT_MISMATCH_K = 0.5


def setpoint_limit(step: float | None) -> float:
    """Ab welcher Abweichung gilt ein Sollwert als „nicht übernommen“? (#104)

    Eine Gerätestufe (0,5 K bei vielen TRV) ist Rundung bzw. die eigene Schreib-Totzone, kein
    Fehler – gewarnt wird erst darüber.
    """
    try:
        s = float(step) if step else 0.0
    except (TypeError, ValueError):
        s = 0.0
    return max(SETPOINT_MISMATCH_K, s + 0.05)
SETPOINT_IGNORE_MINUTES = 15


@dataclass(frozen=True)
class Issue:
    code: str
    severity: str
    title: str
    message: str

    def as_dict(self) -> dict[str, str]:
        return {"code": self.code, "severity": self.severity, "title": self.title, "message": self.message}


@dataclass
class HistoryPoint:
    when: datetime
    valve: float | None
    temp: float | None
    target: float
    regulating: bool  # Heizung soll arbeiten (an, kein Fenster, keine Heizpause)
    mold_capped: bool = False  # Ziel kommt vom gedeckelten Schimmelschutz
    heating: bool = False  # Gerät heizt (gemeldet oder Ventil offen)


def check_battery(levels: dict[str, float], flagged: set[str] | frozenset[str] = frozenset()) -> list[Issue]:
    """Batteriestände (Name → %) prüfen.

    ``flagged``: Namen, die schon als schwach gemeldet sind – die bleiben es bis BATTERY_CLEAR,
    sonst kommt die Meldung bei jedem Pendeln um 20 % neu.
    """
    issues = []
    for name, level in sorted(levels.items()):
        if level is None:
            continue
        warn = BATTERY_CLEAR if name in flagged else BATTERY_WARN
        if level < BATTERY_ALERT:
            issues.append(Issue(f"battery:{name}", SEV_ALERT, tr("Batterie fast leer"), tr("{name}: noch {level} % – bald wechseln.", name=name, level=f"{level:.0f}")))
        elif level < warn:
            issues.append(Issue(f"battery:{name}", SEV_WARN, tr("Batterie schwach"), tr("{name}: noch {level} %.", name=name, level=f"{level:.0f}")))
    return issues


def check_presence_residents(missing: list[str]) -> Issue | None:
    """Eingetragene Bewohner, deren Entität es nicht mehr gibt.

    Dann kann keine Anwesenheit erkannt werden – die Wohnung gilt dauerhaft als leer
    (oder, bei stehen gebliebenem Zeitstempel, als bewohnt), und niemand merkt es.
    """
    if not missing:
        return None
    return Issue(
        "presence_person_missing",
        SEV_WARN,
        tr("Bewohner ohne Entität"),
        tr(
            "Für die Anwesenheit ist {names} eingetragen, diese Entität gibt es nicht mehr "
            "(umbenannt oder gelöscht). Bitte unter Einstellungen → Anwesenheit die richtige "
            "Person wählen – sonst wird nie jemand als zu Hause erkannt.",
            names=", ".join(missing),
        ),
    )


def check_trv_mode(
    mode: str | None,
    preset: str | None,
    *,
    device_preset: bool = False,
    derived_preset: bool = False,
    planned_off: bool = False,
) -> Issue | None:
    """Thermostat arbeitet seinen eigenen Zeitplan ab (Issue #13).

    ``planned_off``: Raumklima hat das Gerät selbst ausgeschaltet (Kamin, Sommerpause) – dann ist
    ein „aus“-Preset gewollt und kein Dauerbetrieb (#83).

    Viele Geräte (Tuya, Bosch, Homematic) führen im Modus „Auto“ einen eingebauten Wochenplan.
    Der überschreibt den Sollwert, den Raumklima schreibt – der Raum heizt dann gegen den Plan.
    """
    mode = str(mode or "").lower()
    preset = str(preset or "").lower()
    # Steht das Gerät auf „Auto“, weil *wir* über comfort_temperature schreiben, ist das gewollt:
    # der TRV602Z regelt dann auf unsere Zahl, obwohl sein Systemmodus „auto“ heißt.
    if (mode in TRV_SCHEDULE_MODES or preset in TRV_SCHEDULE_PRESETS) and not device_preset:
        return Issue(
            "trv_mode",
            SEV_WARN,
            tr("Thermostat arbeitet nach eigenem Zeitplan"),
            tr(
                "Das Gerät steht auf „Auto“ und folgt seinem eingebauten Wochenplan – damit kann es dem "
                "widersprechen, was Raumklima vorgibt. Am Thermostat auf „Heat“ stellen (nicht „Auto“), dann "
                "regelt Raumklima allein."
            ),
        )
    if preset in TRV_OPEN_PRESETS and not device_preset:
        return Issue(
            "trv_mode",
            SEV_WARN,
            tr("Thermostat öffnet das Ventil dauerhaft"),
            tr(
                "Preset „on“ hält das Ventil offen, unabhängig vom Sollwert – der Raum heizt über das Ziel "
                "hinaus. Am Thermostat den Regelmodus wählen (bei Tuya TRV602Z „comfort“, sonst „manual“ "
                "oder „heat“)."
            ),
        )
    if preset in TRV_FIXED_PRESETS and not planned_off:
        return Issue(
            "trv_mode",
            SEV_WARN,
            tr("Thermostat steht auf Dauerbetrieb"),
            tr(
                "Ein Dauer-Preset (aus / Frostschutz) überstimmt den Sollwert: das Ventil bleibt zu, egal was "
                "Raumklima schreibt. Am Thermostat den manuellen Modus wählen („manual“, „heat“ oder bei "
                "Tuya „on“)."
            ),
        )
    if preset in TRV_OFFSET_PRESETS and not device_preset and not derived_preset:
        return Issue(
            "trv_mode",
            SEV_WARN,
            tr("Thermostat rechnet mit eigenem Abschlag"),
            tr(
                "Presets wie „eco“, „comfort“ oder „boost“ setzen eine eigene Temperatur im Gerät – Raumklima "
                "schreibt dann einen Sollwert, der dort gar nicht gilt. Auf den manuellen Modus stellen "
                "(„manual“, „heat“ oder bei Tuya TRV602Z „on“)."
            ),
        )
    return None


def check_window_flapping(flips: int) -> Issue | None:
    """Fensterkontakt pausiert die Heizung ständig – Kontakt, Batterie oder Magnet prüfen.

    ``flips`` zählt nur Wechsel, die die Öffnungs-/Schließ-Verzögerung überdauert und damit die
    Heizung tatsächlich pausiert oder fortgesetzt haben (#105). Kurzes Türöffnen unter der
    Verzögerung zählt nicht. Ab etwa 20 solchen Wechseln pro Tag ist es kein Lüften mehr.
    """
    if flips < WINDOW_FLIP_LIMIT:
        return None
    return Issue(
        "window_flapping",
        SEV_WARN,
        tr("Fensterkontakt meldet sehr oft"),
        tr(
            "{n}-mal in 24 Stunden hat ein Fensterkontakt die Heizung pausiert oder wieder "
            "gestartet – das ist kein normales Lüften. Bitte Kontakt, Batterie und Magnet prüfen.",
            n=flips,
        ),
    )


def check_not_warming(history: list[HistoryPoint], now: datetime) -> Issue | None:
    """Ventil lange weit offen, Raum wird trotzdem nicht wärmer → Heizkörper prüfen."""
    window = [p for p in history if now - p.when <= NOT_WARM_WINDOW]
    if not window or now - window[0].when < NOT_WARM_WINDOW - timedelta(minutes=10):
        return None  # noch keine 2 h Daten
    if not all(p.regulating and p.valve is not None and p.temp is not None for p in window):
        return None
    valves = [p.valve for p in window]
    if sum(valves) / len(valves) < NOT_WARM_VALVE or min(valves) < NOT_WARM_VALVE / 2:
        return None
    first, last = window[0], window[-1]
    if last.target - last.temp < 0.5:
        return None  # Ziel praktisch erreicht
    if last.temp - first.temp >= NOT_WARM_RISE:
        return None
    if any(p.mold_capped for p in window):
        # Das Ziel ist der gedeckelte Feuchte-Boden – der Raum kann es nicht halten,
        # weil geheizt wird, was die Feuchte verlangt. Kein Gerätefehler.
        return None
    return Issue(
        "not_warming",
        SEV_WARN,
        tr("Raum wird nicht warm"),
        tr(
            "Ventil seit 2 h zu {valve} % offen, Temperatur nur {rise} K. Heizkörper entlüften, Ventilstift oder Vorlauf prüfen.",
            valve=f"{sum(valves) / len(valves):.0f}",
            rise=sdec(last.temp - first.temp),
        ),
    )


ABOVE_WINDOW = timedelta(minutes=30)
ABOVE_K = 1.0  # so weit über dem Ziel, dass Heizen sicher nicht gewollt ist


def check_heating_above_target(history: list[HistoryPoint], now: datetime) -> Issue | None:
    """Gerät heizt, obwohl der Raum schon deutlich über dem Ziel liegt (Issue #51).

    Typisch: eigenes Programm oder Boost am Thermostat, Sollwert nicht übernommen, oder die
    Kalibrierung hängt an der Untergrenze. Raumklima zeigt dann ehrlich „heizt“ – dieser
    Hinweis erklärt, warum.
    """
    window = [p for p in history if now - p.when <= ABOVE_WINDOW]
    if not window or now - window[0].when < ABOVE_WINDOW - timedelta(minutes=5):
        return None  # noch keine halbe Stunde Daten
    if not all(p.regulating and p.temp is not None for p in window):
        return None
    if not all(p.temp >= p.target + ABOVE_K for p in window):
        return None
    if sum(1 for p in window if p.heating) < 0.8 * len(window):
        return None
    last = window[-1]
    return Issue(
        "heating_above",
        SEV_WARN,
        tr("Thermostat heizt über dem Ziel"),
        tr(
            "Seit 30 min {temp} °C bei Ziel {target} °C, das Thermostat heizt trotzdem. Eigenes Programm, Boost oder Fenstermodus am Gerät prüfen – oder ob es den Sollwert übernimmt.",
            temp=sdec(last.temp),
            target=sdec(last.target),
        ),
    )


def check_sensor_frozen(hours_unchanged: float | None, trv_delta: float | None) -> Issue | None:
    """Fühlerwert seit Stunden gleich, obwohl sich am Thermostat etwas tut."""
    if hours_unchanged is None or trv_delta is None:
        return None
    if hours_unchanged >= FROZEN_HOURS and abs(trv_delta) >= FROZEN_TRV_DELTA:
        return Issue(
            "sensor_frozen",
            SEV_WARN,
            tr("Fühler meldet sich nicht"),
            tr(
                "Seit {hours} h derselbe Wert, das Thermostat misst {delta} K Änderung. Batterie/Funk des Fühlers prüfen.",
                hours=f"{hours_unchanged:.0f}",
                delta=sdec(trv_delta),
            ),
        )
    return None


SENSOR_MISSING_HOURS = 1.0
CONNECTION_BLIPS = 10  # kurze Gesamtausfälle in 24 h


def check_sensor_missing(hours_without_value: float | None, *, available: bool) -> Issue | None:
    """Raumfühler ist nicht erreichbar (unavailable/unknown).

    Ein Fühler, der nur bei Änderung sendet, ist *nicht* ausgefallen – sein Wert bleibt gültig,
    auch wenn er stundenlang derselbe ist. Abweichungen zum Thermostatfühler prüft
    ``check_sensor_frozen`` (Issue #14).
    """
    if available or hours_without_value is None or hours_without_value < SENSOR_MISSING_HOURS:
        return None
    return Issue(
        "sensor_missing",
        SEV_WARN,
        tr("Raumfühler meldet sich nicht"),
        tr(
            "Seit {hours} h keine Werte – geregelt wird solange mit dem Fühler am Thermostat. Batterie und Funk des Fühlers prüfen.",
            hours=f"{hours_without_value:.0f}",
        ),
    )


def check_connection(blips_24h: int, typical_seconds: float | None) -> Issue | None:
    """Alle Thermostate gleichzeitig kurz weg → Verbindung (Zigbee2MQTT/MQTT/VPN), nicht die Geräte."""
    if blips_24h < CONNECTION_BLIPS:
        return None
    dur = tr(", je ~{s} s", s=f"{typical_seconds:.0f}") if typical_seconds else ""
    return Issue(
        "connection",
        SEV_INFO,
        tr("Verbindung zu den Thermostaten wackelt"),
        tr(
            "In 24 h waren {n}× alle Thermostate gleichzeitig kurz weg{dur}. Das liegt an Zigbee2MQTT, MQTT oder dem VPN, nicht an den Geräten; die Regelung holt alles nach.",
            n=blips_24h,
            dur=dur,
        ),
    )


def check_setpoint_ignored(
    minutes: int | None,
    actual: float | None,
    expected: float | None,
    device: str | None = None,
    needed: int | None = None,
    step: float | None = None,
) -> Issue | None:
    """Thermostat steht dauerhaft auf einem anderen Sollwert als geschrieben.

    Nicht zu verwechseln mit dem gelernter Abgleich: der ist im ``expected`` schon enthalten
    (``Ziel + offset_auto``). Bleibt das Gerät trotzdem woanders, hält es einen eigenen Zeitplan,
    einen Boost oder eine Automation – und der Raum erreicht das Ziel nie.
    """
    # Wie lange darf es dauern? Ein Gerät, das nur alle 15 Minuten funkt, kann nach 15 Minuten
    # noch gar nicht gefolgt sein – die Wartezeit kommt deshalb vom Aufrufer (Meldetakt).
    wait = max(SETPOINT_IGNORE_MINUTES, needed or 0)
    if actual is None or expected is None or not minutes or minutes < wait:
        return None
    if abs(actual - expected) < setpoint_limit(step):
        return None
    if device:
        return Issue(
            "setpoint_ignored",
            SEV_WARN,
            tr("{device}: Thermostat übernimmt den Sollwert nicht", device=device),
            tr(
                "Steht seit {m} min auf {a} °C, erwartet waren {e} °C – Zeitplan, Boost oder eine Automation am Gerät prüfen",
                m=minutes,
                a=f"{actual:.1f}",
                e=f"{expected:.1f}",
            ),
        )
    return Issue(
        "setpoint_ignored",
        SEV_WARN,
        tr("Thermostat übernimmt den Sollwert nicht"),
        tr(
            "Steht seit {m} min auf {a} °C, erwartet waren {e} °C – Zeitplan, Boost oder eine Automation am Gerät prüfen",
            m=minutes,
            a=f"{actual:.1f}",
            e=f"{expected:.1f}",
        ),
    )


def check_radio(unavailable_events_24h: int, sync_failed: bool) -> Issue | None:
    if sync_failed:
        return Issue("radio", SEV_ALERT, tr("Thermostat reagiert nicht"), tr("Befehle werden nicht bestätigt – Funkverbindung oder Batterie prüfen."))
    if unavailable_events_24h >= RADIO_EVENTS:
        return Issue("radio", SEV_WARN, tr("Funk wackelt"), tr("Thermostat war in 24 h {n}× nicht erreichbar.", n=unavailable_events_24h))
    return None


TRV_OFFLINE_HOURS = 2.0  # so lange darf ein Thermostat fehlen, bevor eine Nachricht kommt


def check_trv_offline(offline: dict[str, float]) -> Issue | None:
    """Thermostat länger nicht erreichbar (Name → Stunden). Kurze Aussetzer fängt StateHold ab."""
    long = {n: h for n, h in offline.items() if h >= TRV_OFFLINE_HOURS}
    if not long:
        return None
    name, hours = max(long.items(), key=lambda x: x[1])
    more = len(long) - 1
    return Issue(
        "trv_offline",
        SEV_ALERT,
        tr("Thermostat seit {h} h offline", h=f"{hours:.0f}"),
        tr("{name} meldet sich nicht. Batterien prüfen, dann in Zigbee2MQTT, ZHA oder der Hersteller-App nachsehen, ob das Gerät noch verbunden ist.", name=name)
        + (" " + tr("Dazu {n} weitere Thermostate im Raum.", n=more) if more else ""),
    )


def check_window(open_hours: float | None, unavailable_hours: float | None) -> Issue | None:
    if unavailable_hours is not None and unavailable_hours >= WINDOW_UNAVAILABLE_HOURS:
        return Issue("window_sensor", SEV_WARN, tr("Fensterkontakt meldet sich nicht"), tr("Seit {hours} h keine Rückmeldung – Batterie prüfen.", hours=f"{unavailable_hours:.0f}"))
    if open_hours is not None and open_hours >= WINDOW_OPEN_HOURS:
        return Issue("window_open_long", SEV_INFO, tr("Fenster seit über einem Tag offen"), tr("Seit {hours} h offen – Kontakt verrutscht oder wirklich offen?", hours=f"{open_hours:.0f}"))
    return None


HYDRAULIC_WINDOW = timedelta(hours=24)
HYDRAULIC_MIN_HOURS = 8.0  # so viel Heizzeit muss im Fenster liegen
HYDRAULIC_VALVE = 90.0  # % – „fast ganz offen“
HYDRAULIC_VALVE_SHARE = 0.5  # in mehr als der Hälfte der Heizzeit …
HYDRAULIC_REACHED_SHARE = 0.3  # … und das Ziel nur selten erreicht


def check_hydraulic(history: list[HistoryPoint], now: datetime, step_minutes: float = 10.0) -> Issue | None:
    """Ventil dauernd fast ganz offen und der Raum erreicht sein Ziel trotzdem kaum.

    Anders als „Raum wird nicht warm“ (2 h, akut) ist das ein Muster über einen Tag:
    der Heizkörper bekommt zu wenig Wärme – typisch für einen fehlenden hydraulischen
    Abgleich, eine zu niedrige Vorlauftemperatur oder einen zu kleinen Heizkörper.
    """
    window = [p for p in history if now - p.when <= HYDRAULIC_WINDOW and p.regulating and p.valve is not None and p.temp is not None]
    hours = len(window) * step_minutes / 60
    if hours < HYDRAULIC_MIN_HOURS:
        return None
    wide = sum(1 for p in window if p.valve >= HYDRAULIC_VALVE) / len(window)
    reached = sum(1 for p in window if p.temp >= p.target - 0.5) / len(window)
    if wide <= HYDRAULIC_VALVE_SHARE or reached >= HYDRAULIC_REACHED_SHARE:
        return None
    return Issue(
        "hydraulic",
        SEV_INFO,
        tr("Heizkörper kommt kaum hinterher"),
        tr(
            "In den letzten 24 h war das Ventil {wide} % der Heizzeit fast ganz offen, das Ziel wurde nur {reached} % der Zeit erreicht. "
            "Mögliche Ursachen: hydraulischer Abgleich fehlt, Vorlauftemperatur der Heizung zu niedrig oder Heizkörper zu klein für den Raum.",
            wide=f"{wide * 100:.0f}",
            reached=f"{reached * 100:.0f}",
        ),
    )


def check_notify_targets(missing: list[str]) -> Issue | None:
    """Eingerichtete Empfänger, die es in Home Assistant nicht (mehr) gibt."""
    if not missing:
        return None
    return Issue(
        "notify_targets",
        SEV_WARN,
        tr("Empfänger fehlt"),
        tr(
            "Diese Empfänger gibt es nicht mehr: {names}. Unter Einstellungen → Wer bekommt was neu wählen – "
            "sonst kommen keine Hinweise an.",
            names=", ".join(missing),
        ),
    )


# ------------------------------------------------------------ Batterie-Prognose und Funkverkehr
RADIO_BUSY_PER_DAY = 150  # mehr Funkbefehle je Tag (Mittel 7 Tage) gelten als auffällig
BATTERY_FORECAST_DAYS = 30  # Hinweis, wenn eine Batterie voraussichtlich früher leer ist
BATTERY_EMPTY = 10  # % gilt als „leer“ für die Prognose
BATTERY_MIN_SPAN = 7  # Tage Verlauf, bevor geschätzt wird
BATTERY_MIN_DROP = 3  # % Abfall im Verlauf, sonst ist die Schätzung Rauschen


def battery_days_left(history: dict[str, float]) -> float | None:
    """Tage bis zur leeren Batterie aus dem Tagesverlauf (Datum → %), Gerade durch alle Punkte."""
    points = sorted((date.fromisoformat(d), v) for d, v in history.items() if v is not None)
    if len(points) < 3 or (points[-1][0] - points[0][0]).days < BATTERY_MIN_SPAN:
        return None
    if points[0][1] - points[-1][1] < BATTERY_MIN_DROP:
        return None  # kaum Abfall: hält noch lange (oder gerade gewechselt)
    xs = [(d - points[0][0]).days for d, _ in points]
    ys = [v for _, v in points]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx == 0:
        return None
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True)) / sxx  # % je Tag
    if slope >= 0:
        return None
    return max(0.0, (ys[-1] - BATTERY_EMPTY) / -slope)


def radio_per_day(history: dict[str, int], today: date, days: int = 7) -> float | None:
    """Mittlere Funkbefehle je Tag über die letzten ``days`` abgeschlossenen Tage."""
    values = [n for d, n in history.items() if 0 < (today - date.fromisoformat(d)).days <= days]
    return sum(values) / len(values) if len(values) >= 3 else None


def check_battery_forecast(name: str, days_left: float | None, per_day: float | None) -> Issue | None:
    """Batterie hält voraussichtlich nicht mehr lange – mit Hinweis, wenn viel gefunkt wird."""
    if days_left is None or days_left >= BATTERY_FORECAST_DAYS:
        return None
    why = (
        tr(" Das Thermostat funkt auffällig viel ({n} Befehle am Tag) – das kostet Batterie.", n=f"{per_day:.0f}")
        if per_day is not None and per_day >= RADIO_BUSY_PER_DAY
        else ""
    )
    return Issue(
        f"battery_forecast:{name}",
        SEV_WARN,
        tr("Batterie bald leer"),
        tr("{name}: reicht voraussichtlich noch etwa {d} Tage.", name=name, d=f"{days_left:.0f}") + why,
    )


OWN_PROGRAM_PER_DAY = 3


def check_own_program(count_24h: int, tado: bool) -> Issue | None:
    """Das Thermostat springt immer wieder in seinen eingebauten Zeitplan zurück.

    Raumklima stellt jedes Mal zurück – aber zwei Regler steuern dann denselben Raum, und jede
    Korrektur kostet Funk (bzw. bei Tado Aufrufe der begrenzten Cloud-Schnittstelle).
    """
    if count_24h < OWN_PROGRAM_PER_DAY:
        return None
    if tado:
        return Issue(
            "own_program",
            SEV_WARN,
            tr("tado° stellt sich immer wieder auf den eigenen Zeitplan"),
            tr(
                "{n}× in 24 h – oft genau beim Kommen und Gehen. Meist ist das tados eigenes Geofencing. "
                "In der tado-App: Geofencing/Auto-Assist (Home/Away automatisch) ausschalten und unter "
                "„Manuelle Steuerung“ „Bis ich sie beende“ wählen. Dann regelt Raumklima allein, und die "
                "begrenzten tado-Aufrufe werden geschont.",
                n=count_24h,
            ),
        )
    return Issue(
        "own_program",
        SEV_WARN,
        tr("Thermostat springt immer wieder auf seinen eigenen Zeitplan"),
        tr(
            "{n}× in 24 h – Raumklima stellt jedes Mal zurück. Den Wochenplan am Gerät bzw. in dessen App "
            "ausschalten oder dauerhaft auf „Heat“/„Manuell“ stellen.",
            n=count_24h,
        ),
    )


TRV_FROZEN_HOURS = 6.0  # so lange derselbe Messwert …
TRV_FROZEN_ROOM_K = 1.0  # … während der Raumfühler sich mindestens so weit bewegt


def check_trv_reading_frozen(frozen: tuple[float, float] | None) -> Issue | None:
    """Thermostat meldet stundenlang denselben Wert, obwohl der Raum sich bewegt (Funkloch, Router weg)."""
    if frozen is None:
        return None
    hours, moved = frozen
    if hours < TRV_FROZEN_HOURS or moved < TRV_FROZEN_ROOM_K:
        return None
    return Issue(
        "trv_reading_frozen",
        SEV_WARN,
        tr("Thermostat meldet keine neue Temperatur"),
        tr(
            "Seit {h} Stunden meldet das Thermostat denselben Messwert, obwohl der Raumfühler sich um {k} K bewegt hat. Raumklima stellt den Offset so lange nicht weiter nach. Meist hilft es zu prüfen, ob der Zigbee-Router in der Nähe Strom hat, oder das Gerät in Zigbee2MQTT neu zu konfigurieren („Reconfigure“).",
            h=f"{hours:.0f}",
            k=f"{moved:.1f}".replace(".", ","),
        ),
    )


def check_offset_ineffective(dead: bool) -> Issue | None:
    """Der Offset kommt in der gemeldeten Temperatur nicht an – Sollwert-Ausgleich empfehlen."""
    if not dead:
        return None
    return Issue(
        "offset_ineffective",
        SEV_WARN,
        tr("Offset wirkt nicht"),
        tr(
            "Das Thermostat meldet seine Temperatur ohne den eingestellten Offset (z. B. IKEA über Matter). Raumklima verstellt ihn deshalb nicht weiter. In den Raum-Einstellungen unter „Kalibrierung“ auf „Sollwert-Ausgleich“ umstellen und den Offset am Gerät auf 0 setzen."
        ),
    )


def check_radio_busy(per_day: float | None) -> Issue | None:
    """Sehr viele Funkbefehle je Tag – meist ein Gegeneinander (Automation, Gerätezeitplan) oder Abgleich."""
    if per_day is None or per_day < RADIO_BUSY_PER_DAY:
        return None
    return Issue(
        "radio_busy",
        SEV_WARN,
        tr("Thermostat funkt auffällig viel"),
        tr(
            "Im Mittel {n} Befehle am Tag – das leert die Batterie schnell. Oft steckt eine andere Automation, ein Zeitplan am Gerät oder ein zu feiner Abgleich dahinter.",
            n=f"{per_day:.0f}",
        ),
    )
