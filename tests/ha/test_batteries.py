"""Batterieliste über alle Wohnungen mit selbst eingetragenem Typ."""

from types import SimpleNamespace

from homeassistant.helpers import device_registry as dr, entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.raumklima import batteries
from custom_components.raumklima.const import DOMAIN


async def test_liste_nennt_schwache_und_stumme_geraete(hass):
    entry = MockConfigEntry(domain="test")
    entry.add_to_hass(hass)
    devs, ents = dr.async_get(hass), er.async_get(hass)

    def make(key, value, level):
        device = devs.async_get_or_create(config_entry_id=entry.entry_id, identifiers={("test", key)}, name=key)
        main = ents.async_get_or_create("sensor", "test", f"{key}_t", device_id=device.id).entity_id
        bat = ents.async_get_or_create("sensor", "test", f"{key}_b", device_id=device.id).entity_id
        hass.states.async_set(main, value)
        hass.states.async_set(bat, level)
        return main, bat

    good, weak, gone = make("gut", "20", "90"), make("schwach", "20", "12"), make("stumm", "unavailable", "unavailable")

    def room(name, device, last=None):
        return SimpleNamespace(
            name=name, temp_sensor=device[0], windows=[], monitor=True, trv=None, _batteries={name: device[1]},
            _battery_last=last or {}, battery_forecast=list,
        )

    rooms = {"1": room("Bad", good), "2": room("Flur", weak), "3": room("Küche", gone, {"Küche": 100.0}), "4": room("Bad 2", good)}
    hub = SimpleNamespace(name="Haus", rooms=rooms, insights=SimpleNamespace(short_names=dict, dropouts=None))
    hass.data[DOMAIN] = {"hubs": {"h": hub}}
    await batteries.async_setup(hass)
    found = {r["room"]: r for r in batteries.rows(hass)}
    assert set(found) == {"Bad", "Flur", "Küche"}  # dasselbe Gerät nur einmal
    assert found["Bad"]["why"] == [] and found["Flur"]["why"] == ["low"]
    assert found["Küche"]["why"] == ["silent"] and found["Küche"]["level"] == 100
    await batteries.async_set_type(hass, weak[1], " 2× AAA ")
    assert next(r for r in batteries.rows(hass) if r["room"] == "Flur")["type"] == "2× AAA"
    await batteries.async_set_type(hass, weak[1], "")
    assert batteries.types(hass) == {}
