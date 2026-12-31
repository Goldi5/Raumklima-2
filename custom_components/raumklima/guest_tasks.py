"""Störungen, bei denen ein Gast vor Ort helfen kann.

Aus den Gesundheitsmeldungen kommt nur, was man ohne Fachwissen erledigen kann: Batterie wechseln,
nach einem Fühler oder Kontakt sehen, ein Fenster schließen. Der Gast bekommt Art, Raum und
Gerätename – nie Entitäts-Kennungen oder den technischen Text.

Die Gesundheitsprüfung meldet einen stummen Fühler erst nach einer Stunde und zählt nach jedem
Neustart neu. Wer gerade vor Ort ist, soll ihn früher sehen: dafür schaut die Seite selbst nach.
"""

from __future__ import annotations

from datetime import datetime, timedelta
import hashlib
from typing import Any

from homeassistant.util import dt as dt_util

from .logic import is_valid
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
SILENT_AFTER = timedelta(minutes=5)  # nach einem Neustart melden sich Funkgeräte erst nach und nach


def _silent(room: Any) -> dict[str, datetime]:
    """Geräte des Raums, die gerade keinen Wert liefern: Art → seit wann."""
    watched = [(SENSOR, room.temp_sensor), (TRV, None if room.monitor else room.trv), *((WINDOW_SENSOR, w) for w in room.windows)]
    silent: dict[str, datetime] = {}
    for kind, entity in watched:
        state = room.hass.states.get(entity) if entity else None
        if state is not None and not is_valid(state.state):
            silent[kind] = min(state.last_changed, silent.get(kind, state.last_changed))
    return silent


def silent_rooms(hub: Any) -> dict[str, list[str]]:
    """Raum → Geräte, die gerade keinen Wert liefern, auch wenn es erst seit Sekunden so ist."""
    return {eid: list(kinds) for eid, room in hub.rooms.items() if (kinds := _silent(room))}


def open_tasks(hub: Any, only: list[str] | None = None) -> list[dict[str, Any]]:
    """Aktuelle Störungen der Wohnung oder der freigegebenen Räume, jede nur einmal."""
    found: dict[str, dict[str, Any]] = {}

    def add(entry_id: str, kind: str, device: str = "") -> None:
        if only is not None and entry_id not in only:
            return
        tid = hashlib.sha256(f"{entry_id}|{kind}|{device}".encode()).hexdigest()[:12]
        found[tid] = {"id": tid, "room": names.get(entry_id) or rooms[entry_id].name, "type": kind, "device": device}

    now = dt_util.utcnow()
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
            add(entry_id, kind, device)
    for entry_id, room in rooms.items():
        for kind, since in _silent(room).items():
            if now - since >= SILENT_AFTER:
                add(entry_id, kind)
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
    grant["stuck"] = [d for d in grant.get("stuck") or [] if d["id"] != task["id"]]


def is_stuck(grant: dict[str, Any], task_id: str) -> bool:
    """Hat der Gast gemeldet, dass er es gerade nicht erledigen kann?"""
    now = dt_util.utcnow()
    return any(
        d["id"] == task_id and (at := parse_dt(d.get("at"))) is not None and now - at < REOPEN
        for d in grant.get("stuck") or []
    )


def mark_stuck(grant: dict[str, Any], task: dict[str, Any], text: str) -> None:
    rest = [d for d in grant.get("stuck") or [] if d["id"] != task["id"]]
    grant["stuck"] = [*rest, {**task, "at": dt_util.utcnow().isoformat(), "text": text}][-MAX_DONE:]


def stuck_list(grant: dict[str, Any], hub: Any) -> list[dict[str, Any]]:
    """Für die Einstellungen: was offen blieb, weil es der Gast nicht erledigen konnte."""
    if hub is None:
        return []
    still = {t["id"] for t in open_tasks(hub)}
    return [d for d in reversed(grant.get("stuck") or []) if d["id"] in still]


def fixed_now(grant: dict[str, Any], hub: Any, rooms: set[str]) -> list[dict[str, str]]:
    """Für die Gastseite: was nach seinem „Erledigt“ in den letzten 24 Stunden wieder geht."""
    now = dt_util.utcnow()
    return [
        {"room": d["room"], "type": d["type"]}
        for d in done_list(grant, hub)
        if d["fixed"] and d.get("room") in rooms and (at := parse_dt(d.get("at"))) is not None and now - at < REOPEN
    ]


def done_list(grant: dict[str, Any], hub: Any) -> list[dict[str, Any]]:
    """Für die Einstellungen: was der Gast erledigt hat und ob es geholfen hat."""
    if hub is None:
        return [{**d, "fixed": True} for d in reversed(grant.get("done") or [])]
    still = {t["id"] for t in open_tasks(hub)}
    names = hub.insights.short_names()
    # Kurz nach einem Neustart ist ein stummes Gerät noch keine Störung, repariert ist es aber auch nicht
    quiet = {(names.get(eid), kind) for eid, kinds in silent_rooms(hub).items() for kind in kinds}
    return [
        {**d, "fixed": d["id"] not in still and (d.get("room"), d.get("type")) not in quiet}
        for d in reversed(grant.get("done") or [])
    ]
