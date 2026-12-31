"""Gastzugang: eine kleine Seite per Link, ohne Home-Assistant-Konto.

Was der Link kann, steht hier vollständig: Räume **einer** Wohnung sehen und – wenn erlaubt –
für die Dauer eines Besuchs warm stellen. Er gibt keine Anmeldung bei Home Assistant, kein
Token und keine Entitäts-Kennungen heraus.

Sicherheit:
- Schlüssel mit 128 Bit Zufall. Er liegt in der privaten Ablage dieser Integration (nur für den Besitzer
  lesbar, wie die Anmeldungen von Home Assistant selbst), damit ein Administrator den Link noch einmal
  ansehen kann. Liste, Diagnose und Protokoll enthalten ihn nie; verglichen wird sein SHA-256.
- Er steht im Link hinter „#“: Browser schicken diesen Teil nie mit, er landet also weder in
  Zugriffsprotokollen noch in der Link-Vorschau von Messengern. Die Seite sendet ihn als Kopfzeile.
- Abrufen ändert nie etwas an der Heizung, Aktionen gehen nur per POST und sind gebremst.
- Rechte, Grenzen, Ablauf und Wohnung prüft der Server bei jeder Anfrage.

Datenschutz: Zugänge laufen spätestens nach ``MAX_DAYS`` ab und werden dann gelöscht. Wann
jemand die Seite öffnet, wird nur festgehalten, wenn es für den Zugang eingeschaltet ist – dann steht
es auch auf der Gastseite. Gespeichert wird der Zeitpunkt, keine Adresse. Geräteart und Browser nur, wenn
„Geräte festhalten“ eingeschaltet ist (siehe ``guest_devices``); auch das liest der Gast auf seiner Seite. Das
Protokoll der Heizung nennt keinen Namen.
"""

from __future__ import annotations

import asyncio
from collections import deque
from datetime import datetime, time as dtime, timedelta
import hashlib
import hmac
import json
from pathlib import Path
import re
import secrets
import time
from typing import Any

from aiohttp import web
from homeassistant.components import persistent_notification
from homeassistant.components.http import HomeAssistantView
from homeassistant.core import Event, HomeAssistant
from homeassistant.helpers.network import NoURLAvailableError, get_url
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util
from yarl import URL

from . import guest_devices, guest_events, guest_history, guest_photos, guest_tasks
from .const import DOMAIN, KIND_HEALTH, NOTIFY_ACTION_EVENT, VERSION
from .msg import tr
from .planning import AWAY_STAGES
from .room_const import REASON_EMPTY, REASON_MANUAL, REASON_SCHEDULE_FALLBACK, REASON_SEASON, REASON_SLEEP
from .shared import iso, parse_dt
from .ventilation import VENT_PLEASE_OPEN

STORAGE_KEY = f"{DOMAIN}.guests"
STORAGE_VERSION = 1
# Kurz, damit der Link handlich bleibt. Unter /api, weil der Service-Worker von Home Assistant
# andere Pfade in angemeldeten Browsern mit der eigenen Oberfläche beantwortet.
PAGE_URL = "/api/rk"
HEADER = "X-Raumklima-Guest"
TOKEN_BYTES = 16  # 128 Bit = 22 Zeichen: nicht zu erraten und noch gut lesbar
TOKEN_LENGTH = 22
MAX_DAYS = 92
MAX_GRANTS = 20
_KEEP = object()  # „nicht angegeben“: None heißt bei den Räumen „alle“
FITS_WITHIN = 0.5  # so weit unter dem Soll gilt die Temperatur noch als in Ordnung
MODE_VIEW = "view"
MODE_CONTROL = "control"
MODES = (MODE_VIEW, MODE_CONTROL)
# Wie viel die Seite zeigt. Ziel, „abgesenkt“ und Zeitplan verraten, ob jemand zu Hause ist –
# deshalb gibt es sie nur in der höchsten Stufe, und die mittlere ist Standard.
SHOW_LITTLE, SHOW_MEDIUM, SHOW_ALL = "little", "medium", "all"
SHOWS = (SHOW_LITTLE, SHOW_MEDIUM, SHOW_ALL)
MAX_BODY = 2048
READ_TIMEOUT = 10
# Bremse je Zugang: jede Änderung ist ein Funkbefehl an ein Batterie-Thermostat
RATE_COUNT = 30
RATE_WINDOW = 300.0
NOTE_MAX = 300
HINT_MAX = 160
PREVIEW_MINUTES = 30
LONGER_WITHIN = timedelta(days=7)  # ab dann darf der Gast um Verlängerung bitten
CHECK_ITEMS, CHECK_LENGTH = 12, 80
CHECK_KEEP = timedelta(hours=24)  # danach ist die Checkliste wieder leer, für den nächsten Besuch
WARM_MAX = 720  # Minuten; darüber ist die Schätzung nichts wert
PLAN_DAYS = 1  # Ankunft anmelden: heute und morgen

_KEY = "guest_grants"
_STORE = "guest_store"
_PAGE = "guest_page"
_BASE = "guest_base"
_HINTS = "guest_hints"
_PAGE_ID = "guest_page_id"
_ICON = "guest_icon"
_CHECKS = "guest_checks"
_PREVIEW = "guest_preview"
# Gründe, aus denen ein Raum bewusst kühler ist
LOWERED = frozenset({*AWAY_STAGES, REASON_SLEEP, REASON_SCHEDULE_FALLBACK, REASON_EMPTY})
_RATE: dict[str, deque[float]] = {}
_ANSWER = re.compile(r"RAUMKLIMA_GUEST_([0-9a-f]{16})_(0|7|30)")



def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _grants(hass: HomeAssistant) -> dict[str, dict[str, Any]]:
    return hass.data.setdefault(DOMAIN, {}).setdefault(_KEY, {})


async def async_setup(hass: HomeAssistant) -> None:
    """Zugänge und Seite laden."""
    store: Store = Store(hass, STORAGE_VERSION, STORAGE_KEY, private=True)
    raw = await store.async_load() or {}
    data = hass.data.setdefault(DOMAIN, {})
    data[_STORE] = store
    data[_KEY] = {
        str(k): v
        for k, v in (raw.get("grants") or {}).items()
        if isinstance(v, dict) and v.get("hash") and v.get("home") and parse_dt(v.get("until"))
    }
    data[_BASE] = raw.get("base") or None

    async def _action(event: Event) -> None:
        await _on_answer(hass, str(event.data.get("action") or ""))

    hass.bus.async_listen(NOTIFY_ACTION_EVENT, _action)
    data[_HINTS] = {str(k): str(v) for k, v in (raw.get("hints") or {}).items() if v}
    page = Path(__file__).parent / "www" / "guest.html"
    data[_PAGE] = await hass.async_add_executor_job(page.read_text, "utf-8")
    data[_CHECKS] = {str(k): list(v) for k, v in (raw.get("checks") or {}).items() if isinstance(v, list) and v}
    data[_ICON] = await hass.async_add_executor_job(page.with_name("guest-icon.png").read_bytes)
    data[_PAGE_ID] = _hash(data[_PAGE])[:12]  # ändert sich mit der Seite: offene Tabs laden dann neu


async def _save(hass: HomeAssistant) -> None:
    store: Store | None = hass.data[DOMAIN].get(_STORE)
    if store is not None:
        await store.async_save({"grants": _grants(hass), "base": hass.data[DOMAIN].get(_BASE), "hints": hints(hass), "checks": hass.data[DOMAIN].get(_CHECKS) or {}})


def hints(hass: HomeAssistant) -> dict[str, str]:
    """Raum → wo seine Geräte liegen; steht auf der Gastseite, wenn dort etwas ausfällt."""
    return hass.data.setdefault(DOMAIN, {}).setdefault(_HINTS, {})


async def async_set_hint(hass: HomeAssistant, entry_id: str, text: str) -> None:
    if cleaned := guest_events.clean(text, HINT_MAX):
        hints(hass)[entry_id] = cleaned
    else:
        hints(hass).pop(entry_id, None)
    await _save(hass)


def checklist(hass: HomeAssistant, home: str) -> list[str]:
    """Abreise-Checkliste der Wohnung."""
    return list(((hass.data.get(DOMAIN) or {}).get(_CHECKS) or {}).get(home) or [])


async def async_set_checklist(hass: HomeAssistant, home: str, items: list[str]) -> None:
    cleaned = list(dict.fromkeys(x for item in items if (x := guest_events.clean(item, CHECK_LENGTH))))[:CHECK_ITEMS]
    lists = hass.data[DOMAIN].setdefault(_CHECKS, {})
    if cleaned:
        lists[home] = cleaned
    else:
        lists.pop(home, None)
    await _save(hass)


def checked(hass: HomeAssistant, grant: dict[str, Any]) -> list[dict[str, Any]]:
    """Punkte mit Haken – nur wenn die Liste für diesen Gast eingeschaltet ist."""
    if not grant.get("check"):
        return []
    done, now = grant.get("checked") or {}, dt_util.utcnow()
    return [
        {"text": x, "done": (at := parse_dt(done.get(x))) is not None and now - at < CHECK_KEEP}
        for x in checklist(hass, grant["home"])
    ]


def _notice_id(gid: str) -> str:
    return f"raumklima_guest_{gid}"


def _answered(hass: HomeAssistant, gid: str, grant: dict[str, Any]) -> None:
    """Bitte um Verlängerung ist beantwortet: auch aus den Mitteilungen nehmen."""
    if grant.pop("wants", None):
        persistent_notification.async_dismiss(hass, _notice_id(gid))
        if (hub := _hub(hass, grant["home"])) is not None:  # die Handy-Meldung mit den Knöpfen zurückziehen
            hass.async_create_task(hub.async_recall(_notice_id(gid)))


async def _on_answer(hass: HomeAssistant, action: str) -> None:
    """Knopf in der Handy-Meldung getippt: „+ 7 Tage“, „+ 30 Tage“ oder „Nein“."""
    match = _ANSWER.fullmatch(action)
    grant = _grants(hass).get(match[1]) if match else None
    if grant is None or not grant.get("wants") or _expired(grant):
        return  # schon beantwortet, gelöscht oder nicht von uns
    if match[2] == "0":
        await async_update(hass, grant["home"], match[1], longer=False)
        return
    until = min(parse_dt(grant["until"]) + timedelta(days=int(match[2])), dt_util.utcnow() + timedelta(days=MAX_DAYS))
    await async_update(hass, grant["home"], match[1], until=until)
    if (hub := _hub(hass, grant["home"])) is not None:
        last = dt_util.as_local(until - timedelta(seconds=1)).strftime("%d.%m.")
        guest_events.send(hub, grant, tr("Der Gast-Link von {name} gilt jetzt bis {t}.", name=grant["name"], t=last))


def preview_token(hass: HomeAssistant, home: str, gid: str) -> str | None:
    """Schlüssel nur zum Ansehen: gilt kurz, zählt nicht als Besuch und kann nichts auslösen."""
    grant = _grants(hass).get(gid)
    if grant is None or grant["home"] != home or _expired(grant):
        return None
    now = dt_util.utcnow()
    keep = {k: v for k, v in (hass.data[DOMAIN].get(_PREVIEW) or {}).items() if v[1] > now}
    token = secrets.token_urlsafe(TOKEN_BYTES)
    hass.data[DOMAIN][_PREVIEW] = {**dict(list(keep.items())[-9:]), _hash(token): (gid, now + timedelta(minutes=PREVIEW_MINUTES))}
    return token


def _preview(hass: HomeAssistant, token: str | None) -> tuple[str, dict[str, Any], Any] | None:
    """Ansicht für den Bewohner – auch wenn der Zugang gesperrt ist oder erst später gilt."""
    if not token or len(token) != TOKEN_LENGTH or not token.isascii():
        return None
    gid, until = (hass.data[DOMAIN].get(_PREVIEW) or {}).get(_hash(token)) or (None, None)
    grant = _grants(hass).get(gid) if gid and dt_util.utcnow() < until else None
    if grant is None or _expired(grant) or (hub := _hub(hass, grant["home"])) is None:
        return None
    return gid, grant, hub


def windows_after(hass: HomeAssistant, gid: str, hub: Any) -> None:
    """Eine Stunde nach dem Besuch: steht in den Räumen des Gastes noch ein Fenster offen?"""
    if (grant := _grants(hass).get(gid)) is None:
        return
    names = hub.insights.short_names()
    guest_events.windows_open(grant, hub, [names.get(eid) or r.name for eid, r in hub.rooms.items() if allows(grant, eid) and r.window_open])


def _hub(hass: HomeAssistant, home: str) -> Any:
    return (hass.data.get(DOMAIN) or {}).get("hubs", {}).get(home)


def _expired(grant: dict[str, Any]) -> bool:
    until = parse_dt(grant.get("until"))
    return until is None or dt_util.utcnow() >= until


def usable(hass: HomeAssistant, gid: str) -> bool:
    """Zugang vorhanden und nicht gesperrt."""
    grant = _grants(hass).get(gid)
    return grant is not None and not grant.get("blocked")


def has_expired(hass: HomeAssistant) -> bool:
    return any(_expired(g) for g in _grants(hass).values())


async def async_prune(hass: HomeAssistant) -> None:
    """Abgelaufene Zugänge löschen – samt Namen."""
    old = [(gid, g["home"]) for gid, g in _grants(hass).items() if _expired(g)]
    for gid, home in old:
        await async_delete(hass, home, gid)  # prüft selbst, ob es ihn noch gibt


def allows(grant: dict[str, Any], entry_id: str) -> bool:
    """Darf dieser Zugang den Raum sehen und stellen?"""
    return grant.get("rooms") is None or entry_id in grant["rooms"]


def visit_allows(hass: HomeAssistant, gid: str, entry_id: str) -> bool:
    grant = _grants(hass).get(gid)
    return grant is not None and allows(grant, entry_id)


def limited(hass: HomeAssistant, gid: str) -> bool:
    """Gilt der Zugang nur für einzelne Räume?"""
    return (_grants(hass).get(gid) or {}).get("rooms") is not None


def room_choices(hub: Any) -> list[dict[str, str]]:
    names = hub.insights.short_names()
    return sorted(({"id": eid, "name": names.get(eid) or r.name, "hint": hints(hub.hass).get(eid, ""), "photo": bool(guest_photos.tag(hub.hass, eid))} for eid, r in hub.rooms.items()), key=lambda x: x["name"].casefold())


async def async_create(
    hass: HomeAssistant, home: str, name: str, mode: str, until: datetime, title: str = "", tasks: bool = False,
    show: str = SHOW_MEDIUM, log: bool = False, rooms: list[str] | None = None,
    start: datetime | None = None, note: str = "", push: list[str] | None = None, write: bool = False,
    track: bool = False, check: bool = False, to: list[str] | None = None,
) -> tuple[str, str]:
    """Zugang anlegen. Liefert (Kennung, Schlüssel)."""
    if mode not in MODES or show not in SHOWS:
        raise ValueError("mode")
    now = dt_util.utcnow()
    if not _valid_span(start, until):
        raise ValueError("until")
    if sum(g["home"] == home for g in _grants(hass).values()) >= MAX_GRANTS:
        raise ValueError("count")
    gid, token = secrets.token_hex(8), secrets.token_urlsafe(TOKEN_BYTES)
    _grants(hass)[gid] = {
        "home": home,
        "name": name.strip()[:40],
        "title": title.strip()[:40],  # Überschrift der Gastseite, leer = Name der Wohnung
        "mode": mode,
        "show": show,
        "log": log,  # festhalten, wann der Gast die Seite öffnet und heizt
        "rooms": rooms,  # nur diese Räume, None = alle (auch später angelegte)
        "tasks": tasks,  # Störungen zeigen, bei denen der Gast helfen kann
        "from": iso(start),  # None = sofort
        "note": guest_events.clean(note, NOTE_MAX),  # steht oben auf der Gastseite
        "push": [k for k in guest_events.PUSH_KINDS if k in (push or [])],  # wann die Bewohner eine Nachricht bekommen
        "write": write,  # der Gast darf den Bewohnern schreiben
        "to": to,  # wer die Meldungen bekommt, None = alle mit Gesundheits-Meldungen
        "check": check,  # Abreise-Checkliste zeigen
        "track": track or guest_devices.PUSH in (push or []),  # Geräte festhalten, mit denen der Link geöffnet wird
        "until": iso(until),
        "hash": _hash(token),
        "key": token,
        "created": iso(now),
    }
    await _save(hass)
    return gid, token


def _valid_span(start: datetime | None, until: datetime) -> bool:
    now = dt_util.utcnow()
    return now < until <= now + timedelta(days=MAX_DAYS + 1) and (start is None or start < until)


async def async_renew(hass: HomeAssistant, home: str, gid: str) -> str | None:
    """Neuen Schlüssel ausgeben – der alte Link gilt ab sofort nicht mehr."""
    grant = _grants(hass).get(gid)
    if grant is None or grant["home"] != home or _expired(grant):
        return None
    token = secrets.token_urlsafe(TOKEN_BYTES)
    grant["hash"] = _hash(token)
    grant["key"] = token
    guest_devices.clear(gid, grant)  # die alten Geräte gehörten zum alten Link
    await _save(hass)
    return token


def key_of(hass: HomeAssistant, home: str, gid: str) -> str | None:
    """Schlüssel zum erneuten Anzeigen; Zugänge von vor 2.0.6b6 haben keinen gespeicherten."""
    grant = _grants(hass).get(gid)
    if grant is None or grant["home"] != home or grant.get("blocked") or _expired(grant):
        return None
    return grant.get("key")


async def async_update(
    hass: HomeAssistant, home: str, gid: str, mode: str | None = None, tasks: bool | None = None,
    show: str | None = None, log: bool | None = None, blocked: bool | None = None,
    rooms: list[str] | None | object = _KEEP, until: datetime | None = None, start: datetime | None | object = _KEEP,
    note: str | None = None, push: list[str] | None = None, write: bool | None = None,
    track: bool | None = None, check: bool | None = None, longer: bool | None = None,
    to: list[str] | None | object = _KEEP,
) -> bool:
    """Rechte eines schon verschickten Links ändern – der Link selbst bleibt gleich."""
    grant = _grants(hass).get(gid)
    if grant is None or grant["home"] != home or _expired(grant) or mode not in (None, *MODES) or show not in (None, *SHOWS):
        return False
    hub = _hub(hass, home)
    if until is not None or start is not _KEEP:
        new_until = until or parse_dt(grant["until"])
        new_start = parse_dt(grant.get("from")) if start is _KEEP else start
        if not _valid_span(new_start, new_until):
            raise ValueError("until")
        grant.update({"until": iso(new_until), "from": iso(new_start)})
        if until is not None:
            _answered(hass, gid, grant)
            grant.pop("refused", None)
        if hub is not None:
            hub.limit_visit(gid, new_until, new_start)
    if note is not None:
        grant["note"] = guest_events.clean(note, NOTE_MAX)
    if log or push is not None:
        guest_events.seen_anew(gid)  # neu eingeschaltet: das nächste Öffnen zählt sofort
    if push is not None:
        grant["push"] = [k for k in guest_events.PUSH_KINDS if k in push]
        if guest_devices.PUSH in push:
            grant["track"] = True  # ohne Liste wüsste niemand, welches Gerät neu ist
    if longer is False:
        _answered(hass, gid, grant)
        grant["refused"] = True  # nicht noch einmal fragen lassen, bis sich das Ende ändert
    if to is not _KEEP:
        grant["to"] = to
    if check is not None:
        grant["check"] = check
    if track is not None:
        grant["track"] = track
        if not track:
            guest_devices.clear(gid, grant)  # ausgeschaltet heißt auch: Bisheriges weg
            grant["push"] = [k for k in grant.get("push") or [] if k != guest_devices.PUSH]
    if write is not None:
        grant["write"] = write
        if not write:
            grant.pop("inbox", None)  # ausgeschaltet heißt auch: Bisheriges weg
    if mode is not None:
        grant["mode"] = mode
        if mode == MODE_VIEW and hub is not None:
            hub.end_visit(gid, plans=True)  # nicht weiterheizen, was der Gast nicht mehr beenden darf
    if tasks is not None:
        grant["tasks"] = tasks
    if show is not None:
        grant["show"] = show
    if rooms is not _KEEP:
        grant["rooms"] = rooms  # gilt sofort, auch für einen laufenden Besuch
        if hub is not None:
            hub.visits_recheck()
    if blocked is not None:
        grant["blocked"] = blocked
        if blocked and hub is not None:
            hub.end_visit(gid, plans=True)
    if log is not None:
        grant["log"] = log
        if not log:
            grant.pop("seen", None)  # ausgeschaltet heißt auch: Bisheriges weg
    await _save(hass)
    return True


async def async_reply(hass: HomeAssistant, home: str, gid: str, text: str) -> bool:
    grant = _grants(hass).get(gid)
    if grant is None or grant["home"] != home or not grant.get("write") or not guest_events.reply(grant, text):
        return False
    await _save(hass)
    return True


async def async_delete(hass: HomeAssistant, home: str, gid: str) -> bool:
    """Zugang endgültig löschen; ein laufender Besuch endet."""
    grant = _grants(hass).get(gid)
    if grant is None or grant["home"] != home:
        return False
    _answered(hass, gid, _grants(hass).pop(gid))
    _RATE.pop(gid, None)
    guest_events.forget(gid)
    guest_devices.forget(gid)
    if (hub := _hub(hass, home)) is not None:
        hub.end_visit(gid, plans=True)
    await _save(hass)
    return True


async def async_remove_home(hass: HomeAssistant, home: str) -> None:
    """Wohnung gelöscht: ihre Zugänge auch."""
    gone = [gid for gid, g in _grants(hass).items() if g["home"] == home]
    for gid in gone:
        _grants(hass).pop(gid)
    if gone:
        await _save(hass)


def list_grants(hass: HomeAssistant, home: str) -> list[dict[str, Any]]:
    """Zugänge für die Einstellungsseite (ohne Schlüssel und ohne dessen Hash)."""
    hub = _hub(hass, home)
    visits = hub.active_visits() if hub is not None else {}
    return [
        {
            "id": gid,
            "name": g["name"],
            "title": g.get("title") or "",
            "mode": g["mode"],
            "until": g["until"],
            "from": g.get("from"),
            "note": g.get("note") or "",
            "push": g.get("push") or [],
            "write": bool(g.get("write")),
            "inbox": list(reversed(g.get("inbox") or [])),
            "plan_at": iso(hub.visit_plans[gid][0]) if hub is not None and gid in hub.visit_plans else None,
            "visit_until": iso(visits.get(gid)),
            "show": g.get("show") or SHOW_MEDIUM,
            "blocked": bool(g.get("blocked")),
            "rooms": g.get("rooms"),
            "shown": bool(g.get("key")),  # Link lässt sich noch einmal anzeigen
            "created": g.get("created"),
            "tasks": bool(g.get("tasks")),
            "log": bool(g.get("log")),
            "to": g.get("to"),
            "check": bool(g.get("check")),
            "checked": checked(hass, g),
            "wants": g.get("wants"),
            "track": bool(g.get("track")),
            "devices": guest_devices.listed(g),
            "seen": list(reversed(g.get("seen") or [])),
            "done": guest_tasks.done_list(g, hub),
            "stuck": guest_tasks.stuck_list(g, hub),
        }
        for gid, g in _grants(hass).items()
        if g["home"] == home and not _expired(g)
    ]


def clean_base(raw: str) -> str:
    """Eigene Adresse prüfen: nur https und nur der Rechner – kein Pfad, keine Zugangsdaten."""
    try:
        url = URL(raw.strip())
        ok = (
            url.scheme == "https" and bool(url.host) and url.user is None and url.password is None
            and url.path in ("", "/") and not url.query_string and not url.fragment
        )
    except ValueError:
        ok = False
    if not ok or len(raw) > 200:
        raise ValueError("url")
    return str(url.origin())


async def async_set_base(hass: HomeAssistant, raw: str | None) -> None:
    """Eigene Adresse für die Links setzen (leer = automatisch)."""
    hass.data[DOMAIN][_BASE] = clean_base(raw) if raw and raw.strip() else None
    await _save(hass)


def address(hass: HomeAssistant) -> dict[str, Any]:
    """Womit die Links beginnen: eigene Angabe, Nabu Casa, Adresse aus HA oder nur das WLAN."""
    if own := hass.data[DOMAIN].get(_BASE):
        return {"url": own, "source": "own"}
    for source, kwargs in (
        ("external", {"allow_cloud": False}),
        ("cloud", {"require_current_request": False}),
    ):
        try:
            return {"url": get_url(hass, allow_internal=False, require_ssl=True, **kwargs).rstrip("/"), "source": source}
        except NoURLAvailableError:
            continue
    try:
        return {"url": get_url(hass, allow_external=False, allow_cloud=False).rstrip("/"), "source": "local"}
    except NoURLAvailableError:
        return {"url": None, "source": "none"}


def link_for(hass: HomeAssistant, token: str) -> dict[str, Any]:
    """Fertiger Link. Ohne Adresse von außen geht er nur im eigenen WLAN (``local``)."""
    base = address(hass)
    if base["url"] is None:
        return {"url": None, "local": True}
    return {"url": f"{base['url']}{PAGE_URL}#{token}", "local": base["source"] == "local"}


def _resolve(hass: HomeAssistant, token: str | None) -> tuple[str, dict[str, Any], Any] | None:
    """Schlüssel → (Kennung, Zugang, Wohnung) oder None (unbekannt, abgelaufen, gesperrt)."""
    if not token or len(token) != TOKEN_LENGTH or not token.isascii():
        return None
    want = _hash(token)
    found: tuple[str, dict[str, Any]] | None = None
    for gid, grant in _grants(hass).items():
        if hmac.compare_digest(str(grant["hash"]), want):
            found = (gid, grant)
    if found is None or found[1].get("blocked") or _expired(found[1]):
        return None
    hub = _hub(hass, found[1]["home"])
    return (*found, hub) if hub is not None else None


def _allowed(gid: str) -> bool:
    now = time.monotonic()
    seen = _RATE.setdefault(gid, deque())
    while seen and now - seen[0] > RATE_WINDOW:
        seen.popleft()
    if len(seen) >= RATE_COUNT:
        return False
    seen.append(now)
    return True


def _summary(gid: str, grant: dict[str, Any], hub: Any) -> str:
    """Vor dem Beenden aufrufen: danach ist der Beginn des Besuchs vergessen."""
    rooms = [r for eid, r in hub.rooms.items() if allows(grant, eid)]
    return guest_events.summary_of(grant, hub, hub.visit_since.get(gid), rooms, hub.insights.short_names(), _what)


async def _note(
    hass: HomeAssistant, gid: str, grant: dict[str, Any], hub: Any, what: str, summary: str = "", device: dict[str, str] | None = None,
) -> bool:
    """Zugriff festhalten und melden – nur was für diesen Gast eingeschaltet ist."""
    if guest_events.record(gid, grant, hub, what, hub.active_visits().get(gid), summary, device):
        await _save(hass)
        return True
    return False


def visit_started(hass: HomeAssistant, gid: str, hub: Any) -> None:
    """Angemeldete Ankunft: das Vorheizen hat begonnen."""
    if (grant := _grants(hass).get(gid)) is not None:
        hass.async_create_task(_note(hass, gid, grant, hub, guest_events.HEAT))


def visit_expired(hass: HomeAssistant, gid: str, hub: Any) -> None:
    """Besuch von selbst zu Ende gegangen."""
    if (grant := _grants(hass).get(gid)) is not None:
        hass.async_create_task(_note(hass, gid, grant, hub, guest_events.STOP, _summary(gid, grant, hub)))


def early(grant: dict[str, Any]) -> bool:
    """Gilt der Link erst später?"""
    start = parse_dt(grant.get("from"))
    return start is not None and dt_util.utcnow() < start


def plan_times(day: Any, clock: Any, stay: Any, grant_until: datetime) -> tuple[datetime, datetime] | None:
    """„heute 18:00, bis morgen“ → (Ankunft, warm bis) in UTC; None, wenn es nicht geht."""
    if day not in ("today", "tomorrow") or stay not in STAYS or not isinstance(clock, str):
        return None
    try:
        at_time = dtime.fromisoformat(clock)
    except ValueError:
        return None
    if at_time.tzinfo is not None:
        return None
    now = dt_util.now()
    date = now.date() + timedelta(days=PLAN_DAYS if day == "tomorrow" else 0)
    at = datetime.combine(date, at_time, tzinfo=now.tzinfo)
    until = visit_end(stay, grant_until, at)
    at = dt_util.as_utc(at)
    return (at, until) if dt_util.utcnow() < at < until else None


STAYS = ("hours", "evening", "morning")


def visit_end(kind: str, grant_until: datetime, start: datetime | None = None) -> datetime:
    """Ende des Besuchs in Ortszeit, nie nach dem Ablauf des Zugangs. ``start``: gerechnet ab der Ankunft."""
    now = start or dt_util.now()
    if kind == "hours":
        end = now + timedelta(hours=2)
    elif kind == "evening":
        end = datetime.combine(now.date(), dtime(22, 0), tzinfo=now.tzinfo)
        if end - now < timedelta(hours=2):
            end = now + timedelta(hours=2)
    else:
        end = datetime.combine(now.date() + timedelta(days=1), dtime(11, 0), tzinfo=now.tzinfo)
    return min(dt_util.as_utc(end), grant_until)


def _room_status(room: Any, hub: Any, on: bool, reason: str) -> str:
    """Zustand in einem Wort – dieselbe Rangfolge, in der man es wissen will."""
    if room.monitor:
        return "monitor"
    if room.hvac_auto:
        return "auto"
    if not room.hvac_on:
        return "off"
    if room.window_open or room.paused:
        return "window"
    if reason == REASON_SEASON:
        return "season"
    if on and str(room.hvac_action or "") == "heating":
        return "heating"
    return "lowered" if reason in LOWERED else "ok"


def _next_window(room: Any, hub: Any, eid: str) -> dict[str, Any] | None:
    """Nächste Heizzeit laut Zeitplan. ``paused``: sie gilt gerade nicht, weil niemand da ist."""
    if room.monitor or not room.hvac_on or room.hvac_auto:
        return None
    nxt = room.next_plan_window(dt_util.now())
    if nxt is None or nxt[1] is None:
        return None
    return {"at": iso(nxt[0]), "target": float(nxt[1]), "paused": hub.stage_for_room(eid) in AWAY_STAGES}


def _plan(gid: str, hub: Any) -> dict[str, Any] | None:
    if gid not in hub.visit_plans:
        return None
    at, until = hub.visit_plans[gid]
    return {"at": iso(at), "until": iso(until), "start": iso(hub.plan_start(gid))}


def payload(gid: str, grant: dict[str, Any], hub: Any) -> dict[str, Any]:
    """Alles, was die Gastseite erfährt – eine feste Liste, nie die Attribute der Entität."""
    until = hub.active_visits().get(gid)
    control = grant["mode"] == MODE_CONTROL
    show = grant.get("show") or SHOW_MEDIUM
    names = hub.insights.short_names()  # „Bad“ statt „Ferienwohnung Bad“: die Wohnung steht schon oben
    silent = guest_tasks.silent_rooms(hub)
    rooms = []
    for eid, room in hub.rooms.items():
        if not allows(grant, eid):
            continue
        on, planned, reason = room.peek_plan()
        item: dict[str, Any] = {
            "id": eid,
            "name": names.get(eid) or room.name,
            "temperature": room.room_temperature,
            "window": bool(room.window_open),
            "contact": bool(room.windows),  # ohne Kontakt weiß die Seite nicht, ob das Fenster zu ist
            "silent": silent.get(eid, []),
        }
        # Während der Gast selbst heizt, sieht er, was seine Knöpfe bewirken
        visiting = hub.visit_covers(eid, gid)
        status = _room_status(room, hub, on, reason)
        if show != SHOW_LITTLE:
            item["humidity"] = room.current_humidity
            # Passt die Temperatur zum Soll? Ohne den Sollwert selbst, den sieht nur „alles“
            temp = room.room_temperature
            item["fits"] = temp >= planned - FITS_WITHIN if on and planned is not None and temp is not None and not room.monitor else None
            item["dryer"] = room.dehumidifier.run_info()
            if room.vent.shown_state == VENT_PLEASE_OPEN and not room.window_open:
                item["air"] = room.vent.duration  # Minuten
            if item["dryer"]:
                item["dryer"]["adjust"] = control
        if show == SHOW_ALL or visiting or (show == SHOW_MEDIUM and status in ("heating", "window")):
            item["status"] = status
        # Wann ist es warm? Nur mit gelernter Aufheizzeit und nur, wo der Gast das Ziel ohnehin sieht
        if (visiting or show == SHOW_ALL) and status == "heating" and planned is not None and room.room_temperature is not None:
            missing = planned - room.room_temperature
            minutes = room.heatup.minutes_needed(missing, hub.outdoor_temp()) if missing > FITS_WITHIN else None
            if minutes and minutes <= WARM_MAX:
                item["warm_at"] = iso(dt_util.utcnow() + timedelta(minutes=minutes))
        if show == SHOW_ALL:
            item["next"] = _next_window(room, hub, eid)
        if not room.monitor and room.hvac_on and not room.hvac_auto:
            if show == SHOW_ALL:
                item["target"] = planned if on else None
            if visiting:
                low, high = room.guest_limits()
                # Hat ein Bewohner danach gestellt, gilt sein Wert – dann auch den anzeigen
                item.update(target=planned if reason == REASON_MANUAL else room.guest_target(), min=low, max=high, adjust=control)
            elif control and hub.visit_applies(eid):
                # + und − stehen gleich da. Wo der Gast die Absenkung nicht sehen darf, beginnt es bei der
                # Wunschtemperatur, und es steht kein Ziel dabei – sonst verriete es die Absenkung.
                low, high = room.guest_limits()
                start = item.get("target")
                item.update(start=max(low, min(high, room.comfort_temp if start is None else start)), min=low, max=high, adjust=True)
        rooms.append(item)
    rooms.sort(key=lambda r: str(r["name"]).casefold())
    where = {r["name"]: hints(hub.hass).get(r["id"], "") for r in rooms}
    if grant.get("tasks"):
        for item in rooms:
            if item["silent"]:
                item["hint"] = where[item["name"]]
                item["photo"] = guest_photos.tag(hub.hass, item["id"])
    ids = {r["name"]: r["id"] for r in rooms}
    return {
        "home": grant.get("title") or hub.name,
        "name": grant["name"],
        "control": control,
        "logged": bool(grant.get("log")),
        "told": guest_events.OPEN in (grant.get("push") or ()),
        "track": bool(grant.get("track")),
        "write": bool(grant.get("write")),
        "note": grant.get("note") or "",
        "history": show == SHOW_ALL,
        "plan": _plan(gid, hub),
        "here": guest_events.is_here(grant),
        "until": grant["until"],
        "visit_until": iso(until),
        "extend": control and until is not None and until < parse_dt(grant["until"]),
        "replies": guest_events.unread(grant) if grant.get("write") else [],
        "chat": [{"at": m["at"], "text": m["text"], "me": bool(m.get("me"))} for m in (grant.get("inbox") or [])[-10:]] if grant.get("write") else [],
        "visit_whole": until is not None and gid not in hub.visit_rooms,
        "outdoor": None if show == SHOW_LITTLE else hub.outdoor_temp(),
        "tasks_on": bool(grant.get("tasks")),
        "tasks": [
            {
                **task,
                "done": guest_tasks.is_done(grant, task["id"]),
                "stuck": guest_tasks.is_stuck(grant, task["id"]),
                "hint": where.get(task["room"], ""),
                "at": ids.get(task["room"], ""),
                "photo": guest_photos.tag(hub.hass, ids.get(task["room"], "")),
            }
            for task in guest_tasks.open_tasks(hub, grant.get("rooms"))
        ] if grant.get("tasks") else [],
        "fixed": guest_tasks.fixed_now(grant, hub, set(where)) if grant.get("tasks") else [],
        "checks": checked(hub.hass, grant),
        "longer": None if grant.get("refused") or parse_dt(grant["until"]) - dt_util.utcnow() > LONGER_WITHIN else "asked" if grant.get("wants") else "ask",
        "version": VERSION,  # nur mit gültigem Link: Fremde sollen die Version nicht ablesen können
        "page": hub.hass.data[DOMAIN].get(_PAGE_ID),
        "rooms": rooms,
    }


def _headers(extra: dict[str, str] | None = None) -> dict[str, str]:
    return {
        "Cache-Control": "no-store",
        "Referrer-Policy": "no-referrer",
        "X-Content-Type-Options": "nosniff",
        "X-Robots-Tag": "noindex, nofollow",
        "X-Frame-Options": "DENY",
        **(extra or {}),
    }


def _json(data: Any, status: int = 200) -> web.Response:
    return web.json_response(data, status=status, headers=_headers())


def _early(grant: dict[str, Any]) -> web.Response:
    return _json({"error": "early", "from": grant["from"]}, 403)


def _gone() -> web.Response:
    # Bewusst keine Ausnahme und kein 401: das würde in Home Assistant als Fehlanmeldung zählen
    return _json({"error": "gone"}, 404)


def _device(request: web.Request, grant: dict[str, Any]) -> dict[str, str] | None:
    return guest_devices.describe(grant, request.headers.get(guest_devices.HEADER), request.headers.get("User-Agent", ""))


class GuestPageView(HomeAssistantView):
    """Die leere Seite. Sie enthält keine Daten und braucht deshalb keinen Nachweis."""

    url = PAGE_URL
    name = "api:raumklima:guest"
    requires_auth = False

    async def get(self, request: web.Request) -> web.Response:
        nonce = secrets.token_urlsafe(16)
        html = request.app["hass"].data[DOMAIN][_PAGE].replace("__NONCE__", nonce)
        csp = (
            f"default-src 'none'; script-src 'nonce-{nonce}'; style-src 'nonce-{nonce}'; "
            "connect-src 'self'; img-src 'self' blob:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
        )
        return web.Response(text=html, content_type="text/html", headers=_headers({"Content-Security-Policy": csp}))


class GuestIconView(HomeAssistantView):
    """Symbol für den Startbildschirm."""

    url = f"{PAGE_URL}/icon.png"
    name = "api:raumklima:guest:icon"
    requires_auth = False

    async def get(self, request: web.Request) -> web.Response:
        return web.Response(body=request.app["hass"].data[DOMAIN][_ICON], content_type="image/png", headers=_headers({"Cache-Control": "public, max-age=86400"}))


class GuestDataView(HomeAssistantView):
    """Räume der freigegebenen Wohnung lesen."""

    url = f"{PAGE_URL}/data"
    name = "api:raumklima:guest:data"
    requires_auth = False

    async def get(self, request: web.Request) -> web.Response:
        if (shown := _preview(request.app["hass"], request.headers.get(HEADER))) is not None:
            return _json({**payload(*shown), "preview": True, "track": False})
        access = _resolve(request.app["hass"], request.headers.get(HEADER))
        if access is None:
            return _gone()
        if early(access[1]):
            return _early(access[1])
        gid, grant, hub = access
        device = _device(request, grant)
        logged = await _note(request.app["hass"], gid, grant, hub, guest_events.OPEN, device=device)
        changed, new = guest_devices.record(gid, grant, request.headers.get(guest_devices.HEADER), request.headers.get("User-Agent", ""))
        if changed and not logged:
            guest_events.opened_with(grant, device)
        if new is not None:
            guest_events.new_device(gid, grant, hub, guest_devices.label(new))
        if changed:
            await _save(request.app["hass"])
        return _json(payload(*access))


class GuestPhotoView(HomeAssistantView):
    """Foto zu einem ausgefallenen Gerät."""

    url = f"{PAGE_URL}/photo/{{room}}"
    name = "api:raumklima:guest:photo"
    requires_auth = False

    async def get(self, request: web.Request, room: str) -> web.Response:
        hass, token = request.app["hass"], request.headers.get(HEADER)
        access = _preview(hass, token) or _resolve(hass, token)
        if access is None:
            return _gone()
        _gid, grant, hub = access
        data = payload(*access) if grant.get("tasks") and not (early(grant) and _preview(hass, token) is None) else {"rooms": [], "tasks": []}
        item = next((r for r in data["rooms"] if r["id"] == room), None)
        if item is None or not guest_photos.needed(item, data["tasks"]) or (raw := guest_photos.image(hass, room)) is None:
            return _gone()
        return web.Response(body=raw, content_type="image/jpeg", headers=_headers())


class GuestHistoryView(HomeAssistantView):
    """Temperaturen der letzten 24 Stunden, nur in der Stufe „alles“."""

    url = f"{PAGE_URL}/history"
    name = "api:raumklima:guest:history"
    requires_auth = False

    async def get(self, request: web.Request) -> web.Response:
        access = _resolve(request.app["hass"], request.headers.get(HEADER))
        if access is None:
            return _gone()
        _gid, grant, hub = access
        if early(grant):
            return _early(grant)
        if grant.get("show") != SHOW_ALL:
            return _json({"error": "view_only"}, 403)
        return _json({"rooms": guest_history.curves(hub, lambda eid: allows(grant, eid), dt_util.utcnow())})


def _what(task: dict[str, Any]) -> str:
    return {
        guest_tasks.BATTERY: tr("Batterie {name}", name=task["device"]),
        guest_tasks.SENSOR: tr("Temperaturfühler"),
        guest_tasks.TRV: tr("Thermostat"),
        guest_tasks.WINDOW_SENSOR: tr("Fensterkontakt"),
        guest_tasks.WINDOW_OPEN: tr("Fenster offen"),
    }[task["type"]]


class GuestActionView(HomeAssistantView):
    """„Ich bin da“, „Ich gehe“ und Temperatur je Raum."""

    url = f"{PAGE_URL}/action"
    name = "api:raumklima:guest:action"
    requires_auth = False

    async def post(self, request: web.Request) -> web.Response:
        if _preview(request.app["hass"], request.headers.get(HEADER)) is not None:
            return _json({"error": "preview"}, 403)
        access = _resolve(request.app["hass"], request.headers.get(HEADER))
        if access is None:
            return _gone()
        gid = access[0]
        raw = b""
        try:
            async with asyncio.timeout(READ_TIMEOUT):
                while chunk := await request.content.read(MAX_BODY + 1):
                    raw += chunk
                    if len(raw) > MAX_BODY:
                        return _json({"error": "invalid"}, 400)
        except TimeoutError:
            return _json({"error": "invalid"}, 408)
        # Nach dem Warten auf den Inhalt noch einmal prüfen: der Zugang kann inzwischen gesperrt sein
        access = _resolve(request.app["hass"], request.headers.get(HEADER))
        if access is None or access[0] != gid:
            return _gone()
        _gid, grant, hub = access
        if early(grant):
            return _early(grant)
        try:
            body = json.loads(raw)
        except (ValueError, RecursionError):
            body = None
        if not isinstance(body, dict):
            return _json({"error": "invalid"}, 400)
        if not _allowed(gid):
            return _json({"error": "slow_down"}, 429)
        action = body.get("action")
        if action == "done":
            return await self._done(request.app["hass"], gid, grant, hub, body.get("task"))
        if action == "stuck":
            return await self._stuck(request.app["hass"], gid, grant, hub, body.get("task"), body.get("text"))
        if action == "check":
            item, on = body.get("item"), body.get("on")
            if not isinstance(on, bool) or item not in [x["text"] for x in checked(request.app["hass"], grant)]:
                return _json({"error": "invalid"}, 400)
            known = {x["text"]: (grant.get("checked") or {}).get(x["text"]) for x in checked(request.app["hass"], grant) if x["done"]}
            known.pop(item, None)
            grant["checked"] = {**known, **({item: iso(dt_util.utcnow())} if on else {})}
            await _save(request.app["hass"])
            return _json(payload(gid, grant, hub))
        if action == "longer":
            return await self._longer(request.app["hass"], gid, grant, hub)
        if action == "read":
            if guest_events.mark_read(grant):
                await _save(request.app["hass"])
            return _json(payload(gid, grant, hub))
        if action == "message":
            if not grant.get("write"):
                return _json({"error": "view_only"}, 403)
            result = guest_events.write(gid, grant, hub, body.get("text"))
            if result != "ok":
                return _json({"error": result}, 429 if result == "slow" else 400)
            await _save(request.app["hass"])
            return _json(payload(gid, grant, hub))
        if grant["mode"] != MODE_CONTROL:
            return _json({"error": "view_only"}, 403)
        if action == "arrive" and body.get("for") in STAYS:
            hub.start_visit(gid, visit_end(body["for"], parse_dt(grant["until"])))
            await _note(request.app["hass"], gid, grant, hub, "heat", device=_device(request, grant))
        elif action == "here":
            if not guest_events.is_here(grant):
                guest_events.arrive_cold(grant, hub)
                await _note(request.app["hass"], gid, grant, hub, guest_events.HERE, device=_device(request, grant))
                await _save(request.app["hass"])
        elif action == "plan":
            times = plan_times(body.get("day"), body.get("time"), body.get("for"), parse_dt(grant["until"]))
            if times is None:
                return _json({"error": "invalid"}, 400)
            hub.plan_visit(gid, *times)
            hub.run_plans()  # vielleicht muss es schon jetzt losgehen
        elif action == "unplan":
            hub.cancel_plan(gid)
        elif action == "leave":
            hub.mark_left(gid)
            if gid not in hub.active_visits():
                return _json(payload(gid, grant, hub))
            summary = _summary(gid, grant, hub)
            hub.end_visit(gid)
            await _note(request.app["hass"], gid, grant, hub, "stop", summary, device=_device(request, grant))
        elif action == "extend":
            current = hub.active_visits().get(gid)
            if current is not None:
                hub.extend_visit(gid, min(current + timedelta(hours=2), parse_dt(grant["until"])))
                await _note(request.app["hass"], gid, grant, hub, "heat", device=_device(request, grant))
        elif action == "dryer":
            room = hub.rooms.get(body["room"]) if isinstance(body.get("room"), str) else None
            on = body.get("on")
            # Wer den Entfeuchter nicht sieht („wenig“), schaltet ihn auch nicht
            if room is None or not allows(grant, body["room"]) or not isinstance(on, bool) or not room.dehumidifier.available or grant.get("show") == SHOW_LITTLE:
                return _json({"error": "invalid"}, 400)
            if not room.dehumidifier.switch_by_hand(on):
                return _json({"error": "wait"}, 409)
            await _note(request.app["hass"], gid, grant, hub, "dry_on" if on else "dry_off", device=_device(request, grant))
        elif action == "temperature":
            value, eid = body.get("value"), body.get("room")
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not isinstance(eid, str):
                return _json({"error": "invalid"}, 400)
            room = hub.rooms.get(eid)
            if room is None or not allows(grant, eid) or room.monitor or not room.hvac_on or room.hvac_auto or not hub.visit_applies(eid):
                return _json({"error": "invalid"}, 400)
            low, high = room.guest_limits()
            if not low <= value <= high:  # fängt auch NaN ab
                return _json({"error": "invalid"}, 400)
            if hub.visit_room(gid, eid, round(float(value) * 2) / 2, visit_end("hours", parse_dt(grant["until"]))):
                await _note(request.app["hass"], gid, grant, hub, "heat", device=_device(request, grant))
        else:
            return _json({"error": "invalid"}, 400)
        return _json(payload(gid, grant, hub))

    async def _longer(self, hass: HomeAssistant, gid: str, grant: dict[str, Any], hub: Any) -> web.Response:
        """Gast bittet um Verlängerung: aufs Handy und in die Mitteilungen von Home Assistant."""
        if payload(gid, grant, hub)["longer"] == "ask":
            grant["wants"] = iso(dt_util.utcnow())
            await _save(hass)
            last = dt_util.as_local(parse_dt(grant["until"]) - timedelta(seconds=1)).strftime("%d.%m.")
            text = tr("{name} möchte den Gast-Link länger nutzen. Er gilt bis {t}.", name=grant["name"], t=last)
            guest_events.send(hub, grant, text, {
                "tag": _notice_id(gid),
                "actions": [
                    {"action": f"RAUMKLIMA_GUEST_{gid}_{days}", "title": title}
                    for days, title in ((7, tr("+ 7 Tage")), (30, tr("+ 30 Tage")), (0, tr("Nein")))
                ],
            })
            persistent_notification.async_create(
                hass,
                f"{text}\n\n{tr('Antworten: Raumklima → Einstellungen → Personen & Anwesenheit → Gastzugang.')}",
                tr("🔑 Gastzugang {home}", home=hub.name),
                _notice_id(gid),
            )
        return _json(payload(gid, grant, hub))

    async def _stuck(self, hass: HomeAssistant, gid: str, grant: dict[str, Any], hub: Any, tid: Any, raw: Any) -> web.Response:
        """Gast kann eine Störung gerade nicht beheben: den Bewohnern sagen, warum."""
        if not grant.get("tasks"):
            return _json({"error": "view_only"}, 403)
        task = next((t for t in guest_tasks.open_tasks(hub, grant.get("rooms")) if t["id"] == tid), None)
        if task is None:
            return _json(payload(gid, grant, hub))  # inzwischen behoben
        if not guest_events.may_write(gid):
            return _json({"error": "slow"}, 429)
        text = guest_events.clean(raw)
        guest_tasks.mark_stuck(grant, task, text)
        await _save(hass)
        hub.notify(
            KIND_HEALTH,
            tr("🔧 {room}: geht gerade nicht", room=task["room"]),
            f"{_what(task)}: {text}" if text else tr("{what}: Der Gast kann es gerade nicht erledigen.", what=_what(task)),
            speak=False,
            private=True,
            to=grant.get("to"),
        )
        return _json(payload(gid, grant, hub))

    async def _done(self, hass: HomeAssistant, gid: str, grant: dict[str, Any], hub: Any, tid: Any) -> web.Response:
        """Gast meldet eine Störung als erledigt: merken und den Bewohnern sagen."""
        if not grant.get("tasks"):
            return _json({"error": "view_only"}, 403)
        task = next((t for t in guest_tasks.open_tasks(hub, grant.get("rooms")) if t["id"] == tid), None)
        if task is None:
            return _json(payload(gid, grant, hub))  # inzwischen behoben
        if not guest_tasks.is_done(grant, task["id"]):
            guest_tasks.mark_done(grant, task)
            await _save(hass)
            what = _what(task)
            hub.notify(
                KIND_HEALTH,
                tr("🔧 {room}: vom Gast erledigt", room=task["room"]),
                tr("{what} – über den Gast-Link gemeldet. Ob es geholfen hat, zeigt Raumklima unter Gastzugang.", what=what),
                speak=False,
                to=grant.get("to"),
            )
        return _json(payload(gid, grant, hub))


VIEWS = (GuestPageView, GuestIconView, GuestDataView, GuestPhotoView, GuestHistoryView, GuestActionView)
