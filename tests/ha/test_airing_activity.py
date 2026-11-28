"""Lüften gewollt, solange ein Gerät läuft (Sportzimmer: Crosstrainer, Fahrrad)."""

from __future__ import annotations

from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from custom_components.raumklima.const import DOMAIN
from custom_components.raumklima.ventilation import VENT_PLEASE_CLOSE

from .conftest import WINDOW, FakeTrv
from .test_airing_phases import _setup_room, advance

POWER = "sensor.crosstrainer_power"
SWITCH = "switch.fahrrad"


async def test_leistung_ueber_grenze_ist_gewolltes_lueften(hass: HomeAssistant, trv: FakeTrv, sensors: None) -> None:
    hass.states.async_set(POWER, "85", {"unit_of_measurement": "W", "device_class": "power", "friendly_name": "Crosstrainer"})
    _hub, room = await _setup_room(hass, long_airing_minutes=0, airing_activity=[POWER, SWITCH], airing_activity_watts=5)
    hass.states.async_set(WINDOW, "on", {"device_class": "window"})
    await hass.async_block_till_done()
    await advance(hass, 12)
    assert hass.states.get("climate.bad").attributes.get("airing_phase") == "activity"
    c = hass.data[DOMAIN]["rooms"][room.entry_id]
    assert c.vent._activity_quiet(VENT_PLEASE_CLOSE, True) is True


async def test_nachlauf_und_danach_normal(hass: HomeAssistant, trv: FakeTrv, sensors: None) -> None:
    hass.states.async_set(SWITCH, "on", {"friendly_name": "Fahrrad"})
    _hub, room = await _setup_room(hass, long_airing_minutes=0, airing_activity=[SWITCH], airing_activity_after=15)
    c = hass.data[DOMAIN]["rooms"][room.entry_id]
    now = dt_util.now()
    assert c.vent.activity(now) == "Fahrrad"
    hass.states.async_set(SWITCH, "off", {"friendly_name": "Fahrrad"})
    await hass.async_block_till_done()
    assert c.vent.activity(now + timedelta(minutes=10)) == "Fahrrad"  # Nachlauf
    assert c.vent.activity(now + timedelta(minutes=20)) is None


async def test_unter_grenze_kein_gewolltes_lueften(hass: HomeAssistant, trv: FakeTrv, sensors: None) -> None:
    hass.states.async_set(POWER, "1.2", {"unit_of_measurement": "W", "device_class": "power"})
    _hub, room = await _setup_room(hass, airing_activity=[POWER], airing_activity_watts=5)
    c = hass.data[DOMAIN]["rooms"][room.entry_id]
    assert c.vent.activity() is None
