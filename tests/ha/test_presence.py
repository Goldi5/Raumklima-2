"""Präsenzmelder: leeren Raum absenken, „jemand zu Hause“, Lichtsignal nur bei Anwesenheit."""

from __future__ import annotations

from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_fire_time_changed
from pytest_homeassistant_custom_component.typing import WebSocketGenerator

from .conftest import FakeTrv
from .test_features import _setup

RADAR = "binary_sensor.wohnen_praesenz"
PIR = "binary_sensor.wohnen_bewegung"


def _radar(hass: HomeAssistant, on: bool) -> None:
    hass.states.async_set(RADAR, "on" if on else "off", {"device_class": "occupancy"})


def _pir(hass: HomeAssistant, on: bool) -> None:
    hass.states.async_set(PIR, "on" if on else "off", {"device_class": "motion"})


async def _later(hass: HomeAssistant, freezer, minutes: float) -> None:
    freezer.tick(timedelta(minutes=minutes))
    async_fire_time_changed(hass, dt_util.utcnow())
    await hass.async_block_till_done()


async def test_empty_room_is_lowered_and_comes_back(hass: HomeAssistant, trv: FakeTrv, sensors, freezer) -> None:
    _radar(hass, True)
    _hub, room = await _setup(hass, room_type="living", presence_sensors=[RADAR])
    c = room.runtime_data
    wish = c.target_temp
    assert c.occupied is True
    assert trv.setpoint == wish

    _radar(hass, False)
    await hass.async_block_till_done()
    await _later(hass, freezer, 4)  # Nachlauf mmWave (3 min) vorbei
    assert c.occupied is False
    assert trv.setpoint == wish  # Wartezeit (30 min) läuft noch

    await _later(hass, freezer, 31)
    on, target, reason = c.plan()
    assert reason == "room_empty"
    assert target == wish - 1.5
    assert trv.setpoint == wish - 1.5
    assert hass.states.get("climate.bad").attributes["room_eco"] is True

    _radar(hass, True)  # jemand kommt rein → sofort zurück
    await hass.async_block_till_done()
    assert c.plan()[2] == "normal"
    assert trv.setpoint == wish


async def test_pir_only_does_not_lower_automatically(hass: HomeAssistant, trv: FakeTrv, sensors, freezer) -> None:
    _pir(hass, False)
    _hub, room = await _setup(hass, room_type="living", presence_sensors=[PIR])
    c = room.runtime_data
    await _later(hass, freezer, 25)
    assert c.occupied is False
    await _later(hass, freezer, 40)
    assert c.plan()[2] == "normal"  # „Automatisch“: nur mit mmWave
    assert c.settings_summary()["presence_sensors"] == {PIR: "pir"}


async def test_pir_switched_on_lowers_after_long_hold(hass: HomeAssistant, trv: FakeTrv, sensors, freezer) -> None:
    _pir(hass, True)
    _hub, room = await _setup(hass, room_type="bedroom", presence_sensors=[PIR], room_eco="on", room_eco_after=10)
    c = room.runtime_data
    _pir(hass, False)
    await hass.async_block_till_done()
    await _later(hass, freezer, 15)
    assert c.occupied is True  # PIR: 20 min Nachlauf
    await _later(hass, freezer, 16)  # 31 min: seit 11 min leer
    assert c.plan()[2] == "room_empty"


async def test_radar_keeps_home_occupied(hass: HomeAssistant, trv: FakeTrv, sensors, freezer) -> None:
    hass.states.async_set("zone.home", "0", {"latitude": 52.5, "longitude": 13.4, "radius": 100})
    hass.states.async_set("person.b", "not_home", {"device_trackers": []})
    _radar(hass, True)
    hub, _room = await _setup(
        hass, {"residents": ["person.b"], "zone": "zone.home", "away_delay": 10}, room_type="living", presence_sensors=[RADAR]
    )
    h = hub.runtime_data
    await _later(hass, freezer, 30)
    assert h.stage == "home"
    assert h.sensed == ["Bad"]
    assert not h.nobody_home

    _radar(hass, False)
    await hass.async_block_till_done()
    await _later(hass, freezer, 20)
    assert h.sensed == []
    assert h.stage == "away_short"


async def test_pir_does_not_count_for_home_by_default(hass: HomeAssistant, trv: FakeTrv, sensors, freezer) -> None:
    hass.states.async_set("zone.home", "0", {"latitude": 52.5, "longitude": 13.4, "radius": 100})
    hass.states.async_set("person.b", "not_home", {"device_trackers": []})
    _pir(hass, True)
    hub, _room = await _setup(hass, {"residents": ["person.b"], "zone": "zone.home", "away_delay": 10}, presence_sensors=[PIR])
    h = hub.runtime_data
    await _later(hass, freezer, 15)
    assert h.sensed == []
    assert h.stage == "away_short"
    hass.config_entries.async_update_entry(hub, options={**hub.options, "home_sensors": "all"})
    await hass.async_block_till_done()
    await _later(hass, freezer, 1)
    assert hub.runtime_data.sensed == ["Bad"]


async def test_vacation_ignores_sensors(hass: HomeAssistant, trv: FakeTrv, sensors, freezer) -> None:
    hass.states.async_set("zone.home", "0", {"latitude": 52.5, "longitude": 13.4, "radius": 100})
    hass.states.async_set("person.b", "not_home", {"device_trackers": []})
    _radar(hass, True)
    hub, _room = await _setup(hass, {"residents": ["person.b"], "zone": "zone.home"}, presence_sensors=[RADAR])
    h = hub.runtime_data
    h.set_vacation(True)
    await hass.async_block_till_done()
    assert h.stage == "away_long"
    assert h.vacation is True  # Katze vor dem Radar beendet den Urlaub nicht


async def test_websocket_presence_live(hass: HomeAssistant, trv: FakeTrv, sensors, hass_ws_client: WebSocketGenerator) -> None:
    _radar(hass, True)
    _hub, room = await _setup(hass, room_type="living")
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": "raumklima/room/update", "entry_id": room.entry_id, "changes": {"presence_sensors": [RADAR], "room_eco_drop": 2}}
    )
    msg = await client.receive_json()
    assert msg["result"] == {"ok": True, "reloaded": False}
    c = room.runtime_data
    assert c.occupied is True and c.room_eco_drop == 2
    await client.send_json_auto_id({"type": "raumklima/config"})
    msg = await client.receive_json()
    assert {"id": RADAR, "name": msg["result"]["choices"]["presence"][0]["name"], "kind": "mmwave"} in msg["result"]["choices"]["presence"]


async def test_anwesenheit_aus_senkt_nicht_ab(hass: HomeAssistant, trv: FakeTrv, sensors, freezer) -> None:
    """Harter Schalter „Anwesenheit aus": Stufe zurück auf zuhause, keine Absenkung (Issue #10)."""
    from custom_components.raumklima.planning import STAGE_AWAY_LONG, STAGE_HOME

    hub_entry, room = await _setup(hass, room_type="living")
    c = room.runtime_data
    hub = c.hub
    wish = c.target_temp
    hub.stage = STAGE_AWAY_LONG

    hass.config_entries.async_update_entry(hub_entry, options={**hub_entry.options, "presence_off": True})
    await hass.async_block_till_done()

    assert hub.stage == STAGE_HOME
    on, target, reason = c.plan()
    assert on is True
    assert target == wish
    assert reason == "normal"



async def test_guests_only_for_selected_rooms(hass: HomeAssistant, setup) -> None:
    """„Gäste da" kann auf einzelne Räume begrenzt werden (#17)."""
    hub_entry_obj, room = setup
    hub = hub_entry_obj.runtime_data
    hub.set_guests(True)
    hub.stage = "guests"  # Zustand, den die Anwesenheitsauswertung sonst bei Abwesenheit setzt
    await hass.async_block_till_done()

    # ohne Auswahl gilt sie überall
    assert hub.stage_for_room(room.entry_id) == "guests"

    # Auswahl ohne diesen Raum: für ihn zählt die Abwesenheit weiter
    hub.config = {**hub.config, "guests_rooms": ["01ANDERERRAUM"]}
    assert hub.stage_for_room(room.entry_id) != "guests"

    # Müll aus einer alten Karte („undefined“) ist keine Auswahl – Gäste gelten wieder überall
    hub.config = {**hub.config, "guests_rooms": ["undefined"]}
    assert hub.stage_for_room(room.entry_id) == "guests"


async def test_arbeitsplatz_zone_hebt_wartezeit_auf(hass: HomeAssistant, setup, freezer) -> None:
    """Wer an einem Arbeitsplatz steht, ist sofort weg – ohne Wartezeit und ohne Vorheizen."""
    from custom_components.raumklima.const import (
        CONF_AWAY_DELAY,
        CONF_RESIDENTS,
        CONF_WORK_ZONE_MINUTES,
        CONF_WORK_ZONES,
        CONF_ZONE,
    )
    from custom_components.raumklima.shared import get_hub

    freezer.move_to("2026-06-15 09:00:00+00:00")
    hub = get_hub(hass, None)
    hass.states.async_set("zone.home", "1", {"latitude": 51.0, "longitude": 7.0, "radius": 34})
    hass.states.async_set("zone.schule", "0", {"friendly_name": "Schule", "latitude": 51.02, "longitude": 7.02, "radius": 60})
    hass.states.async_set("device_tracker.handy", "Schule", {"latitude": 51.02, "longitude": 7.02})
    hass.states.async_set("person.a", "Schule", {"device_trackers": ["device_tracker.handy"]})
    await hass.async_block_till_done()

    hub.config[CONF_RESIDENTS] = ["person.a"]
    hub.config[CONF_ZONE] = "zone.home"
    hub.config[CONF_AWAY_DELAY] = 30
    hub.config[CONF_WORK_ZONES] = []
    hub.config[CONF_WORK_ZONE_MINUTES] = 5
    hub.last_present = dt_util.utcnow() - timedelta(minutes=1)

    # ohne Arbeitsplatz-Zone: 30 Minuten Wartezeit
    hub._evaluate_presence()
    assert hub.stage == "home"

    # Zone eingetragen, aber erst seit 0 Minuten dort → noch keine Wirkung
    hub.config[CONF_WORK_ZONES] = ["zone.schule"]
    hub._work_since.clear()
    hub._evaluate_presence()
    assert hub.stage == "home"

    # seit 10 Minuten dort → sofort „kurz weg“
    hub._work_since["person.a"] = dt_util.utcnow() - timedelta(minutes=10)
    hub._evaluate_presence()
    assert hub.stage == "away_short"
    assert hub.persons["person.a"]["approaching"] is False
    assert any("alle am Arbeitsplatz" in str(e.get("why") or "") for e in hub.log.entries)


async def test_arbeitsplatz_hebt_wartezeit_nicht_fuer_andere_auf(hass: HomeAssistant, setup, freezer) -> None:
    """Nur wenn alle Bewohner am Arbeitsplatz sind, entfällt die Wartezeit.

    Steht eine Person am Arbeitsplatz und die andere ist gerade erst kurz weg, muss die
    normale Wartezeit weiter gelten – sonst wird sofort abgesenkt (Issue #61).
    """
    from custom_components.raumklima.const import (
        CONF_AWAY_DELAY,
        CONF_RESIDENTS,
        CONF_WORK_ZONE_MINUTES,
        CONF_WORK_ZONES,
        CONF_ZONE,
    )
    from custom_components.raumklima.shared import get_hub

    freezer.move_to("2026-06-15 09:00:00+00:00")
    hub = get_hub(hass, None)
    hass.states.async_set("zone.home", "1", {"latitude": 51.0, "longitude": 7.0, "radius": 34})
    hass.states.async_set("zone.schule", "0", {"friendly_name": "Schule", "latitude": 51.02, "longitude": 7.02, "radius": 60})
    hass.states.async_set("device_tracker.a", "Schule", {"latitude": 51.02, "longitude": 7.02})
    hass.states.async_set("person.a", "Schule", {"device_trackers": ["device_tracker.a"]})
    hass.states.async_set("device_tracker.b", "not_home")
    hass.states.async_set("person.b", "not_home", {"device_trackers": ["device_tracker.b"]})
    await hass.async_block_till_done()

    hub.config[CONF_RESIDENTS] = ["person.a", "person.b"]
    hub.config[CONF_ZONE] = "zone.home"
    hub.config[CONF_AWAY_DELAY] = 30
    hub.config[CONF_WORK_ZONES] = ["zone.schule"]
    hub.config[CONF_WORK_ZONE_MINUTES] = 5
    hub._work_since["person.a"] = dt_util.utcnow() - timedelta(minutes=10)
    hub.last_present = dt_util.utcnow() - timedelta(minutes=1)

    hub._evaluate_presence()
    assert hub.stage == "home", "Person B ist nicht am Arbeitsplatz – die Wartezeit läuft noch"


async def test_anwesenheit_erst_nach_wartezeit(hass: HomeAssistant, trv: FakeTrv, sensors, freezer) -> None:
    """Die Anwesenheits-Temperatur greift erst, wenn der Melder die Wartezeit gesehen hat."""
    _radar(hass, True)
    _hub, room = await _setup(
        hass,
        room_type="living",
        presence_sensors=[RADAR],
        presence_target=21.0,
        presence_delay_min=5,
    )
    c = room.runtime_data
    c.target_temp = 19.0

    assert c.occupied is True
    assert c.plan()[2] != "presence", "ohne Wartezeit noch kein Anwesenheits-Ziel"

    await _later(hass, freezer, 6)
    on, target, reason = c.plan()
    assert reason == "presence"
    assert target == 21.0
    assert trv.setpoint == 21.0


async def test_anwesenheit_ablauf_wie_gewuenscht(hass: HomeAssistant, trv: FakeTrv, sensors, freezer) -> None:
    """Melder im Raum, 21 °C bei Anwesenheit: nach 5 min belegt heizen, nach 5 min ohne Belegung zurück."""
    _radar(hass, False)
    _hub, room = await _setup(hass, room_type="office", presence_sensors=[RADAR], presence_target=21.0)
    c = room.runtime_data
    await c.async_set_target(18.5)
    await _later(hass, freezer, 1)
    assert trv.setpoint == 18.5
    assert c.room_eco_enabled() is False, "mit Anwesenheits-Temperatur senkt „Automatisch“ nicht zusätzlich ab"

    _radar(hass, True)
    await hass.async_block_till_done()
    await _later(hass, freezer, 4)
    assert c.plan()[2] != "presence", "erst nach 5 min (Standard)"
    await _later(hass, freezer, 2)
    assert c.plan()[1:] == (21.0, "presence")
    assert trv.setpoint == 21.0
    assert hass.states.get("climate.bad").attributes["presence_heat"] is True

    _radar(hass, False)  # Raum verlassen
    await hass.async_block_till_done()
    await _later(hass, freezer, 4)
    assert trv.setpoint == 21.0, "kurz raus: bleibt"
    _radar(hass, True)  # wieder da, bevor 5 min um sind
    await hass.async_block_till_done()
    assert c.plan()[1:] == (21.0, "presence"), "kein neues Warten nach kurzer Pause"

    _radar(hass, False)
    await hass.async_block_till_done()
    await _later(hass, freezer, 6)
    assert c.plan()[1:] == (18.5, "normal"), "nach 5 min ohne Belegung wieder der Wert von vorher"
    assert trv.setpoint == 18.5


async def test_anwesenheit_pir_nur_wenn_gewaehlt(hass: HomeAssistant, trv: FakeTrv, sensors, freezer) -> None:
    """Ein Bewegungsmelder (auch ein Haustier) heizt nicht hoch – außer „auch PIR“ ist an."""
    _pir(hass, True)
    _hub, room = await _setup(hass, room_type="office", presence_sensors=[PIR], presence_target=21.0, presence_delay_min=0)
    c = room.runtime_data
    c.target_temp = 18.5
    await _later(hass, freezer, 1)
    assert c.plan()[2] != "presence"

    c.apply_live_options({"presence_pir": True})
    await hass.async_block_till_done()
    assert c.plan()[1:] == (21.0, "presence")


async def test_leer_seit_ueberlebt_neustart(hass: HomeAssistant, trv: FakeTrv, sensors, freezer) -> None:
    """#87: nach dem Neustart gilt der gespeicherte „leer seit“-Zeitpunkt, solange niemand kam."""
    _radar(hass, False)
    _hub, room = await _setup(hass, room_type="living", presence_sensors=[RADAR])
    c = room.runtime_data
    vorher = dt_util.utcnow() - timedelta(hours=2)
    c._restored_empty = vorher  # wie aus dem Speicher geladen
    c.update_presence()
    assert c.occupied is False
    assert c._empty_since == vorher
    assert c.room_eco_applies() is True  # Wartezeit (30 min) längst vorbei – sofort absenken
    assert c._stored_data()["empty_since"] == vorher.isoformat()

    _radar(hass, True)  # jemand kommt: gespeicherter Wert ist verbraucht
    await hass.async_block_till_done()
    assert c._restored_empty is None
    assert c.occupied is True


async def test_helfer_als_melder_wird_gespeichert(hass: HomeAssistant, trv: FakeTrv, sensors, hass_ws_client: WebSocketGenerator) -> None:
    """#70: ein Helfer/Schalter unter „Melder“ wird gespeichert und zählt wie ein PIR."""
    hass.states.async_set("input_boolean.gast_belegt", "on")
    _hub, room = await _setup(hass, room_type="living")
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": "raumklima/room/update", "entry_id": room.entry_id, "changes": {"presence_sensors": ["input_boolean.gast_belegt", "switch.pc"]}}
    )
    msg = await client.receive_json()
    assert msg["success"], msg
    c = room.runtime_data
    assert c.presence_sensors == ["input_boolean.gast_belegt", "switch.pc"]
    assert c.sensor_kinds()["input_boolean.gast_belegt"] == "pir"
    assert c.occupied is True
    # Fremdes bleibt draußen
    await client.send_json_auto_id(
        {"type": "raumklima/room/update", "entry_id": room.entry_id, "changes": {"presence_sensors": ["light.flur"]}}
    )
    assert not (await client.receive_json())["success"]


async def test_fremdwaerme_kamin(hass: HomeAssistant, trv: FakeTrv, sensors) -> None:
    """#83: brennt der Ofen, bleibt das Thermostat zu – mit Nachlauf, dann regelt Raumklima wieder."""
    hass.states.async_set("input_boolean.ofen", "on")
    _hub, room = await _setup(hass, room_type="living", external_heat_entity="input_boolean.ofen", external_heat_after=30)
    c = room.runtime_data
    on, _target, reason = c.plan()
    assert (on, reason) == (False, "external_heat")
    assert c.status == "external_heat"
    assert c.settings_summary()["external_heat_active"] is True
    # bewusst ausgeschaltet: kein „Dauerbetrieb“, kein „Sollwert nicht übernommen“
    assert c._planned_off() is True
    assert c._setpoint_off_minutes(dt_util.utcnow()) is None

    # Ofen aus: Nachlauf (30 min) hält die Thermostate noch zu
    hass.states.async_set("input_boolean.ofen", "off")
    await hass.async_block_till_done()
    assert c.plan()[2] == "external_heat"
    # ohne Nachlauf regelt Raumklima sofort wieder
    c.config["external_heat_after"] = 0
    assert c.plan()[2] != "external_heat"
    assert c.plan()[0] is True
    assert c._planned_off() is False
    assert await hass.config_entries.async_unload(room.entry_id)


async def test_fremdwaerme_neustart_ohne_nachlauf(hass: HomeAssistant, trv: FakeTrv, sensors) -> None:
    """#83: „unbekannt → aus“ beim Neustart ist kein Ausgehen des Ofens – kein Nachlauf."""
    hass.states.async_set("binary_sensor.ofen", "unknown")
    _hub, room = await _setup(hass, room_type="living", external_heat_entity="binary_sensor.ofen", external_heat_after=30)
    c = room.runtime_data
    assert c.plan()[2] != "external_heat"
    hass.states.async_set("binary_sensor.ofen", "off")
    await hass.async_block_till_done()
    assert c.plan()[2] != "external_heat"
    assert c.plan()[0] is True


async def test_fremdwaerme_funkaussetzer_behaelt_nachlauf(hass: HomeAssistant, trv: FakeTrv, sensors) -> None:
    """#83: an → nicht verfügbar → aus ist ein echtes Ausgehen – der Nachlauf gilt."""
    hass.states.async_set("binary_sensor.ofen", "on")
    _hub, room = await _setup(hass, room_type="living", external_heat_entity="binary_sensor.ofen", external_heat_after=30)
    c = room.runtime_data
    hass.states.async_set("binary_sensor.ofen", "unavailable")
    await hass.async_block_till_done()
    assert c.plan()[2] != "external_heat"  # unklar: Raumklima regelt normal
    hass.states.async_set("binary_sensor.ofen", "off")
    await hass.async_block_till_done()
    assert c.plan()[2] == "external_heat"
    hass.states.async_set("binary_sensor.ofen", "off", {"x": 1})  # nur Attribut
    await hass.async_block_till_done()
    assert c._ext_heat_timer is not None
    assert await hass.config_entries.async_unload(room.entry_id)


async def test_haengender_fuehler_notbetrieb(hass: HomeAssistant, trv: FakeTrv, sensors) -> None:
    """#94: Fühler sendet nichts mehr und lässt seinen Wert stehen, das TRV bewegt sich – Notbetrieb."""
    from datetime import timedelta

    _hub, room = await _setup(hass, room_type="living")
    c = room.runtime_data
    assert c.ext_sensor_ok is True
    # Fühler seit 3 h stumm, Wert seitdem gleich; TRV hat sich um 5 K bewegt
    past = dt_util.utcnow() - timedelta(hours=3)
    c._ext_changed_at = past
    c._trv_at_ext_change = (c.trv_temperature or 20.0) - 5.0
    state = hass.states.get(c.temp_sensor)
    hass.states.async_set(c.temp_sensor, state.state, state.attributes, timestamp=past.timestamp())
    assert c.sensor_age_minutes >= 170
    assert c.ext_sensor_frozen is True
    assert c.ext_sensor_ok is False
    assert c.current_temperature == c.trv_temperature

    # ruhiger Wert, TRV unverändert: bleibt gültig (#14)
    c._trv_at_ext_change = c.trv_temperature
    assert c.ext_sensor_frozen is False
    assert c.ext_sensor_ok is True


async def test_handverstellung_waehrend_anwesenheit_gilt(hass: HomeAssistant, trv: FakeTrv, sensors, freezer) -> None:
    """#122: Wer bei aktiver Anwesenheits-Temperatur von Hand verstellt, behält seinen Wert."""
    _radar(hass, True)
    _hub, room = await _setup(hass, room_type="office", presence_sensors=[RADAR], presence_target=21.0)
    c = room.runtime_data
    await _later(hass, freezer, 6)
    assert c.plan()[1:] == (21.0, "presence")
    await c.async_set_target(19.5)
    await _later(hass, freezer, 1)
    assert c.plan()[1:] == (19.5, "manual")


async def test_boost_schlaegt_hoehere_anwesenheit_nicht(hass: HomeAssistant, trv: FakeTrv, sensors, freezer) -> None:
    """#134: Boost und Anwesenheit zugleich: es gilt die höhere Temperatur."""
    _radar(hass, False)
    _hub, room = await _setup(hass, room_type="office", presence_sensors=[RADAR], presence_target=23.0)
    c = room.runtime_data
    await c.async_set_target(18.5)
    _radar(hass, True)
    await hass.async_block_till_done()
    await _later(hass, freezer, 6)
    assert c.plan()[1:] == (23.0, "presence")

    c.boost_temperature = 21.0
    c.boost_until = dt_util.utcnow() + timedelta(minutes=30)
    assert c.plan()[1] == 23.0, "Anwesenheit verlangt mehr als der Boost: 23 °C gelten"
    c.boost_temperature = 25.0
    assert c.plan()[1:] == (25.0, "boost"), "höherer Boost bleibt"
