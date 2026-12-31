"""Was ein Gast auslöst: Nachricht an die Bewohner, Zugriffsliste und kurze Texte von ihm.

Der Name des Gastes und sein Text stehen nur in der Nachricht und in der privaten Ablage der
Zugänge – nie im Entscheidungsprotokoll, das auch in die Diagnose-Datei wandert.
"""

from __future__ import annotations

from collections import deque
from datetime import datetime, timedelta
import time
from typing import Any

from homeassistant.util import dt as dt_util

from .const import KIND_HEALTH
from .msg import tr
from .shared import parse_dt

OPEN, HEAT, STOP, DRY_ON, DRY_OFF, HERE = "open", "heat", "stop", "dry_on", "dry_off", "here"
# Wählbar je Gast; beide Richtungen des Entfeuchters gehören zusammen
PUSH_KINDS = (HEAT, STOP, "dryer", OPEN, "device")
# Zugriffe: die Seite fragt alle 30 s nach – erst nach dieser Pause zählt es als neues Öffnen
LOG_GAP = 900.0
LOG_MAX = 50
LOG_DAYS = 30
TEXT_MAX = 300
INBOX_MAX = 20
TEXTS_PER_HOUR = 5
HERE_HOURS = 12  # so lange bleibt „da, ohne Heizen“ stehen und wird nicht noch einmal gemeldet

_SEEN: dict[str, float] = {}
_TEXTS: dict[str, deque[float]] = {}


def seen_anew(gid: str) -> None:
    _SEEN.pop(gid, None)


def forget(gid: str) -> None:
    _SEEN.pop(gid, None)
    _TEXTS.pop(gid, None)


def record(gid: str, grant: dict[str, Any], hub: Any, what: str, until: datetime | None = None) -> bool:
    """Ereignis festhalten und melden, je nachdem was für diesen Gast eingeschaltet ist. True = speichern."""
    if what == OPEN:
        now = time.monotonic()
        last, _SEEN[gid] = _SEEN.get(gid), now
        if last is not None and now - last < LOG_GAP:
            return False
    if ("dryer" if what in (DRY_ON, DRY_OFF) else what) in (grant.get("push") or ()):
        _send(hub, _text(grant["name"], what, until))
    if not grant.get("log"):
        return False
    oldest = (dt_util.utcnow() - timedelta(days=LOG_DAYS)).isoformat()
    kept = [x for x in grant.get("seen") or [] if str(x.get("at")) >= oldest]
    grant["seen"] = [*kept, {"at": dt_util.utcnow().isoformat(), "what": what}][-LOG_MAX:]
    return True


def _text(name: str, what: str, until: datetime | None) -> str:
    if what == HEAT and until is not None:
        return tr("{name} heizt bis {t}.", name=name, t=dt_util.as_local(until).strftime("%d.%m. %H:%M"))
    return {
        OPEN: tr("{name} hat die Gastseite geöffnet.", name=name),
        HEAT: tr("{name} hat das Heizen gestartet.", name=name),
        STOP: tr("Das Heizen von {name} ist beendet.", name=name),
        DRY_ON: tr("{name} hat den Entfeuchter eingeschaltet.", name=name),
        DRY_OFF: tr("{name} hat den Entfeuchter ausgeschaltet.", name=name),
    }[what]


def _send(hub: Any, text: str) -> None:
    hub.notify(KIND_HEALTH, tr("🔑 Gastzugang {home}", home=hub.name), text, speak=False, private=True)


def is_here(grant: dict[str, Any]) -> bool:
    """Hat sich der Gast vor Kurzem „ohne Heizen“ gemeldet?"""
    at = parse_dt(grant.get("here_at"))
    return at is not None and dt_util.utcnow() - at < timedelta(hours=HERE_HOURS)


def arrive_cold(grant: dict[str, Any], hub: Any) -> None:
    """„Ohne Heizen“: nur Bescheid geben. Der Gast tippt genau dafür, deshalb hängt es nicht an „Meldet“."""
    grant["here_at"] = dt_util.utcnow().isoformat()
    _send(hub, tr("{name} ist da und heizt nicht.", name=grant["name"]))


def new_device(grant: dict[str, Any], hub: Any, label: str) -> None:
    """Der Link wurde auf einem weiteren Gerät geöffnet."""
    if "device" in (grant.get("push") or ()):
        _send(hub, tr("Neues Gerät beim Link von {name}: {device}.", name=grant["name"], device=label))


def clean(raw: Any, limit: int = TEXT_MAX) -> str:
    """Freitext entschärfen: keine Steuerzeichen, keine Klammern für Vorlagen oder HTML."""
    if not isinstance(raw, str):
        return ""
    text = "".join(c if c.isprintable() else " " for c in raw).translate(str.maketrans("{}<>", "()()"))
    return " ".join(text.split())[:limit]


def may_write(gid: str) -> bool:
    """Bremse für Texte an die Bewohner; ein erlaubter zählt sofort mit."""
    sent, now = _TEXTS.setdefault(gid, deque()), time.monotonic()
    while sent and now - sent[0] > 3600:
        sent.popleft()
    if len(sent) >= TEXTS_PER_HOUR:
        return False
    sent.append(now)
    return True


def write(gid: str, grant: dict[str, Any], hub: Any, raw: Any) -> str:
    """Nachricht des Gastes annehmen: ``ok``, ``invalid`` oder ``slow``."""
    text = clean(raw)
    if not text:
        return "invalid"
    if not may_write(gid):
        return "slow"
    grant["inbox"] = [*(grant.get("inbox") or []), {"at": dt_util.utcnow().isoformat(), "text": text}][-INBOX_MAX:]
    _send(hub, tr("{name} schreibt: {text}", name=grant["name"], text=text))
    return "ok"
