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
es auch auf der Gastseite. Gespeichert wird allein der Zeitpunkt, keine Adresse und kein Gerät. Das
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
import secrets
import time
from typing import Any

from aiohttp import web
from homeassistant.components.http import HomeAssistantView
from homeassistant.core import HomeAssistant
from homeassistant.helpers.network import NoURLAvailableError, get_url
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util
from yarl import URL

from . import guest_tasks
from .const import DOMAIN, KIND_HEALTH
from .msg import tr
from .planning import AWAY_STAGES
from .room_const import REASON_EMPTY, REASON_MANUAL, REASON_SCHEDULE_FALLBACK, REASON_SEASON, REASON_SLEEP
from .shared import iso, parse_dt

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
MAX_BODY = 512
READ_TIMEOUT = 10
# Bremse je Zugang: jede Änderung ist ein Funkbefehl an ein Batterie-Thermostat
RATE_COUNT = 30
RATE_WINDOW = 300.0
# Zugriffe: die Seite fragt alle 30 s nach – erst nach dieser Pause zählt es als neues Öffnen
LOG_GAP = 900.0
LOG_MAX = 50
LOG_DAYS = 30

_KEY = "guest_grants"
_STORE = "guest_store"
_PAGE = "guest_page"
_BASE = "guest_base"
# Gründe, aus denen ein Raum bewusst kühler ist
LOWERED = frozenset({*AWAY_STAGES, REASON_SLEEP, REASON_SCHEDULE_FALLBACK, REASON_EMPTY})
_RATE: dict[str, deque[float]] = {}


_SEEN: dict[str, float] = {}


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
    page = Path(__file__).parent / "www" / "guest.html"
    data[_PAGE] = await hass.async_add_executor_job(page.read_text, "utf-8")


async def _save(hass: HomeAssistant) -> None:
    store: Store | None = hass.data[DOMAIN].get(_STORE)
    if store is not None:
        await store.async_save({"grants": _grants(hass), "base": hass.data[DOMAIN].get(_BASE)})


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
    return sorted(({"id": eid, "name": names.get(eid) or r.name} for eid, r in hub.rooms.items()), key=lambda x: x["name"].casefold())


async def async_create(
    hass: HomeAssistant, home: str, name: str, mode: str, until: datetime, title: str = "", tasks: bool = False,
    show: str = SHOW_MEDIUM, log: bool = False, rooms: list[str] | None = None,
) -> tuple[str, str]:
    """Zugang anlegen. Liefert (Kennung, Schlüssel)."""
    if mode not in MODES or show not in SHOWS:
        raise ValueError("mode")
    now = dt_util.utcnow()
    if until <= now or until > now + timedelta(days=MAX_DAYS + 1):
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
        "until": iso(until),
        "hash": _hash(token),
        "key": token,
        "created": iso(now),
    }
    await _save(hass)
    return gid, token


async def async_renew(hass: HomeAssistant, home: str, gid: str) -> str | None:
    """Neuen Schlüssel ausgeben – der alte Link gilt ab sofort nicht mehr."""
    grant = _grants(hass).get(gid)
    if grant is None or grant["home"] != home or _expired(grant):
        return None
    token = secrets.token_urlsafe(TOKEN_BYTES)
    grant["hash"] = _hash(token)
    grant["key"] = token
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
    rooms: list[str] | None | object = _KEEP,
) -> bool:
    """Rechte eines schon verschickten Links ändern – der Link selbst bleibt gleich."""
    grant = _grants(hass).get(gid)
    if grant is None or grant["home"] != home or _expired(grant) or mode not in (None, *MODES) or show not in (None, *SHOWS):
        return False
    if mode is not None:
        grant["mode"] = mode
        if mode == MODE_VIEW and (hub := _hub(hass, home)) is not None:
            hub.end_visit(gid)  # nicht weiterheizen, was der Gast nicht mehr beenden darf
    if tasks is not None:
        grant["tasks"] = tasks
    if show is not None:
        grant["show"] = show
    if rooms is not _KEEP:
        grant["rooms"] = rooms  # gilt sofort, auch für einen laufenden Besuch
        if (hub := _hub(hass, home)) is not None:
            hub.visits_recheck()
    if blocked is not None:
        grant["blocked"] = blocked
        if blocked and (hub := _hub(hass, home)) is not None:
            hub.end_visit(gid)
    if log is not None:
        grant["log"] = log
        if not log:
            grant.pop("seen", None)  # ausgeschaltet heißt auch: Bisheriges weg
            _SEEN.pop(gid, None)
    await _save(hass)
    return True


async def async_delete(hass: HomeAssistant, home: str, gid: str) -> bool:
    """Zugang endgültig löschen; ein laufender Besuch endet."""
    grant = _grants(hass).get(gid)
    if grant is None or grant["home"] != home:
        return False
    _grants(hass).pop(gid)
    _RATE.pop(gid, None)
    _SEEN.pop(gid, None)
    if (hub := _hub(hass, home)) is not None:
        hub.end_visit(gid)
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
            "visit_until": iso(visits.get(gid)),
            "show": g.get("show") or SHOW_MEDIUM,
            "blocked": bool(g.get("blocked")),
            "rooms": g.get("rooms"),
            "shown": bool(g.get("key")),  # Link lässt sich noch einmal anzeigen
            "created": g.get("created"),
            "tasks": bool(g.get("tasks")),
            "log": bool(g.get("log")),
            "seen": list(reversed(g.get("seen") or [])),
            "done": guest_tasks.done_list(g, hub),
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


async def _note(hass: HomeAssistant, gid: str, grant: dict[str, Any], what: str) -> None:
    """Zugriff festhalten – nur wenn eingeschaltet, nur Zeitpunkt und Art."""
    if not grant.get("log"):
        return
    now = time.monotonic()
    last, _SEEN[gid] = _SEEN.get(gid), now
    if what == "open" and last is not None and now - last < LOG_GAP:
        return
    oldest = (dt_util.utcnow() - timedelta(days=LOG_DAYS)).isoformat()
    kept = [x for x in grant.get("seen") or [] if str(x.get("at")) >= oldest]
    grant["seen"] = [*kept, {"at": dt_util.utcnow().isoformat(), "what": what}][-LOG_MAX:]
    await _save(hass)


def visit_end(kind: str, grant_until: datetime) -> datetime:
    """Ende des Besuchs in Ortszeit, nie nach dem Ablauf des Zugangs."""
    now = dt_util.now()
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
            if item["dryer"]:
                item["dryer"]["adjust"] = control
        if show == SHOW_ALL or visiting or (show == SHOW_MEDIUM and status in ("heating", "window")):
            item["status"] = status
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
    return {
        "home": grant.get("title") or hub.name,
        "name": grant["name"],
        "control": control,
        "logged": bool(grant.get("log")),
        "until": grant["until"],
        "visit_until": iso(until),
        "visit_whole": until is not None and gid not in hub.visit_rooms,
        "outdoor": None if show == SHOW_LITTLE else hub.outdoor_temp(),
        "tasks_on": bool(grant.get("tasks")),
        "tasks": [
            {**task, "done": guest_tasks.is_done(grant, task["id"])} for task in guest_tasks.open_tasks(hub, grant.get("rooms"))
        ] if grant.get("tasks") else [],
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


def _gone() -> web.Response:
    # Bewusst keine Ausnahme und kein 401: das würde in Home Assistant als Fehlanmeldung zählen
    return _json({"error": "gone"}, 404)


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
            "connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
        )
        return web.Response(text=html, content_type="text/html", headers=_headers({"Content-Security-Policy": csp}))


class GuestDataView(HomeAssistantView):
    """Räume der freigegebenen Wohnung lesen."""

    url = f"{PAGE_URL}/data"
    name = "api:raumklima:guest:data"
    requires_auth = False

    async def get(self, request: web.Request) -> web.Response:
        access = _resolve(request.app["hass"], request.headers.get(HEADER))
        if access is None:
            return _gone()
        await _note(request.app["hass"], access[0], access[1], "open")
        return _json(payload(*access))


class GuestActionView(HomeAssistantView):
    """„Ich bin da“, „Ich gehe“ und Temperatur je Raum."""

    url = f"{PAGE_URL}/action"
    name = "api:raumklima:guest:action"
    requires_auth = False

    async def post(self, request: web.Request) -> web.Response:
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
        if grant["mode"] != MODE_CONTROL:
            return _json({"error": "view_only"}, 403)
        if action == "arrive" and body.get("for") in ("hours", "evening", "morning"):
            hub.start_visit(gid, visit_end(body["for"], parse_dt(grant["until"])))
            await _note(request.app["hass"], gid, grant, "heat")
        elif action == "leave":
            hub.end_visit(gid)
            await _note(request.app["hass"], gid, grant, "stop")
        elif action == "dryer":
            room = hub.rooms.get(body["room"]) if isinstance(body.get("room"), str) else None
            on = body.get("on")
            # Wer den Entfeuchter nicht sieht („wenig“), schaltet ihn auch nicht
            if room is None or not allows(grant, body["room"]) or not isinstance(on, bool) or not room.dehumidifier.available or grant.get("show") == SHOW_LITTLE:
                return _json({"error": "invalid"}, 400)
            if not room.dehumidifier.switch_by_hand(on):
                return _json({"error": "wait"}, 409)
            await _note(request.app["hass"], gid, grant, "dry_on" if on else "dry_off")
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
                await _note(request.app["hass"], gid, grant, "heat")
        else:
            return _json({"error": "invalid"}, 400)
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
            what = {
                guest_tasks.BATTERY: tr("Batterie {name}", name=task["device"]),
                guest_tasks.SENSOR: tr("Temperaturfühler"),
                guest_tasks.TRV: tr("Thermostat"),
                guest_tasks.WINDOW_SENSOR: tr("Fensterkontakt"),
                guest_tasks.WINDOW_OPEN: tr("Fenster offen"),
            }[task["type"]]
            hub.notify(
                KIND_HEALTH,
                tr("🔧 {room}: vom Gast erledigt", room=task["room"]),
                tr("{what} – über den Gast-Link gemeldet. Ob es geholfen hat, zeigt Raumklima unter Gastzugang.", what=what),
                speak=False,
            )
        return _json(payload(gid, grant, hub))


VIEWS = (GuestPageView, GuestDataView, GuestActionView)
