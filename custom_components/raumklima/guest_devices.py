"""Mit welchen Geräten ein Gast-Link geöffnet wird – damit auffällt, wenn er weitergegeben wurde.

Nur wenn es für den Gast eingeschaltet ist. Die Gastseite würfelt dann eine Kennung und merkt sie sich im
Browser; hier steht davon nur ein Hash, der allein für diesen Gast gilt. Dazu kommen Geräteart und Browser
aus einer festen Liste. Die Browser-Kennung selbst und die Internet-Adresse werden nicht gespeichert.
"""

from __future__ import annotations

from collections import deque
from datetime import timedelta
import hashlib
import re
import time
from typing import Any

from homeassistant.util import dt as dt_util

from .guest_events import LOG_DAYS, LOG_GAP
from .msg import tr

HEADER = "X-Raumklima-Device"
PUSH = "device"
MAX_DEVICES = 20
NEW_PER_HOUR = 6  # wer den Link hat, könnte sich sonst beliebig viele Geräte ausdenken
_ID = re.compile(r"([0-9a-f]{32})(t?)(a?)")  # „t“: Bildschirm zum Antippen, „a“: vom Startbildschirm geöffnet
_BROWSERS = (
    ("edge", ("Edg/", "EdgA/", "EdgiOS/")),
    ("samsung", ("SamsungBrowser/",)),
    ("opera", ("OPR/", "OPT/")),
    ("firefox", ("Firefox/", "FxiOS/")),
    ("chrome", ("Chrome/", "CriOS/")),
    ("safari", ("Safari/",)),
)

_SEEN: dict[tuple[str, str], float] = {}
_NEW: dict[str, deque[float]] = {}


def kind_of(agent: str, touch: bool) -> str:
    if "iPhone" in agent:
        return "iphone"
    if "iPad" in agent or ("Macintosh" in agent and touch):  # das iPad gibt sich als Mac aus
        return "ipad"
    if "Android" in agent:
        return "phone" if "Mobile" in agent else "tablet"
    for mark, kind in (("Windows", "windows"), ("Macintosh", "mac"), ("Linux", "linux"), ("CrOS", "linux")):
        if mark in agent:
            return kind
    return "other"


def browser_of(agent: str) -> str:
    return next((name for name, marks in _BROWSERS if any(m in agent for m in marks)), "")


def describe(grant: dict[str, Any], raw: str | None, agent: str) -> dict[str, str] | None:
    """Geräteart und Browser für eine Zeile im Verlauf, nur wenn „Geräte festhalten“ an ist."""
    if not grant.get("track"):
        return None
    match = _ID.fullmatch(raw or "")
    return {"kind": kind_of(agent, bool(match and match[2])), "browser": "home" if match and match[3] else browser_of(agent)}


def forget(gid: str) -> None:
    _NEW.pop(gid, None)
    for key in [k for k in _SEEN if k[0] == gid]:
        _SEEN.pop(key)


def clear(gid: str, grant: dict[str, Any]) -> None:
    """Liste leeren: ausgeschaltet oder neuer Link."""
    grant.pop("devices", None)
    if grant.get("seen"):
        grant["seen"] = [{k: v for k, v in x.items() if k != "device"} for x in grant["seen"]]
    forget(gid)


def record(gid: str, grant: dict[str, Any], raw: str | None, agent: str) -> tuple[bool, dict[str, Any] | None]:
    """Öffnen zählen. Liefert (speichern?, neues Gerät – aber nie das erste)."""
    if not grant.get("track") or not (match := _ID.fullmatch(raw or "")):
        return False, None
    did = hashlib.sha256(f"{gid}:{match[1]}".encode()).hexdigest()[:16]
    now, stamp = time.monotonic(), dt_util.utcnow()
    devices: list[dict[str, Any]] = grant.get("devices") or []
    known = next((d for d in devices if d["id"] == did), None)
    last = _SEEN.get((gid, did))
    if known is not None:
        _SEEN[(gid, did)] = now
        if last is not None and now - last < LOG_GAP:
            return False, None
        known.update(last=stamp.isoformat(), count=known["count"] + 1)
        return True, None
    fresh = _NEW.setdefault(gid, deque())
    while fresh and now - fresh[0] > 3600:
        fresh.popleft()
    if len(fresh) >= NEW_PER_HOUR:
        return False, None
    fresh.append(now)
    _SEEN[(gid, did)] = now
    device = {
        "id": did, "kind": kind_of(agent, bool(match[2])), "browser": "home" if match[3] else browser_of(agent),
        "first": stamp.isoformat(), "last": stamp.isoformat(), "count": 1,
    }
    oldest = (stamp - timedelta(days=LOG_DAYS)).isoformat()
    kept = sorted((d for d in devices if d["last"] >= oldest), key=lambda d: d["last"])[-(MAX_DEVICES - 1):]
    grant["devices"] = [*kept, device]
    return True, device if devices else None


def listed(grant: dict[str, Any]) -> list[dict[str, Any]]:
    """Für die Einstellungen, zuletzt benutzte zuerst."""
    oldest = (dt_util.utcnow() - timedelta(days=LOG_DAYS)).isoformat()
    rows = sorted((d for d in grant.get("devices") or [] if d["last"] >= oldest), key=lambda d: d["last"], reverse=True)
    return [{k: d[k] for k in ("kind", "browser", "first", "last", "count")} for d in rows]


def label(device: dict[str, Any]) -> str:
    kind = {
        "iphone": "iPhone", "ipad": "iPad", "phone": tr("Android-Handy"), "tablet": tr("Android-Tablet"),
        "windows": tr("Windows-PC"), "mac": "Mac", "linux": tr("Linux-PC"),
    }.get(device["kind"]) or tr("unbekanntes Gerät")
    browser = {"home": tr("Startbildschirm"), "edge": "Edge", "samsung": "Samsung Internet", "opera": "Opera", "firefox": "Firefox", "chrome": "Chrome", "safari": "Safari"}.get(device["browser"])
    return f"{kind}, {browser}" if browser else kind
