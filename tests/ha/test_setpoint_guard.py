"""Sollwert-Ausreißer: Guard und Verlauf für die Diagnose."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
import pytest

from custom_components.raumklima.const import CAL_HYSTERESIS, CAL_TARGET
from custom_components.raumklima.shared import domain_data

from .conftest import SENSOR


async def test_sollwert_wird_begrenzt_statt_verschwiegen(hass: HomeAssistant, setup, trv) -> None:
    """#64/#139: höchstens 4 K über dem Ziel, aber es kommt immer ein Wert heraus."""
    _hub, room = setup
    ctrl = domain_data(hass)["rooms"][room.entry_id]
    ctrl.cal_mode = CAL_TARGET
    ctrl.target_temp = 22.0
    for zuletzt in (8.0, 22.0):
        ctrl._last_written_target = zuletzt
        assert ctrl.guard_setpoint(22.0) == 22.0
        assert ctrl.guard_setpoint(25.5) == 25.5
        assert ctrl.guard_setpoint(29.0) == 26.0


async def test_setpoint_history_records_target_and_block(
    hass: HomeAssistant, setup, trv
) -> None:
    _hub, room = setup
    ctrl = domain_data(hass)["rooms"][room.entry_id]
    ctrl.target_temp = 22.0

    ctrl.record_setpoint(26.0, ctrl.trv_expected_target, blocked=True)
    entry = ctrl.setpoint_history[-1]
    assert entry["setpoint"] == 26.0
    assert entry["target"] == 22.0
    assert entry["expected"] == 22.0
    assert entry["blocked"] is True


async def test_guard_allows_target_raise_above_last_written(
    hass: HomeAssistant, setup, trv
) -> None:
    """#110/#111: Ein neues Ziel darf über dem alten Gerätewert liegen."""
    _hub, room = setup
    ctrl = domain_data(hass)["rooms"][room.entry_id]

    for old, target in ((15.5, 20.0), (19.0, 22.0)):
        ctrl._last_written_target = old
        ctrl.target_temp = target
        assert ctrl.trv_expected_target == old
        assert ctrl.guard_setpoint(target) == target


@pytest.mark.parametrize("modus", [CAL_HYSTERESIS, CAL_TARGET])
async def test_thermostat_auf_8_grad_heizt_wieder(hass: HomeAssistant, setup, trv, modus: str) -> None:
    """#139: Gerät steht auf 8 °C, der Raum ist zu kalt – der höhere Sollwert muss ankommen."""
    _hub, room = setup
    ctrl = domain_data(hass)["rooms"][room.entry_id]
    ctrl.cal_mode = modus
    ctrl.target_temp = 23.0
    ctrl.shift = 3.5
    ctrl._last_written_target = 8.0
    trv.attrs.update({"temperature": 8.0, "current_temperature": 22.5})
    trv.push()
    hass.states.async_set(SENSOR, "18.7", {"unit_of_measurement": "°C", "device_class": "temperature"})
    await hass.async_block_till_done()
    ctrl._last_target_setpoint = 8.0
    assert await ctrl._send_setpoint(False)
    await hass.async_block_till_done()
    assert ctrl._last_written_target >= 23.0
    if modus == CAL_HYSTERESIS:
        assert ctrl._last_written_target == ctrl.trv_max
    else:
        assert ctrl._last_written_target > 25.5
