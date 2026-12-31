"""Was ein Gast auslöst: Nachricht an die Bewohner, Zugriffsliste und kurze Texte von ihm.

Der Name des Gastes und sein Text stehen nur in der Nachricht und in der privaten Ablage der
Zugänge – nie im Entscheidungsprotokoll, das auch in die Diagnose-Datei wandert.
"""

from __future__ import annotations

from collections import deque
from datetime import datetime, timedelta
import time
from typing import Any

from homeassistant.core import callback
from homeassistant.helpers.event import async_call_later
from homeassistant.util import dt as dt_util

from .const import KIND_HEALTH
from .msg import tr
from .shared import parse_dt

OPEN, HEAT, STOP, DRY_ON, DRY_OFF, HERE = "open", "heat", "stop", "dry_on", "dry_off", "here"
# Wählbar je Gast; beide Richtungen des Entfeuchters gehören zusammen
PUSH_KINDS = (HEAT, STOP, "dryer", OPEN, "device", "summary", "window")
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
# Zugang → (gesammelte Zeilen, Abbruch)
_WAITING: dict[str, tuple[list[str], Any]] = {}
BUNDLE_SECONDS = 90


def seen_anew(gid: str) -> None:
    _SEEN.pop(gid, None)


def forget(gid: str) -> None:
    _SEEN.pop(gid, None)
    _TEXTS.pop(gid, None)
    if (waiting := _WAITING.pop(gid, None)) is not None:
        waiting[1]()


def record(gid: str, grant: dict[str, Any], hub: Any, what: str, until: datetime | None = None, summary: str = "", device: dict[str, str] | None = None) -> bool:
    """Ereignis festhalten und melden, je nachdem was für diesen Gast eingeschaltet ist. True = speichern."""
    if what == OPEN:
        now = time.monotonic()
        last, _SEEN[gid] = _SEEN.get(gid), now
        if last is not None and now - last < LOG_GAP:
            return False
    if what == STOP and summary and "summary" in (grant.get("push") or ()):
        later(gid, hub, grant, summary)  # enthält das Ende schon, eine zweite Nachricht wäre doppelt
    elif ("dryer" if what in (DRY_ON, DRY_OFF) else what) in (grant.get("push") or ()):
        later(gid, hub, grant, _text(grant["name"], what, until))
    if not grant.get("log"):
        return False
    _log(grant, what, device)
    return True


def _log(grant: dict[str, Any], what: str, device: dict[str, str] | None) -> None:
    oldest = (dt_util.utcnow() - timedelta(days=LOG_DAYS)).isoformat()
    kept = [x for x in grant.get("seen") or [] if str(x.get("at")) >= oldest]
    entry = {"at": dt_util.utcnow().isoformat(), "what": what, **({"device": device} if device else {})}
    grant["seen"] = [*kept, entry][-LOG_MAX:]


def opened_with(grant: dict[str, Any], device: dict[str, str] | None) -> None:
    """Ein Gerät wurde neu gezählt, ohne dass gerade eine Zeile entstand.

    Beim allerersten Abruf hat der Browser noch keine Kennung; die Zeile von eben bekommt dann die genaue
    Geräteart. Sonst ist es ein zweites Gerät kurz nach dem ersten – das bekommt eine eigene Zeile.
    """
    if not grant.get("log") or device is None:
        return
    last = (grant.get("seen") or [None])[-1]
    at = parse_dt(last.get("at")) if last else None
    if last and last["what"] == OPEN and at is not None and dt_util.utcnow() - at < timedelta(minutes=1) and (last.get("device") or device)["browser"] in (device["browser"], "safari"):
        last["device"] = device
    else:
        _log(grant, OPEN, device)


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


def send(hub: Any, grant: dict[str, Any], text: str, data: dict[str, Any] | None = None) -> None:
    """Sofort melden, an die für diesen Gast gewählten Empfänger."""
    hub.notify(KIND_HEALTH, tr("🔑 Gastzugang {home}", home=hub.name), text, data, speak=False, private=True, to=grant.get("to"))


def later(gid: str, hub: Any, grant: dict[str, Any], text: str) -> None:
    """Kurz sammeln: Seite geöffnet, neues Gerät und Heizen an kommen sonst als drei Nachrichten hintereinander."""
    if BUNDLE_SECONDS <= 0:
        send(hub, grant, text)
        return
    if gid in _WAITING:
        if text not in _WAITING[gid][0]:
            _WAITING[gid][0].append(text)
        return
    lines = [text]

    @callback
    def _flush(_now: datetime) -> None:
        _WAITING.pop(gid, None)
        send(hub, grant, "\n".join(lines))

    _WAITING[gid] = (lines, async_call_later(hub.hass, BUNDLE_SECONDS, _flush))


def is_here(grant: dict[str, Any]) -> bool:
    """Hat sich der Gast vor Kurzem „ohne Heizen“ gemeldet?"""
    at = parse_dt(grant.get("here_at"))
    return at is not None and dt_util.utcnow() - at < timedelta(hours=HERE_HOURS)


def arrive_cold(grant: dict[str, Any], hub: Any) -> None:
    """„Ohne Heizen“: nur Bescheid geben. Der Gast tippt genau dafür, deshalb hängt es nicht an „Meldet“."""
    grant["here_at"] = dt_util.utcnow().isoformat()
    send(hub, grant, tr("{name} meldet über die Gastseite: Ich bin in der Wohnung. Die Heizung bleibt, wie sie ist.", name=grant["name"]))


def new_device(gid: str, grant: dict[str, Any], hub: Any, label: str) -> None:
    """Der Link wurde auf einem weiteren Gerät geöffnet."""
    if "device" in (grant.get("push") or ()):
        later(gid, hub, grant, tr("Neues Gerät beim Link von {name}: {device}.", name=grant["name"], device=label))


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


def summary_of(grant: dict[str, Any], hub: Any, since: datetime | None, rooms: list[Any], names: dict[str, str], what: Any) -> str:
    """Nach dem Besuch in einem Text: wie lange geheizt, welches Fenster offen, was erledigt oder liegen blieb."""
    parts = [tr("Das Heizen von {name} ist beendet.", name=grant["name"])]
    if since is not None:
        minutes = max(1, round((dt_util.utcnow() - since).total_seconds() / 60))
        parts.append(tr("Dauer: {h}:{m} Std.", h=minutes // 60, m=f"{minutes % 60:02d}"))
    opened = [names.get(r.entry.entry_id) or r.name for r in rooms if r.window_open]
    if opened:
        parts.append(tr("Fenster noch offen: {r}.", r=", ".join(sorted(opened))))
    begin = since.isoformat() if since is not None else ""

    def items(key: str) -> str:
        return ", ".join(f"{d['room']} ({what(d)})" for d in grant.get(key) or [] if begin and str(d.get("at")) >= begin)

    if done := items("done"):
        parts.append(tr("Erledigt: {x}.", x=done))
    if stuck := items("stuck"):
        parts.append(tr("Ging nicht: {x}.", x=stuck))
    return " ".join(parts)


def windows_open(grant: dict[str, Any], hub: Any, names: list[str]) -> None:
    if names and "window" in (grant.get("push") or ()):
        send(hub, grant, tr("{name} ist seit einer Stunde weg oder heizt nicht mehr. Noch offen: {r}.", name=grant["name"], r=", ".join(sorted(names))))


def reply(grant: dict[str, Any], raw: Any) -> bool:
    """Antwort der Bewohner; der Gast liest sie, wenn er seine Seite öffnet."""
    text = clean(raw)
    if not text:
        return False
    grant["inbox"] = [*(grant.get("inbox") or []), {"at": dt_util.utcnow().isoformat(), "text": text, "me": True, "read": False}][-INBOX_MAX:]
    return True


def unread(grant: dict[str, Any]) -> list[str]:
    return [m["text"] for m in grant.get("inbox") or [] if m.get("me") and not m.get("read")]


def mark_read(grant: dict[str, Any]) -> bool:
    """„Gelesen“ angetippt. True = es gab etwas Neues."""
    new = [m for m in grant.get("inbox") or [] if m.get("me") and not m.get("read")]
    for m in new:
        m["read"] = True
    return bool(new)


def write(gid: str, grant: dict[str, Any], hub: Any, raw: Any) -> str:
    """Nachricht des Gastes annehmen: ``ok``, ``invalid`` oder ``slow``."""
    text = clean(raw)
    if not text:
        return "invalid"
    if not may_write(gid):
        return "slow"
    grant["inbox"] = [*(grant.get("inbox") or []), {"at": dt_util.utcnow().isoformat(), "text": text}][-INBOX_MAX:]
    send(hub, grant, tr("{name} schreibt: {text}", name=grant["name"], text=text))
    return "ok"
