"""#104: eine Gerätestufe Abweichung ist kein ignorierter Sollwert. #105: kurzes Türöffnen zählt nicht."""

from __future__ import annotations

from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from custom_components.raumklima.const import DOMAIN
from custom_components.raumklima.health import check_setpoint_ignored, setpoint_limit

from .conftest import WINDOW, FakeTrv
from .test_airing_phases import _setup_room, advance


def test_eine_stufe_ist_kein_fehler() -> None:
    # 0,5-K-Gerät: 0,5 K Abweichung = Rundung/Totzone → keine Warnung
    assert check_setpoint_ignored(30, 19.5, 20.0, needed=20, step=0.5) is None
    # zwei Stufen → Warnung bleibt
    assert check_setpoint_ignored(30, 19.0, 20.0, needed=20, step=0.5) is not None
    # feines Gerät (0,1 K): 0,5 K weiterhin auffällig
    assert check_setpoint_ignored(30, 19.5, 20.0, needed=20, step=0.1) is not None
    assert setpoint_limit(None) == 0.5


async def test_kurzes_oeffnen_unter_verzoegerung_zaehlt_nicht(hass: HomeAssistant, trv: FakeTrv, sensors: None) -> None:
    _hub, room = await _setup_room(hass, window_open_delay=10)
    c = hass.data[DOMAIN]["rooms"][room.entry_id]
    for _ in range(15):  # 15× Tür kurz auf (4 s) und zu
        hass.states.async_set(WINDOW, "on", {"device_class": "window"})
        await hass.async_block_till_done()
        await advance(hass, 4)
        hass.states.async_set(WINDOW, "off", {"device_class": "window"})
        await hass.async_block_till_done()
        await advance(hass, 4)
    assert c.window_flips_24h == 0
    assert c.window_paused is False


async def test_echtes_lueften_zaehlt(hass: HomeAssistant, trv: FakeTrv, sensors: None) -> None:
    _hub, room = await _setup_room(hass, window_open_delay=10, window_close_delay=10)
    c = hass.data[DOMAIN]["rooms"][room.entry_id]
    hass.states.async_set(WINDOW, "on", {"device_class": "window"})
    await hass.async_block_till_done()
    await advance(hass, 15)
    assert c.window_paused is True
    hass.states.async_set(WINDOW, "off", {"device_class": "window"})
    await hass.async_block_till_done()
    await advance(hass, 15)
    assert c.window_flips_24h == 2
    assert all(dt_util.utcnow() - t < timedelta(minutes=5) for t in c._window_flips)
