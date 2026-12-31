"""Besuch über den Gastzugang (Teil von RaumklimaHub).

Ein Besuch ist zeitlich begrenzt und ändert keine gespeicherte Wunschtemperatur: solange er läuft,
gilt ``_rule_guest`` in der Regelkette. Danach ist alles wieder wie vorher.

Er gilt für die ganze Wohnung (Dauer gewählt) oder nur für die Räume, die der Gast mit + und −
gestellt hat; die anderen bleiben dann abgesenkt.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from homeassistant.util import dt as dt_util

from .const import CONF_GUESTS_ROOMS
from .decision_log import CAT_PRESENCE
from .msg import tr
from .shared import iso, parse_dt

# Ohne gelernte Aufheizzeit so früh beginnen, und nie früher als nötig
LEAD_DEFAULT = 90
LEAD_MAX = 240
WINDOW_AFTER = timedelta(hours=1)  # so lange nach dem Besuch darf ein Fenster offen stehen


class VisitMixin:
    """Laufende Besuche: Beginn, Ende und Temperaturen je Raum."""

    def _init_visits(self) -> None:
        self.visits: dict[str, datetime] = {}  # Zugang → Ende (UTC)
        self.visit_plans: dict[str, tuple[datetime, datetime]] = {}  # Zugang → (Ankunft, warm bis)
        self.visit_rooms: dict[str, list[str]] = {}  # Zugang → nur diese Räume; fehlt er, gilt die ganze Wohnung
        self.visit_since: dict[str, datetime] = {}  # Zugang → Beginn, für die Zusammenfassung
        self.visit_left: dict[str, datetime] = {}  # Zugang → gegangen; danach einmal nach den Fenstern sehen
        self.visit_targets: dict[str, float] = {}  # Raum → Temperatur des Gastes
        self.visit_changed: dict[str, datetime] = {}  # Raum ("" = alle) → zuletzt vom Gast gestellt

    def _load_visits(self, stored: Any) -> None:
        stored = stored if isinstance(stored, dict) else {}
        from . import guest

        # Nur Besuche mit offenem Zugang: nach einem Absturz kann hier noch ein gesperrter stehen
        self.visits = {
            k: t for k, v in (stored.get("until") or {}).items() if guest.usable(self.hass, k) and (t := parse_dt(v))
        }
        self.visit_since = {k: t for k, v in (stored.get("since") or {}).items() if k in self.visits and (t := parse_dt(v))}
        self.visit_left = {k: t for k, v in (stored.get("left") or {}).items() if guest.usable(self.hass, k) and (t := parse_dt(v))}
        self.visit_rooms = {k: list(v) for k, v in (stored.get("rooms") or {}).items() if k in self.visits}
        self.visit_plans = {
            k: (at, until)
            for k, v in (stored.get("plans") or {}).items()
            if guest.usable(self.hass, k) and (at := parse_dt(v[0])) and (until := parse_dt(v[1]))
        }
        self.visit_targets = {k: float(v) for k, v in (stored.get("targets") or {}).items()}
        self.visit_changed = {k: t for k, v in (stored.get("changed") or {}).items() if (t := parse_dt(v))}

    def _dump_visits(self) -> dict[str, Any]:
        return {
            "until": {k: iso(v) for k, v in self.visits.items()},
            "since": {k: iso(v) for k, v in self.visit_since.items()},
            "left": {k: iso(v) for k, v in self.visit_left.items()},
            "plans": {k: [iso(at), iso(until)] for k, (at, until) in self.visit_plans.items()},
            "rooms": {k: list(v) for k, v in self.visit_rooms.items()},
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
        """Schalter „Gäste da“ oder ein laufender Besuch, der für die ganze Wohnung gilt."""
        return self.guests or self.whole_visit

    @property
    def whole_visit(self) -> bool:
        from . import guest

        return any(gid not in self.visit_rooms and not guest.limited(self.hass, gid) for gid in self.active_visits())

    def visit_covers(self, entry_id: str, gid: str | None = None) -> bool:
        """Heizt gerade ein Besuch (dieses Zugangs) diesen Raum?"""
        from . import guest

        return self.visit_applies(entry_id) and any(
            (gid is None or g == gid) and (g not in self.visit_rooms or entry_id in self.visit_rooms[g])
            and guest.visit_allows(self.hass, g, entry_id)
            for g in self.active_visits()
        )

    def visit_applies(self, entry_id: str) -> bool:
        """Gilt ein Besuch für diesen Raum? (Auswahl „Gäste gelten für“, leer = alle)"""
        chosen = [r for r in (self.opt(CONF_GUESTS_ROOMS) or []) if r and r not in ("undefined", "null")]
        return not chosen or entry_id in chosen

    def plan_visit(self, gid: str, at: datetime, until: datetime) -> None:
        """Gast kommt später: rechtzeitig vorher heizen."""
        self.visit_plans[gid] = (at, until)
        self.log.add(
            CAT_PRESENCE,
            tr("Gastzugang: Ankunft {t} angemeldet", t=dt_util.as_local(at).strftime("%d.%m. %H:%M")),
            tr("vorgeheizt wird rechtzeitig vorher"),
        )
        self._save()

    def cancel_plan(self, gid: str) -> None:
        if self.visit_plans.pop(gid, None) is not None:
            self._save()

    def plan_start(self, gid: str) -> datetime | None:
        """Wann das Vorheizen beginnt: nach der gelernten Aufheizzeit des langsamsten Raums."""
        from . import guest

        if (plan := self.visit_plans.get(gid)) is None:
            return None
        lead = 0
        for eid, room in self.rooms.items():
            temp = room.room_temperature
            if room.monitor or temp is None or not self.visit_applies(eid) or not guest.visit_allows(self.hass, gid, eid):
                continue
            need = room.heatup.minutes_needed(room.comfort_temp - temp, self.outdoor_temp())
            lead = max(lead, LEAD_DEFAULT if need is None else need)
        return plan[0] - timedelta(minutes=min(lead, LEAD_MAX))

    def run_plans(self) -> None:
        """Jede Minute: fällige Anmeldungen starten, verpasste verwerfen."""
        from . import guest

        now = dt_util.utcnow()
        for gid, (_at, until) in list(self.visit_plans.items()):
            if now >= until:
                self.cancel_plan(gid)
            elif now >= (self.plan_start(gid) or now):
                self.visit_plans.pop(gid)
                self.start_visit(gid, max(until, self.active_visits().get(gid, until)))
                guest.visit_started(self.hass, gid, self)

    def visit_room(self, gid: str, entry_id: str, value: float, until: datetime) -> bool:
        """Gast stellt einen Raum. Ohne laufenden Besuch beginnt einer nur für diesen Raum (True)."""
        new = gid not in self.active_visits()
        if new:
            if not self.active_visits():
                self.visit_targets.clear()
                self.visit_changed.clear()
            self.visit_rooms[gid] = []
            self.visits[gid] = until
            self.visit_since[gid] = dt_util.utcnow()
            self.log.add(
                CAT_PRESENCE,
                tr("Gastzugang: Besuch bis {t}", t=dt_util.as_local(until).strftime("%d.%m. %H:%M")),
                tr("über den Gast-Link angemeldet"),
            )
        if (only := self.visit_rooms.get(gid)) is not None:
            if entry_id not in only:
                only.append(entry_id)
            self.visits[gid] = max(self.visits[gid], until)  # ab dem letzten Tippen
        self.set_visit_target(entry_id, value)
        return new

    def extend_visit(self, gid: str, until: datetime) -> bool:
        """Laufenden Besuch verlängern; welche Räume er heizt, bleibt gleich."""
        if gid not in self.active_visits():
            return False
        self.visits[gid] = max(self.visits[gid], until)
        self.log.add(
            CAT_PRESENCE,
            tr("Gastzugang: Besuch bis {t}", t=dt_util.as_local(self.visits[gid]).strftime("%d.%m. %H:%M")),
            tr("über den Gast-Link verlängert"),
        )
        self._visits_changed()
        return True

    def start_visit(self, gid: str, until: datetime) -> None:
        if gid not in self.active_visits():
            self.visit_since[gid] = dt_util.utcnow()
        if not self.active_visits():
            self.visit_targets.clear()
            self.visit_changed.clear()
        if not self.whole_visit:
            self.visit_changed[""] = dt_util.utcnow()
        self.visit_rooms.pop(gid, None)
        self.visits[gid] = until
        self.log.add(
            CAT_PRESENCE,
            tr("Gastzugang: Besuch bis {t}", t=dt_util.as_local(until).strftime("%d.%m. %H:%M")),
            tr("über den Gast-Link angemeldet"),
        )
        self._visits_changed()

    def end_visit(self, gid: str, plans: bool = False) -> None:
        """Besuch beenden; ``plans``: auch eine angemeldete Ankunft (gesperrt, gelöscht, nur ansehen)."""
        if plans:
            self.cancel_plan(gid)
        self.visit_rooms.pop(gid, None)
        self.visit_since.pop(gid, None)
        if self.visits.pop(gid, None) is not None:
            self._visit_over()

    def mark_left(self, gid: str) -> None:
        """Gast ist gegangen: nach einer Stunde nachsehen, ob noch ein Fenster offen steht."""
        self.visit_left[gid] = dt_util.utcnow()
        self._save()

    def check_left(self) -> None:
        from . import guest

        now, active = dt_util.utcnow(), self.active_visits()
        for gid, left in list(self.visit_left.items()):
            if gid in active or not guest.usable(self.hass, gid):
                self.visit_left.pop(gid)  # wieder da oder gesperrt
            elif now - left >= WINDOW_AFTER:
                self.visit_left.pop(gid)
                self._save()
                guest.windows_after(self.hass, gid, self)

    def expire_visits(self) -> None:
        """Jede Minute: abgelaufene Besuche beenden – die Räume müssen es sofort erfahren."""
        self.run_plans()
        self.check_left()
        from . import guest

        active = self.active_visits()
        if len(active) != len(self.visits):
            for gid in set(self.visits) - set(active):
                guest.visit_expired(self.hass, gid, self)
                self.visit_left[gid] = dt_util.utcnow()
            self.visits = active
            self.visit_rooms = {k: v for k, v in self.visit_rooms.items() if k in active}
            self.visit_since = {k: v for k, v in self.visit_since.items() if k in active}
            self._visit_over()
        if guest.has_expired(self.hass):
            self.hass.async_create_task(guest.async_prune(self.hass))

    def _visit_over(self) -> None:
        if not self.active_visits():
            self.visit_targets.clear()
            self.visit_changed.clear()
            self.visit_rooms.clear()
            self.log.add(CAT_PRESENCE, tr("Gastzugang: Besuch beendet"), tr("es gilt wieder die normale Regelung"))
        self._visits_changed()

    def set_visit_target(self, entry_id: str, value: float) -> None:
        self.visit_targets[entry_id] = value
        self.visit_changed[entry_id] = dt_util.utcnow()
        self._visits_changed()

    def limit_visit(self, gid: str, until: datetime, start: datetime | None) -> None:
        """Gültigkeit geändert: nichts darf über das neue Ende oder vor dem neuen Beginn laufen."""
        if (start is not None and dt_util.utcnow() < start) or until <= dt_util.utcnow():
            self.end_visit(gid, plans=True)
            return
        if gid in self.visit_plans:
            at, end = self.visit_plans[gid]
            if at >= until:
                self.cancel_plan(gid)
            else:
                self.visit_plans[gid] = (at, min(end, until))
        if gid in self.visits and self.visits[gid] > until:
            self.visits[gid] = until
            self._visits_changed()

    def visits_recheck(self) -> None:
        """Freigegebene Räume geändert: laufende Besuche sofort neu bewerten."""
        if self.visits:
            self._visits_changed()

    def _visits_changed(self) -> None:
        self._evaluate_presence()
        self._save()
        self._changed()
