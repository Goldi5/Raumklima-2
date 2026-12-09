"""#121: Der einzige Ventilsensor der Anlage darf nicht in fremden Räumen landen.

Der letzte Suchschritt in ``valve_finder`` („nur ein passender Sensor") nahm bewusst einen
einzigen, bereichslosen Ventilsensor. Sobald die Anlage aber mehrere Räume hat und nur eines
davon eine Ventilstellung meldet, bekamen *alle* anderen Räume diese eine Stellung – nach einem
Neustart stand dann überall das Ventil des einen Raums.
"""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.raumklima.const import CONF_NAME, CONF_TRV, DOMAIN
from custom_components.raumklima.shared import domain_data
from custom_components.raumklima.valve_finder import ValveFinder


def _entry(hass: HomeAssistant) -> str:
    entry = MockConfigEntry(domain="demo")
    entry.add_to_hass(hass)
    return entry.entry_id


def _device(hass: HomeAssistant, entry_id: str, key: str, name: str) -> str:
    return dr.async_get(hass).async_get_or_create(
        config_entry_id=entry_id, identifiers={("demo", key)}, name=name
    ).id


def _climate(hass: HomeAssistant, key: str, device_id: str) -> str:
    entry = er.async_get(hass).async_get_or_create(
        "climate", "demo", f"climate-{key}", suggested_object_id=f"trv_{key}", device_id=device_id
    )
    hass.states.async_set(entry.entity_id, "heat", {"temperature": 20.0})
    return entry.entity_id


def _valve_sensor(hass: HomeAssistant, key: str, device_id: str | None) -> str:
    entry = er.async_get(hass).async_get_or_create(
        "sensor", "demo", f"valve-{key}", suggested_object_id=f"ventil_{key}_position", device_id=device_id
    )
    hass.states.async_set(entry.entity_id, "0", {"unit_of_measurement": "%"})
    return entry.entity_id


async def test_fremder_ventilsensor_wird_nicht_uebernommen(hass: HomeAssistant) -> None:
    """Bad hat einen Sensor, die Küche keinen – ohne Bereiche, wie in der Meldung (#121)."""
    entry_id = _entry(hass)
    bad_dev = _device(hass, entry_id, "bad", "Ventil Bad unten")
    kueche_dev = _device(hass, entry_id, "kueche", "HM-CC-TC Küche")
    bad_trv = _climate(hass, "bad", bad_dev)
    kueche_trv = _climate(hass, "kueche", kueche_dev)
    valve = _valve_sensor(hass, "bad", bad_dev)

    # Der eigene Raum findet seinen Sensor weiterhin …
    assert ValveFinder(hass, bad_trv, foreign_trvs=[kueche_trv]).find() == valve
    # … die Küche ohne eigenen Sensor bekommt nicht den des Bads.
    assert ValveFinder(hass, kueche_trv, foreign_trvs=[bad_trv]).find() is None


async def test_fremdes_stellglied_wird_nicht_uebernommen(hass: HomeAssistant) -> None:
    entry_id = _entry(hass)
    bad_dev = _device(hass, entry_id, "bad", "Ventil Bad unten")
    kueche_dev = _device(hass, entry_id, "kueche", "HM-CC-TC Küche")
    bad_trv = _climate(hass, "bad", bad_dev)
    kueche_trv = _climate(hass, "kueche", kueche_dev)
    entry = er.async_get(hass).async_get_or_create(
        "number", "demo", "valve-opening-bad", suggested_object_id="ventil_bad_opening", device_id=bad_dev
    )
    hass.states.async_set(entry.entity_id, "30", {"unit_of_measurement": "%"})

    assert ValveFinder(hass, bad_trv, foreign_trvs=[kueche_trv]).find_actuator() == entry.entity_id
    assert ValveFinder(hass, kueche_trv, foreign_trvs=[bad_trv]).find_actuator() is None


async def test_zweites_geraet_desselben_thermostats_gilt_als_fremd(hass: HomeAssistant) -> None:
    """Danfoss Ally legt den Sensor auf ein zweites Gerät mit gleichem Namen (#15)."""
    entry_id = _entry(hass)
    bad_dev = _device(hass, entry_id, "bad", "Ventil Bad unten")
    bad_valve_dev = _device(hass, entry_id, "bad-valve", "Ventil Bad unten")
    kueche_dev = _device(hass, entry_id, "kueche", "HM-CC-TC Küche")
    bad_trv = _climate(hass, "bad", bad_dev)
    kueche_trv = _climate(hass, "kueche", kueche_dev)
    valve = _valve_sensor(hass, "bad", bad_valve_dev)

    assert ValveFinder(hass, bad_trv, foreign_trvs=[kueche_trv]).find() == valve
    assert ValveFinder(hass, kueche_trv, foreign_trvs=[bad_trv]).find() is None


async def test_sensor_an_fremdem_geraet_ohne_thermostat_bleibt_erlaubt(hass: HomeAssistant) -> None:
    """Der Fall, für den „nur ein Sensor" gedacht war: eigener Sensor an einem eigenen Gerät."""
    entry_id = _entry(hass)
    trv_dev = _device(hass, entry_id, "wohnzimmer", "Danfoss Ally")
    sensor_dev = _device(hass, entry_id, "wohnzimmer-sensor", "Ventil Wohnzimmer")
    trv = _climate(hass, "wohnzimmer", trv_dev)
    valve = _valve_sensor(hass, "wohnzimmer", sensor_dev)

    assert ValveFinder(hass, trv).find() == valve


async def test_controller_kennt_die_thermostate_der_anderen_raeume(hass: HomeAssistant, setup) -> None:
    """Die anderen Räume kommen aus den Config-Einträgen – auch kurz nach dem Start (#121)."""
    _hub, room = setup
    ctrl = domain_data(hass)["rooms"][room.entry_id]

    other = MockConfigEntry(
        domain=DOMAIN,
        title="Küche",
        data={CONF_NAME: "Küche", CONF_TRV: "climate.other"},
        options={},
    )
    other.add_to_hass(hass)

    assert "climate.other" in ctrl._other_room_trvs()
    assert ctrl.trv not in ctrl._other_room_trvs()
