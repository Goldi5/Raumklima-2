"""Vorheizen nach Ankunftszeit: harte Entfernung und Abschalten (#Außendienst)."""

from __future__ import annotations

from collections import deque
from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from custom_components.raumklima.shared import get_hub

from .conftest import FakeTrv
from .test_features import _setup

HOME = {"latitude": 51.0, "longitude": 7.0}


async def test_preheat_eta_respects_hard_limit_and_can_be_off(
    hass: HomeAssistant, trv: FakeTrv, sensors, freezer, monkeypatch
) -> None:
    """60 km vor Zuhause: ETA-Vorheizen nur innerhalb der eigenen Grenze, 0 = aus."""
    hass.states.async_set("zone.home", "0", {**HOME, "radius": 100})
    hass.states.async_set("person.b", "not_home", {"device_trackers": ["device_tracker.handy"]})
    hass.states.async_set(
        "device_tracker.handy",
        "not_home",
        {"latitude": 51.54, "longitude": 7.0, "gps_accuracy": 20},
    )
    await _setup(
        hass,
        {
            "residents": ["person.b"],
            "zone": "zone.home",
            "preheat_km": 10,
            "preheat_eta_km": 50,
            "away_delay": 30,
        },
    )
    live = get_hub(hass, None)
    now = dt_util.utcnow()
    live.last_present = now - timedelta(hours=2)
    live._presence_since = now - timedelta(hours=2)
    live._history["person.b"] = deque([(now - timedelta(minutes=10), 70.0)], maxlen=60)
    monkeypatch.setattr(live, "preheat_needed_minutes", lambda: 60)

    live._evaluate_presence()
    assert live.persons["person.b"]["distance_km"] == 60.0
    assert live.persons["person.b"]["eta_min"] == 60
    assert live.stage != "preheat", "60 km liegt außerhalb der harten ETA-Grenze"

    live.config["preheat_eta_km"] = 80
    live._evaluate_presence()
    assert live.stage == "preheat", "innerhalb der Grenze darf die Ankunftszeit vorheizen"

    live.config["preheat_eta_km"] = 0
    live._preheat_until = None
    live._evaluate_presence()
    assert live.stage != "preheat", "0 schaltet das Vorheizen nach Ankunftszeit ab"
