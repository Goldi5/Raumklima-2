"""Tests für Abwesenheit, Schimmelschutz und Heizsaison."""

from datetime import date, datetime, timedelta

from rk.planning import (
    FACADES,
    STAGE_AWAY_LONG,
    STAGE_AWAY_SHORT,
    STAGE_GUESTS,
    STAGE_HOME,
    STAGE_PREHEAT,
    Fix,
    ForecastHour,
    PresenceInput,
    SeasonConfig,
    SeasonState,
    TrackerFilter,
    approaching,
    combined_mean,
    facade_angle,
    haversine_km,
    in_season,
    location_known,
    mold_safe_min_temp,
    next_schedule_window,
    parse_md,
    presence_stage,
    schedule_target,
    schedule_window_end,
    season_allows_heating,
    season_decision,
    season_step,
    setback_target,
    shift_school_schedules,
    sun_expected,
    sun_on_facade,
    sun_position,
)

BERLIN = (52.5200, 13.4050)  # Mitte
KOELN = (50.9375, 6.9603)
T0 = datetime(2026, 11, 2, 12, 0)


# ------------------------------------------------------------ Schimmelschutz
def test_mold_dry_air_allows_deep_setback():
    # 18 °C / 45 % bei 0 °C draußen → unbedenklich deutlich unter 16 °C
    m = mold_safe_min_temp(18, 45, 0, frsi=0.70)
    assert m is not None and m < 15


def test_mold_humid_air_blocks_setback():
    # Bad nach dem Duschen: 22 °C / 88 % → muss warm bleiben
    m = mold_safe_min_temp(22, 88, 0, frsi=0.70)
    assert m is not None and m > 22


def test_mold_din_reference():
    # Normfall 20 °C / 50 %, −5 °C, fRsi 0,70 → genau grenzwertig (~20 °C)
    m = mold_safe_min_temp(20, 50, -5, frsi=0.70)
    assert 19.0 <= m <= 21.0


def test_mold_better_building_allows_lower():
    old = mold_safe_min_temp(19, 60, 0, frsi=0.60)
    new = mold_safe_min_temp(19, 60, 0, frsi=0.80)
    assert new < old


def test_mold_missing_values():
    assert mold_safe_min_temp(None, 50, 0) is None
    assert mold_safe_min_temp(20, 50, None) is None


def test_mold_warm_outside_no_limit():
    assert mold_safe_min_temp(20, 40, 18) is None


# ------------------------------------------------------------ Absenkung
def test_setback_short_long():
    assert setback_target(21, STAGE_AWAY_SHORT, 18, 16, None) == 18
    assert setback_target(21, STAGE_AWAY_LONG, 18, 16, None) == 16
    assert setback_target(21, STAGE_HOME, 18, 16, None) == 21


def test_setback_never_above_wish():
    assert setback_target(17, STAGE_AWAY_SHORT, 18, 16, None) == 17


def test_mold_guard_only_for_long_absence():
    assert setback_target(21, STAGE_AWAY_SHORT, 18, 16, 20.0) == 18


def test_setback_respects_mold_guard_but_not_above_wish():
    assert setback_target(21, STAGE_AWAY_LONG, 18, 16, 17.2) == 17.5
    assert setback_target(21, STAGE_AWAY_LONG, 18, 16, 30.0) == 21


# ------------------------------------------------------------ Ortung
def test_haversine_berlin_koeln():
    assert 460 < haversine_km(*BERLIN, *KOELN) < 495


def test_filter_rejects_vpn_jump():
    f = TrackerFilter()
    assert f.feed(Fix(*BERLIN, T0, 20))
    assert not f.feed(Fix(*KOELN, T0 + timedelta(minutes=2), 50))
    assert f.accepted.lat == BERLIN[0]


def test_filter_accepts_persistent_real_travel():
    f = TrackerFilter()
    f.feed(Fix(*BERLIN, T0))
    assert not f.feed(Fix(*KOELN, T0 + timedelta(minutes=5)))
    assert not f.feed(Fix(*KOELN, T0 + timedelta(minutes=20)))
    assert f.feed(Fix(*KOELN, T0 + timedelta(minutes=40)))


def test_filter_accepts_normal_motion():
    f = TrackerFilter()
    f.feed(Fix(52.50, 13.40, T0))
    assert f.feed(Fix(52.55, 13.45, T0 + timedelta(minutes=15)))  # ~6,6 km in 15 min


def test_filter_rejects_inaccurate():
    f = TrackerFilter()
    assert not f.feed(Fix(*BERLIN, T0, accuracy=1500))


def test_approaching():
    hist = [(T0, 12.0), (T0 + timedelta(minutes=6), 9.0)]
    assert approaching(hist, T0 + timedelta(minutes=6))
    hist = [(T0, 9.0), (T0 + timedelta(minutes=6), 12.0)]
    assert not approaching(hist, T0 + timedelta(minutes=6))


def test_leaving_home_is_not_approaching():
    # vorher von weit weg gekommen (7 km → 0), jetzt wieder weg (5 km)
    hist = [(T0, 7.0), (T0 + timedelta(minutes=10), 0.0), (T0 + timedelta(minutes=20), 5.0)]
    assert not approaching(hist, T0 + timedelta(minutes=20))


# ------------------------------------------------------------ Stufen
def _p(**kw):
    base = dict(configured=True, anyone_present=False, minutes_since_present=0,
                away_delay_min=30, long_away_hours=24, vacation=False, guests=False, preheat=False)
    base.update(kw)
    return PresenceInput(**base)


def test_stages():
    assert presence_stage(_p(anyone_present=True)) == STAGE_HOME
    assert presence_stage(_p(minutes_since_present=10)) == STAGE_HOME  # Wartezeit
    assert presence_stage(_p(minutes_since_present=45)) == STAGE_AWAY_SHORT
    assert presence_stage(_p(minutes_since_present=60 * 30)) == STAGE_AWAY_LONG
    assert presence_stage(_p(vacation=True, minutes_since_present=1)) == STAGE_AWAY_LONG
    assert presence_stage(_p(guests=True, minutes_since_present=999)) == STAGE_GUESTS
    assert presence_stage(_p(calendar_home=True, minutes_since_present=999)) == STAGE_GUESTS
    # Der Kalender darf den Urlaub nicht aushebeln (Homeoffice-Termin + Urlaubsschalter).
    assert presence_stage(_p(calendar_home=True, vacation=True, minutes_since_present=999)) == STAGE_AWAY_LONG
    assert presence_stage(_p(preheat=True, minutes_since_present=999)) == STAGE_PREHEAT
    assert presence_stage(_p(configured=False)) == STAGE_HOME


# ------------------------------------------------------------ Heizsaison
def test_parse_md():
    assert parse_md("10-01", (1, 1)) == (10, 1)
    assert parse_md("01.10.", (1, 1)) == (10, 1)
    assert parse_md("murks", (4, 30)) == (4, 30)


def test_in_season_wraps_year():
    assert in_season(date(2026, 12, 24), "10-01", "04-30")
    assert in_season(date(2027, 3, 1), "10-01", "04-30")
    assert not in_season(date(2027, 7, 1), "10-01", "04-30")


def test_combined_mean():
    assert combined_mean(10, 14) == 12
    assert combined_mean(None, 14) == 14
    assert combined_mean(None, None) is None


def test_season_switches_off_only_after_48h_mild():
    cfg = SeasonConfig()
    st = SeasonState(heating=True)
    now = datetime(2026, 10, 10, 12)
    st = season_step(st, now, 18, 18, cfg)
    assert st.heating
    st = season_step(st, now + timedelta(hours=47), 18, 18, cfg)
    assert st.heating
    st = season_step(st, now + timedelta(hours=49), 18, 18, cfg)
    assert not st.heating


def test_season_switches_on_when_cold():
    cfg = SeasonConfig()
    st = SeasonState(heating=False)
    st = season_step(st, datetime(2026, 10, 10, 12), 13, 14, cfg)
    assert st.heating


def test_season_off_outside_but_cold_snap():
    cfg = SeasonConfig()
    st = SeasonState()
    now = datetime(2027, 5, 10, 12)
    st = season_step(st, now, 10, 9, cfg)
    assert not st.heating and not st.cold_snap
    st = season_step(st, now + timedelta(days=3, minutes=1), 10, 9, cfg)
    assert st.cold_snap
    assert season_decision("auto", st, False, False) == "cold_snap"


def test_season_decision_modes():
    st = SeasonState(heating=False)
    assert season_decision("auto", st, True, True) == "heat_today"
    assert season_decision("always", st, False, False) == "always"
    assert season_decision("pause", SeasonState(heating=True), False, True) == "manual_pause"
    assert not season_allows_heating("pause")
    assert season_allows_heating("cold_snap")


# ------------------------------------------------------------------ Nachtlüften
from rk.planning import in_time_window, morning_after, mute_until, night_airing_applies


def test_night_window():
    d = datetime(2026, 10, 30)
    assert in_time_window(d.replace(hour=22, minute=40), "20:00", "03:00")
    assert in_time_window(d.replace(hour=2, minute=59), "20:00", "03:00")
    assert not in_time_window(d.replace(hour=3), "20:00", "03:00")
    assert not in_time_window(d.replace(hour=14), "20:00", "03:00")


def test_ganztags_fenster_0000_bis_0000():
    """00:00–00:00 ist ein ganzer Tag, kein leeres Fenster."""
    samstag = datetime(2026, 11, 7, 12, 0)
    assert samstag.weekday() == 5
    assert in_time_window(samstag, "00:00", "00:00")
    full = [{"days": [5, 6], "start": "00:00", "end": "00:00", "temperature": 17.5}]
    assert schedule_target(full, samstag) == 17.5
    assert schedule_target(full, datetime(2026, 11, 7, 23, 59)) == 17.5


def test_night_applies():
    assert night_airing_applies("auto", "bedroom", True, True)
    assert night_airing_applies("auto", "rarely_used", True, True)
    assert not night_airing_applies("auto", "living", True, True)
    assert night_airing_applies("on", "living", True, True)
    assert not night_airing_applies("off", "bedroom", True, True)
    assert not night_airing_applies("auto", "bedroom", False, True)  # tagsüber = Stoßlüften
    assert not night_airing_applies("auto", "bedroom", True, False)  # niemand da


def test_morning_and_mute():
    eve = datetime(2026, 10, 30, 22, 40)
    assert morning_after(eve, "07:00:00") == datetime(2026, 10, 31, 7, 0)
    assert morning_after(datetime(2026, 10, 31, 1, 0), "07:00") == datetime(2026, 10, 31, 7, 0)
    assert mute_until(eve, "07:00") == datetime(2026, 10, 31, 7, 0)
    assert mute_until(datetime(2026, 10, 31, 2, 0), "07:00") == datetime(2026, 10, 31, 7, 0)
    assert mute_until(datetime(2026, 10, 31, 14, 0), "07:00") == datetime(2026, 11, 1, 0, 0)


def test_weekend_quiet():
    from rk.planning import in_quiet
    fri = datetime(2026, 10, 30, 22, 30)
    sat8 = datetime(2026, 10, 31, 8, 0)
    mon8 = datetime(2026, 11, 2, 8, 0)
    assert in_quiet(fri, "22:00", "07:00", "09:00")
    assert in_quiet(sat8, "22:00", "07:00", "09:00")
    assert not in_quiet(mon8, "22:00", "07:00", "09:00")
    assert not in_quiet(sat8, "22:00", "07:00")  # ohne Wochenend-Wert wie bisher
    assert morning_after(fri, "07:00", "09:00") == datetime(2026, 10, 31, 9, 0)
    assert morning_after(datetime(2026, 11, 1, 23, 0), "07:00", "09:00") == datetime(2026, 11, 2, 7, 0)
    assert mute_until(fri, "07:00", "09:00") == datetime(2026, 10, 31, 9, 0)
    assert mute_until(datetime(2026, 10, 31, 8, 0), "07:00", "09:00") == datetime(2026, 10, 31, 9, 0)


def test_virtual_window():
    from rk.planning import detect_temp_drop, virtual_window_close_reason
    t0 = datetime(2026, 11, 2, 8, 0)
    pts = [(t0 + timedelta(minutes=m), v) for m, v in [(0, 20.5), (2, 20.4), (4, 19.8), (5, 19.3)]]
    assert detect_temp_drop(pts, t0 + timedelta(minutes=5), 6.0) == 1.2
    assert detect_temp_drop(pts, t0 + timedelta(minutes=5), 16.0) is None  # draußen mild
    slow = [(t0 + timedelta(minutes=m), 20.5 - m * 0.05) for m in range(0, 30, 3)]
    assert detect_temp_drop(slow, t0 + timedelta(minutes=27), 6.0) is None
    assert virtual_window_close_reason(t0, t0 + timedelta(minutes=5), 19.0, 19.5) is None  # zu früh
    assert virtual_window_close_reason(t0, t0 + timedelta(minutes=12), 19.0, 19.4) == "recovered"
    assert virtual_window_close_reason(t0, t0 + timedelta(minutes=12), 19.0, 19.1) is None
    assert virtual_window_close_reason(t0, t0 + timedelta(minutes=31), 19.0, 19.0) == "max"


def test_eta():
    from rk.planning import eta_minutes
    t0 = datetime(2026, 11, 2, 17, 0)
    hist = [(t0 + timedelta(minutes=m), 80 - m * 1.5) for m in range(0, 11)]  # 90 km/h
    eta = eta_minutes(hist, t0 + timedelta(minutes=10))
    assert 40 <= eta <= 44  # 65 km bei 90 km/h
    walk = [(t0 + timedelta(minutes=m), 3 - m * 0.05) for m in range(0, 11)]
    assert eta_minutes(walk, t0 + timedelta(minutes=10)) is None


# ------------------------------------------------------------------ Kalender
def test_calendar_mode() -> None:
    from rk.planning import CAL_AWAY, CAL_AWAY_WORDS, CAL_HOME, CAL_HOME_WORDS, calendar_mode

    assert calendar_mode(True, "Urlaub Mallorca", CAL_AWAY_WORDS, CAL_HOME_WORDS) == CAL_AWAY
    assert calendar_mode(True, "Homeoffice", CAL_AWAY_WORDS, CAL_HOME_WORDS) == CAL_HOME
    assert calendar_mode(True, "Zahnarzt", CAL_AWAY_WORDS, CAL_HOME_WORDS) is None
    assert calendar_mode(False, "Urlaub", CAL_AWAY_WORDS, CAL_HOME_WORDS) is None
    # Wortgrenzen: „Preise“/„Reisepass“ sind keine Reise, „Dienstreise“ schon
    assert calendar_mode(True, "Preise vergleichen", "Reise", "") is None
    assert calendar_mode(True, "Reisepass abholen", "Reise", "") is None
    assert calendar_mode(True, "Dienstreise Hamburg", "Reise", "") == CAL_AWAY
    assert calendar_mode(True, "Strip-Kurs", "trip", "") is None
    assert calendar_mode(True, "Kur", "kur", "") == CAL_AWAY


# ------------------------------------------------------------------ Wettervorhersage
def _hours(now, conds, temps=None, clouds=None):
    from datetime import timedelta

    from rk.planning import ForecastHour

    return [
        ForecastHour(now + timedelta(hours=i), (temps or [5] * len(conds))[i], c, (clouds or [None] * len(conds))[i])
        for i, c in enumerate(conds)
    ]


def test_sun_expected() -> None:
    from datetime import datetime

    from rk.planning import sun_expected

    now = datetime(2026, 11, 2, 10, 0)
    assert sun_expected(_hours(now, ["sunny", "sunny", "cloudy", "cloudy"]), now)
    assert not sun_expected(_hours(now, ["sunny", "cloudy", "rainy", "cloudy"]), now)
    assert not sun_expected(_hours(now, ["clear-night"] * 4), now)
    # Bewölkung entscheidet, wenn vorhanden
    assert sun_expected(_hours(now, ["partlycloudy"] * 4, clouds=[20, 25, 80, 90]), now)


def test_frost_night() -> None:
    from datetime import datetime

    from rk.planning import frost_night_min, frost_night_setback

    now = datetime(2026, 12, 2, 18, 0)
    assert frost_night_min(_hours(now, ["clear-night"] * 13, temps=[0, -2, -4, -6, -8, -7, -6, -5, -4, -3, -2, -1, 0]), now) == -8
    assert frost_night_min(_hours(now, ["cloudy"] * 13, temps=[2] * 13), now) is None
    assert frost_night_setback(16.0, 21.0) == 18.5


def test_next_schedule_window() -> None:
    """Das nächste kommende Fenster wird gefunden – mit Wochentagen, Mitternacht und Horizont."""
    abends = [{"days": [0], "start": "19:00", "end": "21:00", "temperature": 22.0}]
    # Montag 18:00 → heute 19:00
    assert next_schedule_window(abends, datetime(2026, 11, 2, 18, 0)) == (datetime(2026, 11, 2, 19, 0), 22.0)
    # das laufende Fenster zählt nicht, der nächste Termin liegt außerhalb des Horizonts
    assert next_schedule_window(abends, datetime(2026, 11, 2, 20, 0)) is None
    # mit größerem Horizont kommt der Termin nächste Woche
    gross = next_schedule_window(abends, datetime(2026, 11, 2, 20, 0), horizon_minutes=8 * 24 * 60)
    assert gross == (datetime(2026, 11, 9, 19, 0), 22.0)

    # ohne "days" gilt jeden Tag; über Mitternacht rutscht es auf den Folgetag
    taeglich = [{"start": "07:00", "end": "08:00", "temperature": 21.0}]
    assert next_schedule_window(taeglich, datetime(2026, 11, 2, 23, 0)) == (datetime(2026, 11, 3, 7, 0), 21.0)

    # mehrere Fenster: das frühere gewinnt, egal in welcher Reihenfolge sie stehen
    beide = [
        {"days": [0], "start": "19:00", "end": "21:00", "temperature": 22.0},
        {"days": [0], "start": "06:00", "end": "07:00", "temperature": 20.0},
    ]
    assert next_schedule_window(beide, datetime(2026, 11, 2, 5, 0)) == (datetime(2026, 11, 2, 6, 0), 20.0)

    # kaputte oder unvollständige Eingaben werden übersprungen
    assert next_schedule_window([], datetime(2026, 11, 2, 18, 0)) is None
    assert next_schedule_window(None, datetime(2026, 11, 2, 18, 0)) is None
    assert next_schedule_window([{"start": "kaputt", "temperature": 22.0}], datetime(2026, 11, 2, 18, 0)) is None
    assert next_schedule_window([{"start": "19:00"}], datetime(2026, 11, 2, 18, 0)) is None
    assert next_schedule_window(["quatsch"], datetime(2026, 11, 2, 18, 0)) is None


def test_schedule_target() -> None:
    """Zeitfenster liefern den Sollwert – mit Wochentagen, Mitternacht und Überlappung."""
    montag = datetime(2026, 11, 2, 19, 30)
    assert montag.weekday() == 0  # 0 = Montag

    abends = [{"days": [0], "start": "19:00", "end": "21:00", "temperature": 22.0}]
    assert schedule_target(abends, montag) == 22.0
    assert schedule_target(abends, datetime(2026, 11, 2, 18, 59)) is None   # davor
    assert schedule_target(abends, datetime(2026, 11, 2, 21, 0)) is None    # Ende ist exklusiv
    assert schedule_target(abends, datetime(2026, 11, 3, 20, 0)) is None    # anderer Wochentag

    # ohne "days" gilt das Fenster jeden Tag
    taeglich = [{"start": "08:00", "end": "09:00", "temperature": 21.0}]
    assert schedule_target(taeglich, datetime(2026, 11, 3, 8, 30)) == 21.0

    # über Mitternacht
    nachts = [{"start": "22:00", "end": "06:00", "temperature": 17.0}]
    assert schedule_target(nachts, datetime(2026, 11, 2, 23, 0)) == 17.0
    assert schedule_target(nachts, datetime(2026, 11, 3, 5, 30)) == 17.0
    assert schedule_target(nachts, datetime(2026, 11, 3, 12, 0)) is None

    # überlappende Fenster: das später in der Liste stehende gewinnt
    beide = [
        {"start": "00:00", "end": "23:59", "temperature": 20.0},
        {"start": "19:00", "end": "21:00", "temperature": 22.0},
    ]
    assert schedule_target(beide, montag) == 22.0
    assert schedule_target(beide, datetime(2026, 11, 2, 12, 0)) == 20.0

    # leere und kaputte Eingaben dürfen die Regelung nicht stören
    assert schedule_target([], montag) is None
    assert schedule_target(None, montag) is None
    assert schedule_target([{"start": "kaputt", "end": "21:00", "temperature": 22.0}], montag) is None
    assert schedule_target([{"start": "19:00", "end": "21:00"}], montag) is None  # ohne Temperatur
    assert schedule_target(["quatsch"], montag) is None


def test_school_holiday_shift_only_morning_windows() -> None:
    """An Schulferien wandern nur Morgenfenster nach hinten – ohne die Vorlage zu ändern."""
    schedules = [
        {"start": "06:00", "end": "08:00", "temperature": 22.0},
        {"start": "17:00", "end": "22:00", "temperature": 21.0},
    ]
    shifted = shift_school_schedules(schedules, 60)
    assert shifted[0]["start"] == "07:00"
    assert shifted[0]["end"] == "09:00"
    assert shifted[1] is schedules[1]
    assert schedules[0]["start"] == "06:00"

    assert shift_school_schedules(schedules, 0) == schedules
    assert shift_school_schedules([], 60) == []
    assert shift_school_schedules([{"start": "kaputt", "end": "08:00"}], 60)[0]["start"] == "kaputt"


def test_sun_position() -> None:
    """Sonnenstand: mittags hoch im Süden, morgens im Osten, abends im Westen."""
    berlin = (52.52, 13.40)  # (Breite, Länge)
    az_noon, el_noon = sun_position(datetime(2026, 6, 21, 12, 0), *berlin)
    assert 185 <= az_noon <= 215, az_noon      # kurz nach Süden
    assert 55 <= el_noon <= 63, el_noon        # Mittsommer hoch

    az_morning, el_morning = sun_position(datetime(2026, 6, 21, 6, 0), *berlin)
    assert 60 <= az_morning <= 120, az_morning  # Osthälfte
    az_evening, _ = sun_position(datetime(2026, 6, 21, 18, 0), *berlin)
    assert 240 <= az_evening <= 300, az_evening  # Westhälfte
    assert el_morning < el_noon

    # Winter: die Sonne steht deutlich tiefer
    _, el_winter = sun_position(datetime(2026, 12, 21, 12, 0), *berlin)
    assert 10 <= el_winter <= 20, el_winter


def test_sun_on_facade() -> None:
    """Nur Sonne, die wirklich auf die Fassade scheint."""
    assert sun_on_facade(240.0, 30.0, FACADES["W"])       # Nachmittag, Westwand
    assert not sun_on_facade(90.0, 30.0, FACADES["W"])    # Morgen, Westwand
    assert not sun_on_facade(240.0, 5.0, FACADES["W"])    # zu tief, kein Eintrag
    assert sun_on_facade(350.0, 25.0, FACADES["N"])       # Nordwand, knapp westlich
    assert sun_on_facade(10.0, 25.0, FACADES["N"])        # und knapp östlich
    assert sun_on_facade(180.0, 40.0, FACADES["S"])       # pralle Südsonne
    assert not sun_on_facade(0.0, 40.0, FACADES["S"])     # Nordsonne erreicht Südfenster nicht
    assert facade_angle("w") == 270.0 and facade_angle("") is None and facade_angle(None) is None
    assert facade_angle("quatsch") is None


def _sunny(when: datetime) -> ForecastHour:
    return ForecastHour(when=when, temperature=20.0, condition="sunny")


def test_sun_expected_with_facade() -> None:
    """Westzimmer reagiert nachmittags, Ostzimmer morgens – ohne Fassade zählt alles."""
    berlin = (52.52, 13.40)
    nachmittag = [_sunny(datetime(2026, 6, 21, h, 0)) for h in (13, 14, 15)]
    now = datetime(2026, 6, 21, 13, 0)
    assert sun_expected(nachmittag, now) is True  # wie bisher
    assert sun_expected(nachmittag, now, "W", *berlin) is True
    assert sun_expected(nachmittag, now, "O", *berlin) is False
    assert sun_expected(nachmittag, now, "S", *berlin) is True  # Süd sieht nachmittags noch Sonne

    morgen = [_sunny(datetime(2026, 6, 21, h, 0)) for h in (5, 6, 7)]
    frueh = datetime(2026, 6, 21, 5, 0)
    assert sun_expected(morgen, frueh, "O", *berlin) is True
    assert sun_expected(morgen, frueh, "W", *berlin) is False

    # ohne Standort bleibt es bei der reinen Vorhersage
    assert sun_expected(nachmittag, now, "O") is True
    # 0/0 ist der Home-Assistant-Standard ohne Einrichtung → nicht filtern
    assert sun_expected(nachmittag, now, "O", 0.0, 0.0) is True
    assert location_known(52.52, 13.40) and not location_known(0.0, 0.0) and not location_known(None, 13.4)


def test_facade_options_match_planning() -> None:
    """Auswahlliste in const.py und Rechnung in planning.py müssen gleich sein."""
    from rk.const import SOLAR_FACADE_OPTIONS

    assert SOLAR_FACADE_OPTIONS[0] == ""
    assert SOLAR_FACADE_OPTIONS[1:] == list(FACADES)



def test_schedule_window_end() -> None:
    """Ende des laufenden Fensters – auch über Mitternacht, ganztägig ohne Ende."""
    tag = [{"days": [], "start": "08:00", "end": "20:00", "temperature": 20.0}]
    assert schedule_window_end(tag, datetime(2026, 11, 2, 12, 0)) == datetime(2026, 11, 2, 20, 0)
    assert schedule_window_end(tag, datetime(2026, 11, 2, 21, 0)) is None
    nacht = [{"days": [], "start": "22:00", "end": "06:00", "temperature": 18.0}]
    assert schedule_window_end(nacht, datetime(2026, 11, 2, 23, 0)) == datetime(2026, 11, 3, 6, 0)
    ganz = [{"days": [], "start": "00:00", "end": "00:00", "temperature": 21.0}]
    assert schedule_window_end(ganz, datetime(2026, 11, 2, 12, 0)) is None
