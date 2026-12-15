"""Wärmepumpen-Status gilt nur für die Wohnung, die eine Wärmepumpe hat (Remscheid/Berlin)."""

from types import SimpleNamespace

from custom_components.raumklima import room_status
from custom_components.raumklima.const import DOMAIN
from custom_components.raumklima.room_status import supply_pause_for

DHW = SimpleNamespace(entity_id="binary_sensor.stiebel_eltron_wpmsystem_warmwasserbetrieb", state="on")


class FakeStates:
    def async_all(self, domain):
        return [DHW]

    def get(self, entity_id):
        return DHW if entity_id == DHW.entity_id else None


def _hub(**opts):
    return SimpleNamespace(opt=lambda key: opts.get(key))


def _hass(hubs):
    room_status._SUPPLY_CACHE.update(at=None, ids=None)
    return SimpleNamespace(states=FakeStates(), data={DOMAIN: {"hubs": {str(i): h for i, h in enumerate(hubs)}}})


def test_eine_wohnung_wie_bisher() -> None:
    hub = _hub()
    assert supply_pause_for(_hass([hub]), hub)["kind"] == "dhw"


def test_zwei_wohnungen_nur_die_mit_waermepumpe() -> None:
    remscheid, berlin = _hub(energy_source="heatpump"), _hub()
    hass = _hass([remscheid, berlin])
    assert supply_pause_for(hass, remscheid)["kind"] == "dhw"
    assert supply_pause_for(hass, berlin) is None


def test_gas_nie() -> None:
    gas = _hub(energy_source="gas")
    assert supply_pause_for(_hass([gas]), gas) is None


def test_waermepumpe_an_energie_sensoren_erkannt() -> None:
    remscheid, berlin = _hub(energy_heat_elec_entity="sensor.wp_strom_heizen"), _hub()
    hass = _hass([remscheid, berlin])
    assert supply_pause_for(hass, remscheid) is not None
    assert supply_pause_for(hass, berlin) is None
