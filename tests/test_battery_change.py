"""Batteriewechsel: Die Prognose darf nicht mit dem Verlauf der alten Batterie weiterrechnen."""

from __future__ import annotations

from datetime import datetime, timedelta
from types import SimpleNamespace

import pytest

from custom_components.raumklima.health import battery_days_left
from custom_components.raumklima.room_radio import RadioMixin

START = datetime(2026, 12, 1, 8)


def _room(level: list[float]) -> RadioMixin:
    room = RadioMixin()
    room._batteries = {"Thermostat": "sensor.bat"}
    room._battery_hist = {}
    room._save = lambda: None
    room.hass = SimpleNamespace(states=SimpleNamespace(get=lambda _e: SimpleNamespace(state=str(level[0]))))
    return room


@pytest.mark.parametrize("old_end", [88, 30])
def test_wechsel_am_selben_tag_beginnt_neu(old_end: int) -> None:
    level = [100.0]
    room = _room(level)
    for d in range(12):
        level[0] = 100 - (100 - old_end) * d / 11
        room.record_battery(START + timedelta(days=d))
    assert battery_days_left(room._battery_hist["sensor.bat"]) is not None
    level[0] = 100
    room.record_battery(START + timedelta(days=11, hours=6))
    assert room._battery_hist["sensor.bat"] == {"2026-12-12": 100}
    assert battery_days_left(room._battery_hist["sensor.bat"]) is None


def test_kleines_schwanken_loescht_den_verlauf_nicht() -> None:
    level = [60.0]
    room = _room(level)
    for d, v in enumerate((60, 58, 61, 57)):
        level[0] = v
        room.record_battery(START + timedelta(days=d))
    assert len(room._battery_hist["sensor.bat"]) == 4
