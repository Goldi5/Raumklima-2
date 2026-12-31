"""Neue Funktionen: CO₂, Kalender, Sonne/Frostnacht, Geräte-Auslöser, CSV-Export."""

from __future__ import annotations

from datetime import date, timedelta
from unittest.mock import patch

from homeassistant.components.device_automation import DeviceAutomationType
from homeassistant.core import HomeAssistant, SupportsResponse
from homeassistant.helpers import device_registry as dr
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_get_device_automations

from custom_components.raumklima.const import DOMAIN
from custom_components.raumklima.planning import ForecastHour
from custom_components.raumklima.room_dehumidify import DehumidifierManager

from .conftest import SENSOR, WINDOW, FakeTrv, hub_entry, room_entry

CO2 = "sensor.bad_co2"


async def _setup(hass: HomeAssistant, hub_opts: dict | None = None, **room_opts) -> tuple[MockConfigEntry, MockConfigEntry]:
    hub = hub_entry(**(hub_opts or {}))
    hub.add_to_hass(hass)
    room = room_entry(**room_opts)
    room.add_to_hass(hass)
    assert await hass.config_entries.async_setup(hub.entry_id)
    await hass.async_block_till_done()
    return hub, room


# ------------------------------------------------------------------ CO₂
async def test_co2_asks_to_air(hass: HomeAssistant, trv: FakeTrv, sensors) -> None:
    hass.states.async_set(CO2, "650", {"unit_of_measurement": "ppm", "device_class": "carbon_dioxide"})
    await _setup(hass, co2_sensor=CO2)
    assert hass.states.get("climate.bad").attributes["co2"] == 650
    hass.states.async_set(CO2, "1300", {"unit_of_measurement": "ppm", "device_class": "carbon_dioxide"})
    await hass.async_block_till_done()
    attrs = hass.states.get("climate.bad").attributes
    assert attrs["ventilation"] == "please_open"
    assert attrs["ventilation_reason"] == "co2"


# ------------------------------------------------------------------ Kalender
async def test_calendar_vacation_and_homeoffice(hass: HomeAssistant, trv: FakeTrv, sensors) -> None:
    hass.states.async_set("calendar.familie", "off", {"message": ""})
    hass.states.async_set("zone.home", "0", {"latitude": 52.5, "longitude": 13.4, "radius": 100})
    hass.states.async_set("person.b", "not_home", {"device_trackers": []})
    hub, _room = await _setup(hass, {"calendar_entity": "calendar.familie", "residents": ["person.b"], "zone": "zone.home"})
    h = hub.runtime_data
    h.last_present = dt_util.utcnow() - timedelta(hours=1)

    hass.states.async_set("calendar.familie", "on", {"message": "Urlaub Ostsee"})
    await hass.async_block_till_done()
    assert h.calendar_mode == "away"
    assert h.stage == "away_long"
    assert trv.setpoint < 22.0  # abgesenkt

    hass.states.async_set("calendar.familie", "on", {"message": "Homeoffice"})
    await hass.async_block_till_done()
    assert h.calendar_mode == "home"
    assert h.stage == "guests"
    assert trv.setpoint == 22.0


async def test_homeoffice_schalter_zeigt_kalender(hass: HomeAssistant, trv: FakeTrv, sensors) -> None:
    """#130: Schalter ist an, wenn der Kalender Homeoffice meldet; aus gilt bis Terminende."""
    hass.states.async_set("calendar.familie", "off", {"message": ""})
    hub, _room = await _setup(hass, {"calendar_entity": "calendar.familie"})
    h = hub.runtime_data
    hass.states.async_set("calendar.familie", "on", {"message": "Homeoffice"})
    await hass.async_block_till_done()
    assert h.calendar_mode == "home"
    assert h.home_office_on is True
    h.set_home_office(False)
    assert h.home_office_skip is True
    assert h.home_office_on is False
    assert h.home_office_active is False
    # Termin vorbei → nächster Termin gilt wieder
    hass.states.async_set("calendar.familie", "off", {"message": ""})
    await hass.async_block_till_done()
    assert h.home_office_skip is False
    hass.states.async_set("calendar.familie", "on", {"message": "Homeoffice"})
    await hass.async_block_till_done()
    assert h.home_office_on is True


async def test_neustart_mit_homeoffice_senkt_raeume_nicht_kurz_ab(
    hass: HomeAssistant, trv: FakeTrv, sensors
) -> None:
    """Beim Start wartet die Anwesenheit auf den Kalender (Bastis Diagnose 9.12.).

    Vorher rechnete der erste Durchlauf mit ``calendar_mode=None``, senkte alle Räume für
    eine Sekunde ab und schrieb die Werte an die Thermostate; der Kalenderabruf hob sie
    gleich danach wieder auf.
    """
    hass.states.async_set("calendar.familie", "on", {"message": "Homeoffice"})
    hass.states.async_set("zone.home", "0", {"latitude": 52.5, "longitude": 13.4, "radius": 100})
    hass.states.async_set("person.b", "not_home", {"device_trackers": []})
    hub, _room = await _setup(
        hass, {"calendar_entity": "calendar.familie", "residents": ["person.b"], "zone": "zone.home"}
    )
    h = hub.runtime_data
    assert h.stage == "guests"
    h.last_present = dt_util.utcnow() - timedelta(hours=2)
    # Neustart nachstellen: Stufe kommt aus dem Speicher, der Kalender ist noch nicht da.
    h.stage = "guests"
    h.calendar_mode = None
    h._calendar_fetched = None
    with patch.object(h, "_maybe_refresh_calendar", lambda: None):  # Abruf läuft noch
        h._evaluate_presence(initial=True)
    assert h.stage == "guests", "ohne Kalender darf der Start nicht auf „kurz weg“ springen"
    assert trv.setpoint == 22.0, "in der ersten Sekunde darf kein Absenk-Sollwert rausgehen"


async def test_gaeste_grund_nennt_schalter_nur_wenn_er_an_ist(
    hass: HomeAssistant, trv: FakeTrv, sensors
) -> None:
    """Ein Homeoffice-Termin ist kein „Schalter Gäste da“ (falscher Log-Text)."""
    hass.states.async_set("calendar.familie", "on", {"message": "Homeoffice"})
    hass.states.async_set("zone.home", "0", {"latitude": 52.5, "longitude": 13.4, "radius": 100})
    hass.states.async_set("person.b", "not_home", {"device_trackers": []})
    hub, _room = await _setup(
        hass, {"calendar_entity": "calendar.familie", "residents": ["person.b"], "zone": "zone.home"}
    )
    h = hub.runtime_data
    h.guests = False
    h.calendar_mode = "home"
    h.calendar_summary = "Homeoffice"
    why = h._presence_why("guests")
    assert "Homeoffice" in why
    assert "Schalter" not in why
    h.guests = True
    assert "Schalter" in h._presence_why("guests")


async def test_homeoffice_verfaellt_wenn_alle_nachweislich_weg_sind(
    hass: HomeAssistant, trv: FakeTrv, sensors, freezer
) -> None:
    """Bastis Idee: Homeoffice im Kalender, aber alle sind weit weg → nach der Prüfzeit absenken.

    Die Meldung kommt genau einmal, nicht bei jedem Takt. Der Schalter „Gäste da“ und
    unbekannte Ortungen bleiben davon unberührt (siehe nächster Test).
    """
    hass.states.async_set("calendar.familie", "on", {"message": "Homeoffice"})
    hass.states.async_set("zone.home", "0", {"latitude": 52.5, "longitude": 13.4, "radius": 100})
    hass.states.async_set("person.b", "not_home", {"device_trackers": ["device_tracker.handy"]})
    hass.states.async_set(
        "device_tracker.handy", "not_home", {"latitude": 52.6, "longitude": 13.5, "gps_accuracy": 20}
    )
    hub, _room = await _setup(
        hass,
        {
            "calendar_entity": "calendar.familie",
            "residents": ["person.b"],
            "zone": "zone.home",
            "home_office_check_km": 1,
            "home_office_check_minutes": 90,
        },
    )
    h = hub.runtime_data
    h.last_present = dt_util.utcnow() - timedelta(hours=3)
    h._evaluate_presence()
    assert h.stage == "guests"

    def meldungen() -> int:
        return len([e for e in h.log.entries if "Kalender-Heim gilt nicht mehr" in str(e.get("msg") or "")])

    freezer.tick(timedelta(minutes=89))
    h._evaluate_presence()
    assert h.stage == "guests", "vor Ablauf der Prüfzeit gilt der Kalender weiter"

    freezer.tick(timedelta(minutes=2))
    h._evaluate_presence()
    assert h.stage == "away_short"
    assert meldungen() == 1

    freezer.tick(timedelta(minutes=5))
    h._evaluate_presence()
    assert h.stage == "away_short"
    assert meldungen() == 1, "kein Dauerfeuer bei jedem Takt"


async def test_homeoffice_pruefung_wartet_auf_bekannte_ortung(
    hass: HomeAssistant, trv: FakeTrv, sensors, freezer
) -> None:
    """Handy ohne Standort: der Kalender bleibt der Rückfall, es wird nicht abgesenkt."""
    hass.states.async_set("calendar.familie", "on", {"message": "Homeoffice"})
    hass.states.async_set("zone.home", "0", {"latitude": 52.5, "longitude": 13.4, "radius": 100})
    hass.states.async_set("person.b", "not_home", {"device_trackers": ["device_tracker.handy"]})
    hass.states.async_set("device_tracker.handy", "not_home")  # keine Koordinaten
    hub, _room = await _setup(
        hass,
        {
            "calendar_entity": "calendar.familie",
            "residents": ["person.b"],
            "zone": "zone.home",
            "home_office_check_km": 1,
            "home_office_check_minutes": 30,
        },
    )
    h = hub.runtime_data
    h.last_present = dt_util.utcnow() - timedelta(hours=3)
    freezer.tick(timedelta(hours=2))
    h._evaluate_presence()
    assert h.persons["person.b"]["distance_km"] is None
    assert h.stage == "guests", "ohne Ortung darf der Kalender nicht verfallen"


async def test_homeoffice_frist_ueberlebt_kurze_ortungsluecke(
    hass: HomeAssistant, trv: FakeTrv, sensors, freezer
) -> None:
    """Eine kurze Ortungslücke darf die Prüfzeit nicht wieder auf null setzen.

    Sonst käme die Frist bei einem Handy, das zwischendurch kurz keinen Standort
    meldet, nie zum Ablauf – genau das war bei Basti der Fall.
    """
    hass.states.async_set("calendar.familie", "on", {"message": "Homeoffice"})
    hass.states.async_set("zone.home", "0", {"latitude": 52.5, "longitude": 13.4, "radius": 100})
    hass.states.async_set("person.b", "not_home", {"device_trackers": ["device_tracker.handy"]})
    far = {"latitude": 52.6, "longitude": 13.5, "gps_accuracy": 20}
    hass.states.async_set("device_tracker.handy", "not_home", far)
    hub, _room = await _setup(
        hass,
        {
            "calendar_entity": "calendar.familie",
            "residents": ["person.b"],
            "zone": "zone.home",
            "home_office_check_km": 1,
            "home_office_check_minutes": 90,
        },
    )
    h = hub.runtime_data
    h.last_present = dt_util.utcnow() - timedelta(hours=3)
    h._evaluate_presence()
    assert h.stage == "guests"
    since = h._cal_home_away_since
    assert since is not None

    # Kurze Lücke: Tracker ohne Koordinaten – keine Anwesenheit, aber auch kein „weit weg“.
    freezer.tick(timedelta(minutes=45))
    hass.states.async_set("device_tracker.handy", "not_home")
    h._evaluate_presence()
    assert h.stage == "guests"
    assert h._cal_home_away_since == since, "Lücke setzt die Frist nicht zurück"

    # Ortung ist wieder da: die Frist läuft weiter und ist nach insgesamt > 90 min abgelaufen.
    freezer.tick(timedelta(minutes=46))
    hass.states.async_set("device_tracker.handy", "not_home", far)
    h._evaluate_presence()
    assert h.stage == "away_short"
    assert len([e for e in h.log.entries if "Kalender-Heim gilt nicht mehr" in str(e.get("msg") or "")]) == 1


async def test_homeoffice_frist_ueberlebt_neustart(
    hass: HomeAssistant, trv: FakeTrv, sensors, freezer
) -> None:
    """Die Prüfzeit wird gespeichert und nach einem Neustart weitergeführt (Basti)."""
    hass.states.async_set("calendar.familie", "on", {"message": "Homeoffice"})
    hass.states.async_set("zone.home", "0", {"latitude": 52.5, "longitude": 13.4, "radius": 100})
    hass.states.async_set("person.b", "not_home", {"device_trackers": ["device_tracker.handy"]})
    hass.states.async_set(
        "device_tracker.handy", "not_home", {"latitude": 52.6, "longitude": 13.5, "gps_accuracy": 20}
    )
    hub, _room = await _setup(
        hass,
        {
            "calendar_entity": "calendar.familie",
            "residents": ["person.b"],
            "zone": "zone.home",
            "home_office_check_km": 1,
            "home_office_check_minutes": 90,
        },
    )
    h = hub.runtime_data
    h.last_present = dt_util.utcnow() - timedelta(hours=3)

    # So, als wäre der Zeitpunkt vor dem Neustart gespeichert worden:
    h._cal_home_away_since = dt_util.utcnow() - timedelta(minutes=89)
    h._cal_home_expired = False
    h._evaluate_presence()
    assert h.stage == "guests", "89 min sind noch nicht abgelaufen"
    assert h._stored()["cal_home_away_since"] is not None
    assert h._stored()["cal_home_expired"] is False

    # Nach dem Neustart steht der gespeicherte Zeitpunkt weiter zur Verfügung.
    h._cal_home_away_since = dt_util.utcnow() - timedelta(minutes=91)
    h._evaluate_presence()
    assert h.stage == "away_short"
    assert len([e for e in h.log.entries if "Kalender-Heim gilt nicht mehr" in str(e.get("msg") or "")]) == 1


async def test_homeoffice_verfall_bleibt_nach_neustart_bestaetigt(
    hass: HomeAssistant, trv: FakeTrv, sensors, freezer
) -> None:
    """Ein bereits abgelaufener Kalender-Termin meldet sich nach dem Neustart nicht erneut."""
    hass.states.async_set("calendar.familie", "on", {"message": "Homeoffice"})
    hass.states.async_set("zone.home", "0", {"latitude": 52.5, "longitude": 13.4, "radius": 100})
    hass.states.async_set("person.b", "not_home", {"device_trackers": ["device_tracker.handy"]})
    hass.states.async_set(
        "device_tracker.handy", "not_home", {"latitude": 52.6, "longitude": 13.5, "gps_accuracy": 20}
    )
    hub, _room = await _setup(
        hass,
        {
            "calendar_entity": "calendar.familie",
            "residents": ["person.b"],
            "zone": "zone.home",
            "home_office_check_km": 1,
            "home_office_check_minutes": 90,
        },
    )
    h = hub.runtime_data
    h.last_present = dt_util.utcnow() - timedelta(hours=3)
    h._cal_home_away_since = dt_util.utcnow() - timedelta(hours=2)
    h._cal_home_expired = True
    h.stage = "away_short"  # so wurde es vor dem Neustart gespeichert

    h._evaluate_presence()
    assert h.stage == "away_short"
    assert not [e for e in h.log.entries if "Kalender-Heim gilt nicht mehr" in str(e.get("msg") or "")]


async def test_school_holidays_shift_morning_schedule(
    hass: HomeAssistant, trv: FakeTrv, sensors, freezer
) -> None:
    """Ein ganztägiger Ferientermin verschiebt nur das Morgenfenster."""
    from custom_components.raumklima.planning import schedule_target

    freezer.move_to("2026-06-15 14:00:00+00:00")  # 07:00 Ortszeit
    hass.states.async_set("calendar.school", "on", {"message": "Sommerferien"})
    events: list[dict] = [{"summary": "Sommerferien", "start": "2026-06-15", "end": "2026-06-17"}]

    async def _events(call):
        return {call.data["entity_id"]: {"events": events if call.data["entity_id"] == "calendar.school" else []}}

    hass.services.async_register("calendar", "get_events", _events, supports_response=SupportsResponse.ONLY)
    hub, room = await _setup(
        hass,
        {"school_calendar_entity": "calendar.school", "school_shift_minutes": 60},
        schedules=[{"start": "06:00", "end": "08:00", "temperature": 24.0}],
    )
    h = hub.runtime_data
    ctrl = room.runtime_data
    await h.async_check_calendar()
    assert h.school_holiday == "Sommerferien"
    assert ctrl.schedules[0]["start"] == "06:00"
    assert ctrl.plan_schedules[0]["start"] == "07:00"
    assert ctrl.plan_schedules[0]["end"] == "09:00"
    assert schedule_target(ctrl.plan_schedules, dt_util.now()) == 24.0
    assert h.school_holiday_dates == {date(2026, 6, 15), date(2026, 6, 16)}
    nxt = ctrl.next_plan_window(dt_util.now())
    assert nxt is not None and (nxt[0].hour, nxt[0].minute) == (7, 0)

    events = []
    await h.async_check_calendar()
    assert h.school_holiday is None
    assert ctrl.plan_schedules[0]["start"] == "06:00"


# ------------------------------------------------------------------ Wetter
def _forecast(now, conds, temps=None):
    return [ForecastHour(now + timedelta(hours=i), (temps or [5] * len(conds))[i], c) for i, c in enumerate(conds)]


async def test_sunny_room_heats_one_degree_less(hass: HomeAssistant, trv: FakeTrv, sensors) -> None:
    hass.states.async_set(SENSOR, "21.8")
    hub, room = await _setup(hass, solar_gain=True)
    h = hub.runtime_data
    controller = room.runtime_data
    h.forecast_hourly = _forecast(dt_util.utcnow(), ["sunny"] * 4)
    controller.on_hub_change()
    await hass.async_block_till_done()
    assert controller.plan() == (True, 21.0, "solar")
    assert trv.setpoint == 21.0
    # Sonne weg → wieder Wunschtemperatur
    h.forecast_hourly = _forecast(dt_util.utcnow(), ["cloudy"] * 4)
    controller.on_hub_change()
    await hass.async_block_till_done()
    assert trv.setpoint == 22.0


async def test_frost_night_halves_setback(hass: HomeAssistant, trv: FakeTrv, sensors) -> None:
    hub, room = await _setup(hass)
    h, controller = hub.runtime_data, room.runtime_data
    h.set_vacation(True)
    # Präsenz ist nicht eingerichtet → Stufe direkt setzen
    h.stage = "away_long"
    assert controller.plan()[1] == 16.0  # Bad: länger weg 16 °C
    h.forecast_hourly = _forecast(dt_util.utcnow(), ["clear-night"] * 6, temps=[-2, -4, -7, -8, -6, -4])
    assert controller.plan()[1] == 19.0  # halb so tief: (16 + 22) / 2
    assert controller.frost_night_low == -8


# ------------------------------------------------------------------ Geräte-Auslöser
async def test_device_triggers(hass: HomeAssistant, trv: FakeTrv, sensors) -> None:
    _hub, room = await _setup(hass)
    registry = dr.async_get(hass)
    if hasattr(registry, "async_get_device_by_identifier"):
        # ab Home Assistant 2026.3 ersetzt async_get_device(identifiers=…) diese Form
        device = registry.async_get_device_by_identifier((DOMAIN, room.entry_id), room.entry_id)
    else:
        device = registry.async_get_device(identifiers={(DOMAIN, room.entry_id)})
    triggers = await async_get_device_automations(hass, DeviceAutomationType.TRIGGER, device.id)
    types = {t["type"] for t in triggers}
    assert {"window_opened", "vent_please_open", "heating_paused"} <= types

    calls = []
    hass.services.async_register("test", "record", lambda call: calls.append(call.data))
    assert await async_setup_component(
        hass,
        "automation",
        {
            "automation": {
                "trigger": {"platform": "device", "domain": DOMAIN, "device_id": device.id, "type": "window_opened"},
                "action": {"service": "test.record", "data": {"ok": True}},
            }
        },
    )
    hass.states.async_set(WINDOW, "on")
    await hass.async_block_till_done()
    assert calls == [{"ok": True}]


# ------------------------------------------------------------------ CSV
async def test_csv_export(hass: HomeAssistant, trv: FakeTrv, sensors, hass_ws_client) -> None:
    hub, _room = await _setup(hass)
    hub.runtime_data.insights._on_tick(dt_util.utcnow())
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "raumklima/report/export"})
    msg = await client.receive_json()
    assert msg["success"], msg
    assert msg["result"]["filename"].endswith(".csv")
    lines = msg["result"]["csv"].strip().split("\n")
    assert lines[0].startswith("Datum;Raum;")
    assert len(lines) == 2 and ";Bad;" in lines[1]


def test_dashboard_slug() -> None:
    """Standard-Dashboardpfad einer Wohnung (auch für das automatische Anlegen)."""
    from custom_components.raumklima.hub import dashboard_slug

    assert dashboard_slug("Wohnung B") == "heizung-wohnung-b"
    assert dashboard_slug("Allgemein") == "heizung"
    assert dashboard_slug("Ferien Wohnung") == "heizung-ferien-wohnung"
    assert dashboard_slug("Größe") == "heizung-groesse"
    assert dashboard_slug("") == "heizung"



async def test_dehumidifier_switches_at_humidity_limit(
    hass: HomeAssistant, trv: FakeTrv, sensors, freezer
) -> None:
    """Entfeuchter schaltet an der Feuchtegrenze und mit Hysterese wieder aus."""
    calls: list[str] = []

    async def _fake_call(self, entity: str, on: bool) -> None:
        calls.append("turn_on" if on else "turn_off")
        hass.states.async_set(entity, "on" if on else "off")

    _hub, room = await _setup(hass, dehumidifier_entity="switch.dehumidifier")
    hass.states.async_set("switch.dehumidifier", "off")
    ctrl = room.runtime_data
    limit = ctrl.vent.humidity_limit

    with patch.object(DehumidifierManager, "_call", _fake_call):
        trv.set(current_humidity=limit + 2)
        ctrl.dehumidifier.update()
        await hass.async_block_till_done()
        assert calls[-1] == "turn_on"
        assert ctrl.dehumidifier.active

        freezer.tick(timedelta(minutes=11))
        trv.set(current_humidity=limit - 6)
        ctrl.dehumidifier.update()
        await hass.async_block_till_done()
        assert calls[-1] == "turn_off"
        assert not ctrl.dehumidifier.active


async def test_dehumidifier_last_run(hass: HomeAssistant, trv: FakeTrv, sensors, freezer) -> None:
    """Letzter Lauf für die Gastseite: Steckdose an ohne Leistung zählt nicht, ein Neustart unterbricht nicht."""
    _hub, room = await _setup(hass, dehumidifier_entity="switch.dehumidifier", dehumidifier_power="sensor.watt")
    dry = room.runtime_data.dehumidifier

    def tick(minutes: int, switch: str, watt: str) -> dict:
        freezer.tick(timedelta(minutes=minutes))
        hass.states.async_set("switch.dehumidifier", switch)
        hass.states.async_set("sensor.watt", watt, {"unit_of_measurement": "W"})
        dry.update()
        return dry.run_info()

    with patch.object(DehumidifierManager, "_command"):
        first = tick(0, "off", "0")
        assert not first["on"] and not first["idle"] and first["last"] is None and not first["switched"]
        begun = tick(1, "on", "180")["since"]
        assert begun
        # Neustart mitten im Lauf
        again = DehumidifierManager(room.runtime_data)
        again.load(dry.dump())
        dry = again
        assert tick(20, "unavailable", "unavailable") is None
        assert tick(10, "on", "175")["since"] == begun
        done = tick(30, "on", "0.1")  # Tank voll: Steckdose bleibt an
        assert done["idle"] and not done["on"] and done["minutes"] == 60
        # Neustart: Steckdose meldet sich vor dem Leistungssensor – das ist noch kein Lauf
        early = tick(1, "on", "unavailable")
        assert early["on"] and early["since"] is None and not early["idle"]
        assert tick(5, "on", "0.1")["minutes"] == 60
        assert tick(300, "off", "0")["minutes"] == 60
        # Ein uralter Beginn wird nach langer Pause nicht weitergezählt
        tick(1, "on", "180")
        late = DehumidifierManager(room.runtime_data)
        late.load(dry.dump())
        dry = late
        assert tick(3 * 24 * 60, "off", "0")["minutes"] == 60


async def test_dehumidifier_wrong_power_sensor(hass: HomeAssistant, trv: FakeTrv, sensors, freezer) -> None:
    """Ein Leistungssensor, der nie Leistung zeigt, macht aus einem laufenden Gerät kein untätiges."""
    _hub, room = await _setup(hass, dehumidifier_entity="switch.dehumidifier", dehumidifier_power="sensor.falsch")
    dry = room.runtime_data.dehumidifier
    hass.states.async_set("sensor.falsch", "0.13", {"unit_of_measurement": "W"})
    with patch.object(DehumidifierManager, "_command"):
        hass.states.async_set("switch.dehumidifier", "off")
        dry.update()
        freezer.tick(timedelta(minutes=5))
        hass.states.async_set("switch.dehumidifier", "on")
        dry.update()
        info = dry.run_info()
        assert info["on"] and info["since"] and not info["idle"]
        freezer.tick(timedelta(minutes=50))
        hass.states.async_set("switch.dehumidifier", "off")
        dry.update()
        assert dry.run_info()["minutes"] == 50


async def test_dehumidifier_uses_own_on_and_off_thresholds(
    hass: HomeAssistant, trv: FakeTrv, sensors, freezer
) -> None:
    """Eigene Schwellen: an ab 65 %, aus unter 55 % – unabhängig vom Lüfthinweis."""
    calls: list[str] = []

    async def _fake_call(self, entity: str, on: bool) -> None:
        calls.append("turn_on" if on else "turn_off")
        hass.states.async_set(entity, "on" if on else "off")

    _hub, room = await _setup(
        hass,
        dehumidifier_entity="switch.dehumidifier",
        dehumidifier_on=65,
        dehumidifier_off=55,
    )
    hass.states.async_set("switch.dehumidifier", "off")
    ctrl = room.runtime_data
    assert ctrl.dehumidifier.on_limit == 65
    assert ctrl.dehumidifier.off_limit == 55

    with patch.object(DehumidifierManager, "_call", _fake_call):
        trv.set(current_humidity=64)
        ctrl.dehumidifier.update()
        await hass.async_block_till_done()
        assert calls == []

        trv.set(current_humidity=66)
        ctrl.dehumidifier.update()
        await hass.async_block_till_done()
        assert calls[-1] == "turn_on"
        assert ctrl.dehumidifier.active

        freezer.tick(timedelta(minutes=11))
        trv.set(current_humidity=56)
        ctrl.dehumidifier.update()
        await hass.async_block_till_done()
        assert calls[-1] == "turn_on"
        assert ctrl.dehumidifier.active

        freezer.tick(timedelta(minutes=11))
        trv.set(current_humidity=54)
        ctrl.dehumidifier.update()
        await hass.async_block_till_done()
        assert calls[-1] == "turn_off"
        assert not ctrl.dehumidifier.active


async def test_dehumidifier_waits_for_delay(
    hass: HomeAssistant, trv: FakeTrv, sensors, freezer
) -> None:
    """Eine kurze Feuchtespitze darf den Entfeuchter nicht sofort starten."""
    calls: list[str] = []

    async def _fake_call(self, entity: str, on: bool) -> None:
        calls.append("turn_on" if on else "turn_off")
        hass.states.async_set(entity, "on" if on else "off")

    _hub, room = await _setup(
        hass,
        dehumidifier_entity="switch.dehumidifier",
        dehumidifier_on=65,
        dehumidifier_off=55,
        dehumidifier_delay=10,
    )
    hass.states.async_set("switch.dehumidifier", "off")
    ctrl = room.runtime_data
    with patch.object(DehumidifierManager, "_call", _fake_call):
        trv.set(current_humidity=66)
        ctrl.dehumidifier.update()
        await hass.async_block_till_done()
        assert calls == []
        freezer.tick(timedelta(minutes=9))
        ctrl.dehumidifier.update()
        await hass.async_block_till_done()
        assert calls == []
        freezer.tick(timedelta(minutes=2))
        ctrl.dehumidifier.update()
        await hass.async_block_till_done()
        assert calls[-1] == "turn_on"
        assert ctrl.dehumidifier.active


async def test_dehumidifier_counts_energy(
    hass: HomeAssistant, trv: FakeTrv, sensors
) -> None:
    """Ein kWh-Zähler wird mitgezählt; ohne Zähler bleibt der Verbrauch 0."""
    hass.states.async_set("sensor.dehumidifier_energy", "100.0", {"unit_of_measurement": "kWh", "device_class": "energy"})
    _hub, room = await _setup(
        hass,
        dehumidifier_entity="switch.dehumidifier",
        dehumidifier_energy="sensor.dehumidifier_energy",
    )
    hass.states.async_set("switch.dehumidifier", "off")
    ctrl = room.runtime_data
    ctrl.dehumidifier.update()
    assert ctrl.dehumidifier.energy_kwh == 0
    hass.states.async_set("sensor.dehumidifier_energy", "100.5", {"unit_of_measurement": "kWh", "device_class": "energy"})
    ctrl.dehumidifier.update()
    assert ctrl.dehumidifier.energy_kwh == 0.5
    hass.states.async_set("sensor.dehumidifier_energy", "101.0", {"unit_of_measurement": "kWh", "device_class": "energy"})
    ctrl.dehumidifier.update()
    assert ctrl.dehumidifier.energy_kwh == 1.0


async def test_dehumidifier_switched_outside_shows_at_once(
    hass: HomeAssistant, trv: FakeTrv, sensors
) -> None:
    """Von außen eingeschaltet (App, Taster): Raum zeigt es sofort, mit Laufzeit."""
    hass.states.async_set("switch.dehumidifier", "off")
    await _setup(hass, dehumidifier_entity="switch.dehumidifier")
    assert hass.states.get("climate.bad").attributes["dehumidifier_active"] is False

    async def _no_call(self, entity: str, on: bool) -> None:
        return None

    with patch.object(DehumidifierManager, "_call", _no_call):
        hass.states.async_set("switch.dehumidifier", "on")
        await hass.async_block_till_done()
        attrs = hass.states.get("climate.bad").attributes
        assert attrs["dehumidifier_active"] is True
        assert attrs["dehumidifier_since"] is not None

        hass.states.async_set("switch.dehumidifier", "off")
        await hass.async_block_till_done()
    attrs = hass.states.get("climate.bad").attributes
    assert attrs["dehumidifier_active"] is False
    assert attrs["dehumidifier_since"] is None


def test_dehumidifier_off_threshold_never_reaches_on_threshold() -> None:
    """Eine versehentlich zu hohe Ausschaltschwelle wird auf 1 % Abstand begrenzt."""
    ctrl = type("Ctrl", (), {"config": {"dehumidifier_on": 65.0, "dehumidifier_off": 70.0}})
    ctrl.vent = type("Vent", (), {"humidity_limit": 75.0})()
    manager = object.__new__(DehumidifierManager)
    manager.c = ctrl
    assert manager.on_limit == 65
    assert manager.off_limit == 64
