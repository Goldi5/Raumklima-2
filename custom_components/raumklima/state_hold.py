"""Kurze Funk-Aussetzer überbrücken (lokal angebundene tado-Thermostate über HomeKit u. a.).

Manche Integrationen melden ein Thermostat für Sekunden bis wenige Minuten als ``unavailable``,
obwohl es normal weiterregelt. Für Anzeige, Status und Planung hält Raumklima in dieser Zeit den
letzten gültigen Zustand fest, statt „nicht erreichbar“ und leere Werte durchzureichen. Geschrieben
wird in dieser Zeit nicht – dafür gibt es den echten Zustand (``raw``).
"""

from __future__ import annotations

from homeassistant.core import HomeAssistant, State
from homeassistant.util import dt as dt_util

from .logic import is_valid

HOLD_SECONDS = 180.0  # so lange gilt ein Aussetzer als „kurz“ (2–3 min)


class StateHold:
    """Letzten gültigen Zustand einer Entität für ``HOLD_SECONDS`` weiterreichen."""

    __slots__ = ("_last",)

    def __init__(self) -> None:
        self._last: State | None = None

    def get(self, hass: HomeAssistant, entity_id: str | None, seconds: float | None = None) -> State | None:
        if seconds is None:
            seconds = HOLD_SECONDS
        if not entity_id:
            return None
        st = hass.states.get(entity_id)
        if st is not None and is_valid(st.state):
            self._last = st
            return st
        last = self._last
        if last is None or last.entity_id != entity_id:
            return st
        since = st.last_changed if st is not None else last.last_updated
        if (dt_util.utcnow() - since).total_seconds() < seconds:
            return last
        return st

    def holding(self, hass: HomeAssistant, entity_id: str | None) -> bool:
        """Wird gerade ein gehaltener Zustand statt des echten geliefert?"""
        if not entity_id:
            return False
        st = hass.states.get(entity_id)
        return (st is None or not is_valid(st.state)) and self.get(hass, entity_id) is not st
