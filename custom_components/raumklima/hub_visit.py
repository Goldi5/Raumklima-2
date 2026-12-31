"""Besuch über den Gastzugang (Teil von RaumklimaHub).

Ein Besuch ist zeitlich begrenzt und ändert keine gespeicherte Wunschtemperatur: solange er läuft,
gilt ``_rule_guest`` in der Regelkette. Danach ist alles wieder wie vorher.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.util import dt as dt_util

from .const import CONF_GUESTS_ROOMS
from .decision_log import CAT_PRESENCE
from .msg import tr
from .shared import iso, parse_dt


class VisitMixin:
    """Laufende Besuche: Beginn, Ende und Temperaturen je Raum."""

    def _init_visits(self) -> None:
        self.visits: dict[str, datetime] = {}  # Zugang → Ende (UTC)
        self.visit_targets: dict[str, float] = {}  # Raum → Temperatur des Gastes
        self.visit_changed: dict[str, datetime] = {}  # Raum ("" = alle) → zuletzt vom Gast gestellt

    def _load_visits(self, stored: Any) -> None:
        stored = stored if isinstance(stored, dict) else {}
        from . import guest

        # Nur Besuche mit bestehendem Zugang: nach einem Absturz kann hier noch ein gesperrter stehen
        self.visits = {
            k: t for k, v in (stored.get("until") or {}).items() if guest.exists(self.hass, k) and (t := parse_dt(v))
        }
        self.visit_targets = {k: float(v) for k, v in (stored.get("targets") or {}).items()}
        self.visit_changed = {k: t for k, v in (stored.get("changed") or {}).items() if (t := parse_dt(v))}

    def _dump_visits(self) -> dict[str, Any]:
        return {
            "until": {k: iso(v) for k, v in self.visits.items()},
            "targets": dict(self.visit_targets),
            "changed": {k: iso(v) for k, v in self.visit_changed.items()},
        }

    def active_visits(self) -> dict[str, datetime]:
        now = dt_util.utcnow()
        return {gid: until for gid, until in self.visits.items() if now < until}

    @property
    def visit_until(self) -> datetime | None:
        return max(self.active_visits().values(), default=None)

    @property
    def guests_here(self) -> bool:
        """Schalter „Gäste da“ oder ein laufender Besuch über den Gastzugang."""
        return self.guests or bool(self.active_visits())

    def visit_applies(self, entry_id: str) -> bool:
        """Gilt ein Besuch für diesen Raum? (Auswahl „Gäste gelten für“, leer = alle)"""
        chosen = [r for r in (self.opt(CONF_GUESTS_ROOMS) or []) if r and r not in ("undefined", "null")]
        return not chosen or entry_id in chosen

    def start_visit(self, gid: str, until: datetime) -> None:
        if not self.active_visits():
            self.visit_targets.clear()
            self.visit_changed = {"": dt_util.utcnow()}
        self.visits[gid] = until
        self.log.add(
            CAT_PRESENCE,
            tr("Gastzugang: Besuch bis {t}", t=dt_util.as_local(until).strftime("%d.%m. %H:%M")),
            tr("über den Gast-Link angemeldet"),
        )
        self._visits_changed()

    def end_visit(self, gid: str) -> None:
        if self.visits.pop(gid, None) is not None:
            self._visit_over()

    def expire_visits(self) -> None:
        """Jede Minute: abgelaufene Besuche beenden – die Räume müssen es sofort erfahren."""
        active = self.active_visits()
        if len(active) != len(self.visits):
            self.visits = active
            self._visit_over()
        from . import guest

        if guest.has_expired(self.hass):
            self.hass.async_create_task(guest.async_prune(self.hass))

    def _visit_over(self) -> None:
        if not self.active_visits():
            self.visit_targets.clear()
            self.visit_changed.clear()
            self.log.add(CAT_PRESENCE, tr("Gastzugang: Besuch beendet"), tr("es gilt wieder die normale Regelung"))
        self._visits_changed()

    def set_visit_target(self, entry_id: str, value: float) -> None:
        self.visit_targets[entry_id] = value
        self.visit_changed[entry_id] = dt_util.utcnow()
        self._visits_changed()

    def _visits_changed(self) -> None:
        self._evaluate_presence()
        self._save()
        self._changed()
