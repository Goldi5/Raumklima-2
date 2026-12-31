"""Temperaturverlauf der letzten 24 Stunden für die Gastseite.

Aus der Kurve liest man leicht ab, wann geheizt und abgesenkt wurde. Es gibt sie deshalb nur in
der Stufe „alles“ und nur für die freigegebenen Räume.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

HOURS = 24
STEP = 600  # ein Punkt je 10 Minuten genügt für die kleine Kurve


def curve(room: Any, now: datetime) -> dict[str, Any]:
    """Minuten vor jetzt und Temperatur, älteste zuerst."""
    data = room.series.export()
    if data["t0"] is None:
        return {"t": [], "v": []}
    start, stop = datetime.fromisoformat(data["t0"]).timestamp(), now.timestamp()
    slots: dict[int, tuple[float, float]] = {}
    for offset, value in zip(data["t"], data["i"], strict=True):
        age = stop - (start + offset)
        if value is not None and 0 <= age <= HOURS * 3600:
            slots[int((start + offset) // STEP)] = (age, value)  # der letzte Wert je Abschnitt zählt
    points = [slots[k] for k in sorted(slots)]
    return {"t": [round(age / 60) for age, _ in points], "v": [v for _, v in points]}


def curves(hub: Any, allowed: Any, now: datetime) -> dict[str, dict[str, Any]]:
    return {eid: curve(room, now) for eid, room in hub.rooms.items() if allowed(eid)}
