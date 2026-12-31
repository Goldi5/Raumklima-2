"""Geräte, die immer wieder kurz ausfallen (nie eine Stunde am Stück)."""

from datetime import timedelta
from types import SimpleNamespace

from homeassistant.util import dt as dt_util

from custom_components.raumklima.dropouts import BOOT_GRACE, Dropouts

A, B, C = "sensor.a", "binary_sensor.b", "sensor.c"


def _rooms():
    return [SimpleNamespace(temp_sensor=A, windows=[B]), SimpleNamespace(temp_sensor=C, windows=[])]


async def test_drei_ausfaelle_sind_eine_meldung(hass):
    now = dt_util.utcnow()
    drops, rooms = Dropouts(hass, {}, now), _rooms()

    def at(minute, **states):
        for entity, value in states.items():
            hass.states.async_set({"a": A, "b": B, "c": C}[entity], value)
        drops.tick(rooms, now + timedelta(minutes=minute))

    at(0, a="20", b="off", c="21")
    for n in range(2):
        at(20 + 40 * n, a="unavailable")
        at(21 + 40 * n)  # derselbe Ausfall zählt einmal
        at(40 + 40 * n, a="20")
    assert drops.issues(rooms[0]) == []
    at(100, a="unknown")
    (issue,) = drops.issues(rooms[0])
    assert issue.code == f"dropouts:{A}" and issue.severity == "warn" and "3-mal" in issue.message
    assert drops.issues(rooms[1]) == []
    at(100 + 24 * 60)
    assert drops.issues(rooms[0]) == []


async def test_neustart_und_gemeinsamer_ausfall_zaehlen_nicht(hass):
    now = dt_util.utcnow()
    data = {A: {"up": True, "at": []}, "sensor.weg": {"up": True, "at": []}}
    drops, rooms = Dropouts(hass, data, now), _rooms()
    hass.states.async_set(A, "unavailable")
    hass.states.async_set(B, "off")
    hass.states.async_set(C, "21")
    drops.tick(rooms, now + timedelta(minutes=2))
    assert data[A]["at"] == [] and "sensor.weg" not in data
    drops.tick(rooms, now + BOOT_GRACE)  # kommt nach dem Neustart nicht zurück: das zählt
    assert len(data[A]["at"]) == 1
    hass.states.async_set(A, "20")
    drops.tick(rooms, now + timedelta(minutes=20))
    for entity in (A, B, C):
        hass.states.async_set(entity, "unavailable")
    drops.tick(rooms, now + timedelta(minutes=30))
    assert len(data[A]["at"]) == 1 and data[B]["at"] == [] and data[C]["at"] == []
