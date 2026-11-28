"""#28: Die Lüften-Grenze darf das climate-Attribut ``min_temp`` nicht überschreiben."""

from __future__ import annotations

from homeassistant.core import HomeAssistant

from .conftest import FakeTrv


async def test_min_temp_kommt_vom_thermostat(hass: HomeAssistant, setup, trv: FakeTrv) -> None:
    trv.set(min_temp=4.0)
    await hass.async_block_till_done()
    state = hass.states.get("climate.bad")
    assert state.attributes["min_temp"] == 4.0, "kleinste einstellbare Temperatur vom Gerät"
    assert "airing_min_temp" in state.attributes, "Lüften-Grenze unter eigenem Namen"
