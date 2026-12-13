"""Kurze Aussetzer (lokale tado über HomeKit) werden für Anzeige und Planung überbrückt."""

from datetime import timedelta

from homeassistant.core import State
from homeassistant.util import dt as dt_util

from custom_components.raumklima.state_hold import HOLD_SECONDS, StateHold


class FakeStates(dict):
    def get(self, key):
        return dict.get(self, key)


class FakeHass:
    def __init__(self) -> None:
        self.states = FakeStates()


def test_kurzer_aussetzer_haelt_letzten_wert() -> None:
    hass = FakeHass()
    hold = StateHold()
    ok = State("climate.tado", "heat", {"temperature": 21.0})
    hass.states["climate.tado"] = ok
    assert hold.get(hass, "climate.tado") is ok

    now = dt_util.utcnow()
    hass.states["climate.tado"] = State("climate.tado", "unavailable", last_changed=now - timedelta(seconds=30))
    assert hold.get(hass, "climate.tado") is ok
    assert hold.holding(hass, "climate.tado")

    hass.states["climate.tado"] = State(
        "climate.tado", "unavailable", last_changed=now - timedelta(seconds=HOLD_SECONDS + 5)
    )
    assert hold.get(hass, "climate.tado").state == "unavailable"
    assert not hold.holding(hass, "climate.tado")


def test_ohne_vorherigen_wert_nichts_erfinden() -> None:
    hass = FakeHass()
    hold = StateHold()
    hass.states["climate.tado"] = State("climate.tado", "unavailable")
    assert hold.get(hass, "climate.tado").state == "unavailable"
