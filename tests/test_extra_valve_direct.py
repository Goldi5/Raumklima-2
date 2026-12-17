"""#132: Zwei SONOFF TRVZB im Raum – die direkte Ventilsteuerung gilt für beide."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

from custom_components.raumklima.room_extra_trvs import ExtraTrv


class _States:
    def __init__(self, values: dict[str, str]) -> None:
        self.values = values

    def get(self, entity_id: str):
        if entity_id not in self.values:
            return None
        return SimpleNamespace(state=self.values[entity_id], attributes={"step": 1})


class _Sync:
    def __init__(self) -> None:
        self.requests: list[tuple[str, str]] = []
        self.cancelled: list[str] = []

    async def request(self, key, description, send, confirm) -> None:
        self.requests.append((key, description))

    def cancel(self, key: str) -> None:
        self.cancelled.append(key)


def _extra(direct: bool, actuator: str | None, main_actuator: str | None = "number.main_opening", pos: str = "40"):
    x = ExtraTrv.__new__(ExtraTrv)
    x.c = SimpleNamespace(valve_direct=direct, valve_actuator=main_actuator)
    x.hass = SimpleNamespace(states=_States({"number.extra_opening": pos}))
    x.entity_id = "climate.extra"
    x.valve_actuator = actuator
    x.sync = _Sync()
    return x


def test_direkt_nur_mit_eigenem_stellglied() -> None:
    assert _extra(True, "number.extra_opening").valve_direct
    assert not _extra(False, "number.extra_opening").valve_direct, "Raum nutzt die Ventilsteuerung nicht"
    assert not _extra(True, None).valve_direct, "Gerät ohne Stellglied (z. B. tado)"
    assert not _extra(True, "number.main_opening").valve_direct, "Haupt-Thermostat schreibt dieses schon"


def test_aus_heisst_ventil_zu() -> None:
    x = _extra(True, "number.extra_opening")
    asyncio.run(x.apply(False, "preset", 18.0))
    assert x.sync.requests == [("valve", "Ventil 0 %")]
    assert "setpoint" in x.sync.cancelled


def test_kleine_aenderung_wird_nicht_gefunkt() -> None:
    x = _extra(True, "number.extra_opening", pos="40")
    asyncio.run(x.send_valve(42.0))
    assert x.sync.requests == [], "unter 5 % Unterschied: Batterie schonen"
    asyncio.run(x.send_valve(60.0))
    assert x.sync.requests == [("valve", "Ventil 60 %")]
