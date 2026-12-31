"""Störungen, bei denen ein Gast vor Ort helfen kann.

Aus den Gesundheitsmeldungen kommt nur, was man ohne Fachwissen erledigen kann: Batterie wechseln,
nach einem Fühler oder Kontakt sehen, ein Fenster schließen. Der Gast bekommt Art, Raum und
Gerätename – nie Entitäts-Kennungen oder den technischen Text.
"""

from __future__ import annotations

from datetime import timedelta
import hashlib
from typing import Any

from homeassistant.util import dt as dt_util

from .shared import parse_dt

BATTERY, SENSOR, TRV, WINDOW_SENSOR, WINDOW_OPEN = "battery", "sensor", "trv", "window_sensor", "window_open"
_CODES = {
    "battery": BATTERY,
    "battery_forecast": BATTERY,
    "sensor_missing": SENSOR,
    "sensor_frozen": SENSOR,
    "zone_sensor": SENSOR,
    "trv_offline": TRV,
    "extra_trv_down": TRV,
    "window_sensor": WINDOW_SENSOR,
    "window_open_long": WINDOW_OPEN,
}
REOPEN = timedelta(hours=24)  # so lange darf eine erledigte Störung noch nachlaufen
MAX_DONE = 20


def open_tasks(hub: Any) -> list[dict[str, Any]]:
    """Aktuelle Störungen der Wohnung, jede nur einmal."""
    found: dict[str, dict[str, Any]] = {}
    rooms = hub.rooms
    names = hub.insights.short_names()
    for entry_id, issues in hub.insights.issues.items():
        room = rooms.get(entry_id)
        if room is None:
            continue
        for issue in issues:
            code, _, detail = issue.code.partition(":")
            if (kind := _CODES.get(code)) is None:
                continue
            device = detail if kind == BATTERY else ""
            tid = hashlib.sha256(f"{entry_id}|{kind}|{device}".encode()).hexdigest()[:12]
            found[tid] = {"id": tid, "room": names.get(entry_id) or room.name, "type": kind, "device": device}
    return sorted(found.values(), key=lambda x: (str(x["room"]).casefold(), x["type"], x["device"]))


def is_done(grant: dict[str, Any], task_id: str) -> bool:
    """Vom Gast erledigt gemeldet – besteht die Störung danach länger, ist sie wieder offen."""
    now = dt_util.utcnow()
    return any(
        d["id"] == task_id and (at := parse_dt(d.get("at"))) is not None and now - at < REOPEN
        for d in grant.get("done") or []
    )


def mark_done(grant: dict[str, Any], task: dict[str, Any]) -> None:
    rest = [d for d in grant.get("done") or [] if d["id"] != task["id"]]
    grant["done"] = [*rest, {**task, "at": dt_util.utcnow().isoformat()}][-MAX_DONE:]


def done_list(grant: dict[str, Any], hub: Any) -> list[dict[str, Any]]:
    """Für die Einstellungen: was der Gast erledigt hat und ob es geholfen hat."""
    still = {t["id"] for t in open_tasks(hub)} if hub is not None else set()
    return [{**d, "fixed": d["id"] not in still} for d in reversed(grant.get("done") or [])]
