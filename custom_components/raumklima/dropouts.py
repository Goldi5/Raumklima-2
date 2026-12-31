"""Fühler und Fensterkontakte, die immer wieder für eine Weile ausfallen.

Die Gesundheitsprüfung meldet ein Gerät erst, wenn es eine Stunde am Stück fehlt. Wer alle halbe Stunde
wegbleibt und wiederkommt, fiele dabei nie auf. Hier zählt jeder Ausfall der letzten 24 Stunden.

Nicht gezählt wird, was nicht am Gerät liegt: das übliche Warten nach einem Neustart und Ausfälle, bei
denen mehrere Geräte im selben Moment verschwinden (Zigbee2MQTT, Matter-Server, VPN).
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime, timedelta
from typing import Any

from homeassistant.util import dt as dt_util

from .health import SEV_WARN, Issue
from .logic import is_valid
from .msg import tr
from .shared import parse_dt

WINDOW = timedelta(hours=24)
WARN_AT = 3
BOOT_GRACE = timedelta(minutes=10)  # so lange dürfen Funkgeräte nach dem Start brauchen
TOGETHER = 3  # so viele gleichzeitig: dann liegt es an der Verbindung


class Dropouts:
    """``data``: Entität → {"up": zuletzt erreichbar?, "at": [Beginn je Ausfall]} – liegt in der Statistik-Ablage."""

    def __init__(self, hass: Any, data: dict[str, dict[str, Any]], started: datetime) -> None:
        self.hass = hass
        self.data = data
        self._started = started
        self._seen: set[str] = set()  # seit dem Start schon einmal erreichbar gewesen

    def tick(self, rooms: Iterable[Any], now: datetime) -> None:
        watched = {e for room in rooms for e in self._devices(room)}
        for gone in set(self.data) - watched:
            del self.data[gone]
        dropped: list[str] = []
        for entity in watched:
            state = self.hass.states.get(entity)
            if state is None:
                continue
            item = self.data.setdefault(entity, {"up": False, "at": []})
            if is_valid(state.state):
                item["up"] = True
                self._seen.add(entity)
            elif item["up"] and (entity in self._seen or now - self._started >= BOOT_GRACE):
                item["up"] = False
                dropped.append(entity)
        if len(dropped) < TOGETHER:
            for entity in dropped:
                self.data[entity]["at"].append(now.isoformat())
        oldest = (now - WINDOW).isoformat()
        for item in self.data.values():
            item["at"] = [t for t in item["at"] if t >= oldest]

    @staticmethod
    def _devices(room: Any) -> list[str]:
        return [e for e in (room.temp_sensor, *room.windows) if e]

    def issues(self, room: Any) -> list[Issue]:
        found = []
        for entity in self._devices(room):
            times = (self.data.get(entity) or {}).get("at") or []
            if len(times) < WARN_AT:
                continue
            last = parse_dt(times[-1])
            sensor = entity == room.temp_sensor
            found.append(
                Issue(
                    f"dropouts:{entity}",
                    SEV_WARN,
                    tr("Fühler fällt immer wieder aus") if sensor else tr("Fensterkontakt fällt immer wieder aus"),
                    tr(
                        "In den letzten 24 h {n}-mal ausgefallen, zuletzt um {t}. Batterie wechseln oder prüfen, ob der Funk bis dorthin reicht.",
                        n=len(times),
                        t=dt_util.as_local(last).strftime("%H:%M") if last else "–",
                    ),
                )
            )
        return found
