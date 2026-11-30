"""#104: Die Sollwert-Gegenprobe prüft gegen den zuletzt geschriebenen Wert, nicht gegen den
live gerechneten. #107: Rückmeldung, wenn das Fenster wieder zugeht.

Anlass: `trv_expected_target` hing an der Raumtemperatur. Glitt nahe dem Ziel der positive
Abgleich aus (`compensated_shift`), verschob ein halbes Kelvin den Erwartungswert um bis zu zwei
Kelvin – das Gerät stand auf genau dem Wert, den Raumklima Minuten vorher geschrieben hatte, und
die Prüfung meldete trotzdem einen Fehler. Bei Fußbodenheizung lieferte `floor_setpoint(commit=
False)` sogar dauerhaft den nächsten Taktwert.
"""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_mock_service

from custom_components.raumklima.const import (
    CONF_FLOOR_BAND,
    CONF_FLOOR_CYCLE_MIN,
    CONF_FLOOR_HEATING,
    CONF_RECIPIENTS,
    KIND_WINDOW_CLOSED,
    PRESENT_ONLY_KINDS,
)
from custom_components.raumklima.shared import domain_data

from .conftest import SENSOR, WINDOW, hub_entry, room_entry


def _ctrl(hass: HomeAssistant, room: Any) -> Any:
    return domain_data(hass)["rooms"][room.entry_id]


async def _setup(hass: HomeAssistant, trv, sensors: None, **options: Any):
    hub = hub_entry()
    hub.add_to_hass(hass)
    room = room_entry(**options)
    room.add_to_hass(hass)
    assert await hass.config_entries.async_setup(hub.entry_id)
    await hass.async_block_till_done()
    return hub, room


async def test_erwartungswert_bleibt_beim_geschriebenen_sollwert(
    hass: HomeAssistant, trv, sensors: None
) -> None:
    """Der Erwartungswert folgt nicht jedem Messwert, sondern dem letzten Schreibbefehl."""
    _hub, room = await _setup(hass, trv, sensors)
    ctrl = _ctrl(hass, room)
    ctrl.target_temp = 21.0

    # Raumklima schreibt 22,0 °C ans Gerät
    await ctrl._write_setpoint(22.0)
    assert ctrl.trv_check_target == 22.0

    # Jetzt driftet der Raumfühler: live käme ein anderer Wert heraus – erwartet wird 22,0.
    hass.states.async_set(SENSOR, "20.4", {"unit_of_measurement": "°C"})
    await hass.async_block_till_done()
    live = round(21.0 + ctrl._shift_for(21.0), 2)
    assert live != 22.0
    assert ctrl.trv_check_target == 22.0, "Gegenprobe bleibt beim geschriebenen Wert"


async def test_floor_erwartungswert_nimmt_keinen_vorgezogenen_taktwert(
    hass: HomeAssistant, trv, sensors: None
) -> None:
    """#104: Bei Fußbodenheizung darf die Prüfung den Takt des Schreibpfads nicht vorziehen."""
    _hub, room = await _setup(
        hass,
        trv,
        sensors,
        **{CONF_FLOOR_HEATING: True, CONF_FLOOR_CYCLE_MIN: 30, CONF_FLOOR_BAND: 1.0},
    )
    ctrl = _ctrl(hass, room)
    assert ctrl.floor_mode
    ctrl.target_temp = 21.0
    ctrl._floor_last_setpoint = 21.0
    ctrl._floor_last_change = dt_util.utcnow()

    # Der Schreibpfad hält 21,0 (innerhalb des Takts); die Prüfung darf nicht 22,0 erwarten.
    assert ctrl.floor_setpoint(22.0) == 21.0
    assert ctrl.trv_check_target == 21.0, "kein vorgezogener Taktwert"


async def test_fenster_wieder_geschlossen_meldet_an_empfaenger(
    hass: HomeAssistant, trv, sensors: None
) -> None:
    """#107: Nach „Fenster zu“ geht genau eine Rückmeldung an die Empfänger."""
    phone = async_mock_service(hass, "notify", "mobile_app_test")
    hub = hub_entry(**{CONF_RECIPIENTS: {"notify.mobile_app_test": [KIND_WINDOW_CLOSED]}})
    hub.add_to_hass(hass)
    room = room_entry()
    room.add_to_hass(hass)
    assert await hass.config_entries.async_setup(hub.entry_id)
    await hass.async_block_till_done()

    hass.states.async_set(WINDOW, "on", {"device_class": "window"})
    await hass.async_block_till_done()
    phone.clear()

    hass.states.async_set(WINDOW, "off", {"device_class": "window"})
    await hass.async_block_till_done()
    await hass.async_block_till_done()

    assert len(phone) == 1, "genau eine Rückmeldung"
    assert "Bad" in phone[0].data["title"]


async def test_fenster_wieder_geschlossen_ist_keine_praesenzmeldung() -> None:
    """#107: Die Rückmeldung kommt auch, wenn niemand zu Hause ist – das ist der Use Case."""
    assert KIND_WINDOW_CLOSED not in PRESENT_ONLY_KINDS


async def test_nachtlueften_hat_keine_zweite_rueckmeldung(
    hass: HomeAssistant, trv, sensors: None
) -> None:
    """Beim Nachtlüften endet die Meldung mit „Fenster zu – Nachtlüften beendet“."""
    _hub, room = await _setup(hass, trv, sensors)
    ctrl = _ctrl(hass, room)
    ctrl.night_since = dt_util.utcnow() - timedelta(hours=2)
    calls: list[str] = []
    ctrl._notify_window_closed = lambda was_raw: calls.append("closed")  # type: ignore[method-assign]

    hass.states.async_set(WINDOW, "on", {"device_class": "window"})
    await hass.async_block_till_done()
    hass.states.async_set(WINDOW, "off", {"device_class": "window"})
    await hass.async_block_till_done()

    assert calls == [], "Nachtlüften hat seine eigene Rückmeldung"


async def test_geschlossenes_fenster_ohne_vorgaenger_ist_still(
    hass: HomeAssistant, trv, sensors: None
) -> None:
    """Ein Start mit geschlossenem Fenster darf keine Rückmeldung auslösen."""
    _hub, room = await _setup(hass, trv, sensors)
    ctrl = _ctrl(hass, room)
    calls: list[bool] = []
    ctrl._notify_window_closed = lambda was_raw: calls.append(was_raw)  # type: ignore[method-assign]

    hass.states.async_set(WINDOW, "off", {"device_class": "window"})
    await hass.async_block_till_done()
    assert calls == []

async def test_anheben_um_mehr_als_2k_wird_gesendet(hass: HomeAssistant, trv, sensors: None) -> None:
    """#110: Regression in b44 – der Schreibschutz verglich mit dem zuletzt geschriebenen Wert.

    Stand das Gerät auf 16 °C (Absenkung) und sollte auf 22 °C, galt der neue Wert als „mehr als
    2 K über dem Erwarteten“ und wurde nie gesendet – der Raum blieb kalt.
    """
    _hub, room = await _setup(hass, trv, sensors)
    ctrl = _ctrl(hass, room)
    await ctrl._write_setpoint(16.0)
    ctrl.target_temp = 22.0
    assert ctrl.trv_check_target == 16.0, "Gegenprobe kennt den geschriebenen Wert"
    assert ctrl.guard_setpoint(22.0) == 22.0, "Schreibschutz rechnet live mit dem neuen Ziel"
