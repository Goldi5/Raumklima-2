"""Karten-Schnittstelle: Gastzugänge anlegen, neu ausgeben und sperren (nur Administratoren)."""

from __future__ import annotations

from datetime import date, datetime, time as dtime, timedelta
from typing import Any

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
import voluptuous as vol

from . import guest, guest_photos
from .const import DOMAIN
from .msg import tr
from .ws_common import _hub_or_error

# Mindestens ein Raum; None = alle. Eine leere Liste wäre mehrdeutig.
ROOMS = vol.Any(None, vol.All([str], vol.Length(min=1, max=100)))


def _rooms_known(hub: Any, rooms: list[str] | None) -> bool:
    return rooms is None or all(eid in hub.rooms for eid in rooms)


PUSH = vol.All([vol.In(guest.guest_events.PUSH_KINDS)], vol.Length(max=10))
# Empfänger der Meldungen; None = alle, die Gesundheits-Meldungen bekommen
TO = vol.Any(None, vol.All([vol.All(str, vol.Match(r"^notify\.[a-z0-9_]+$"))], vol.Length(min=1, max=30)))
NOTE = vol.All(str, vol.Length(max=guest.NOTE_MAX))


def _start_of(day: str | None) -> datetime | None:
    """Erster Tag → Beginn dieses Tages in Ortszeit; heute oder früher heißt „sofort“."""
    if not day or (parsed := date.fromisoformat(day)) <= dt_util.now().date():
        return None
    return dt_util.as_utc(datetime.combine(parsed, dtime(0, 0), tzinfo=dt_util.now().tzinfo))


def _end_of(day: str) -> datetime | None:
    """Letzter Tag → Ende dieses Tages in Ortszeit."""
    try:
        parsed = date.fromisoformat(day)
    except ValueError:
        return None
    return dt_util.as_utc(datetime.combine(parsed + timedelta(days=1), dtime(0, 0), tzinfo=dt_util.now().tzinfo))


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/guest/list", vol.Optional("home"): vol.Any(None, str)})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_guest_list(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    hub = _hub_or_error(hass, connection, msg)
    if hub is None:
        return
    await guest.async_prune(hass)
    connection.send_result(
        msg["id"],
        {"guests": guest.list_grants(hass, hub.entry.entry_id), "max_days": guest.MAX_DAYS, "address": guest.address(hass), "rooms": guest.room_choices(hub), "checks": guest.checklist(hass, hub.entry.entry_id), "recipients": hub.recipient_choices()},
    )


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/guest/address",
        vol.Optional("home"): vol.Any(None, str),
        vol.Required("url"): vol.Any(None, str),
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_guest_address(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Eigene Adresse für die Links (gilt für alle Wohnungen, es ist dasselbe Home Assistant)."""
    try:
        await guest.async_set_base(hass, msg["url"])
    except ValueError:
        connection.send_error(msg["id"], "invalid", tr("Bitte eine Adresse wie https://zuhause.example.org eintragen, ohne Pfad"))
        return
    connection.send_result(msg["id"], {"address": guest.address(hass)})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/guest/hint",
        vol.Optional("home"): vol.Any(None, str),
        vol.Required("room"): str,
        vol.Required("text"): vol.All(str, vol.Length(max=guest.HINT_MAX)),
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_guest_hint(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Beschreiben, wo die Geräte eines Raums liegen (gilt für alle Gäste der Wohnung)."""
    hub = _hub_or_error(hass, connection, msg)
    if hub is None:
        return
    if msg["room"] not in hub.rooms:
        connection.send_error(msg["id"], "invalid", tr("Raum nicht gefunden"))
        return
    await guest.async_set_hint(hass, msg["room"], msg["text"])
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/guest/checklist",
        vol.Optional("home"): vol.Any(None, str),
        vol.Required("items"): vol.All([vol.All(str, vol.Length(max=300))], vol.Length(max=50)),
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_guest_checklist(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Abreise-Checkliste der Wohnung (gilt für Gäste, bei denen sie eingeschaltet ist)."""
    hub = _hub_or_error(hass, connection, msg)
    if hub is None:
        return
    await guest.async_set_checklist(hass, hub.entry.entry_id, msg["items"])
    connection.send_result(msg["id"], {"checks": guest.checklist(hass, hub.entry.entry_id)})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/guest/photo",
        vol.Optional("home"): vol.Any(None, str),
        vol.Required("room"): str,
        vol.Required("data"): vol.All(str, vol.Length(max=guest_photos.MAX_UPLOAD)),
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_guest_photo(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Foto zu den Geräten eines Raums hinterlegen, leer = entfernen."""
    hub = _hub_or_error(hass, connection, msg)
    if hub is None:
        return
    if msg["room"] not in hub.rooms:
        connection.send_error(msg["id"], "invalid", tr("Raum nicht gefunden"))
        return
    try:
        await guest_photos.async_set(hass, msg["room"], msg["data"])
    except ValueError:
        connection.send_error(msg["id"], "invalid", tr("Das ist kein Bild, das Raumklima lesen kann"))
        return
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/guest/preview", vol.Optional("home"): vol.Any(None, str), vol.Required("guest"): str}
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_guest_preview(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Die Seite so zeigen, wie der Gast sie sieht."""
    hub = _hub_or_error(hass, connection, msg)
    if hub is None:
        return
    token = guest.preview_token(hass, hub.entry.entry_id, msg["guest"])
    if token is None:
        connection.send_error(msg["id"], "not_found", tr("Gastzugang nicht gefunden"))
        return
    connection.send_result(msg["id"], {"path": f"{guest.PAGE_URL}#{token}"})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/guest/reply",
        vol.Optional("home"): vol.Any(None, str),
        vol.Required("guest"): str,
        vol.Required("text"): vol.All(str, vol.Length(min=1, max=guest.guest_events.TEXT_MAX)),
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_guest_reply(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Dem Gast antworten; er liest es auf seiner Seite."""
    hub = _hub_or_error(hass, connection, msg)
    if hub is None:
        return
    if not await guest.async_reply(hass, hub.entry.entry_id, msg["guest"], msg["text"]):
        connection.send_error(msg["id"], "not_found", tr("Gastzugang nicht gefunden"))
        return
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/guest/create",
        vol.Optional("home"): vol.Any(None, str),
        vol.Required("name"): vol.All(str, vol.Strip, vol.Length(min=1, max=40)),
        vol.Optional("title", default=""): vol.All(str, vol.Strip, vol.Length(max=40)),
        vol.Required("mode"): vol.In(guest.MODES),
        vol.Optional("tasks", default=False): bool,
        vol.Optional("show", default=guest.SHOW_MEDIUM): vol.In(guest.SHOWS),
        vol.Optional("log", default=False): bool,
        vol.Optional("rooms", default=None): ROOMS,
        vol.Optional("from", default=None): vol.Any(None, str),
        vol.Optional("note", default=""): NOTE,
        vol.Optional("push", default=list): PUSH,
        vol.Optional("write", default=False): bool,
        vol.Optional("track", default=False): bool,
        vol.Optional("check", default=False): bool,
        vol.Optional("to", default=None): TO,
        vol.Required("until"): str,
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_guest_create(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    hub = _hub_or_error(hass, connection, msg)
    if hub is None:
        return
    if not _rooms_known(hub, msg["rooms"]):
        connection.send_error(msg["id"], "invalid", tr("Raum nicht gefunden"))
        return
    await guest.async_prune(hass)
    until = _end_of(msg["until"])
    try:
        if until is None:
            raise ValueError("until")
        gid, token = await guest.async_create(
            hass, hub.entry.entry_id, msg["name"], msg["mode"], until, msg["title"], msg["tasks"], msg["show"], msg["log"], msg["rooms"],
            _start_of(msg["from"]), msg["note"], msg["push"], msg["write"], msg["track"], msg["check"], msg["to"],
        )
    except ValueError as err:
        text = (
            tr("Höchstens {n} Gastzugänge je Wohnung", n=guest.MAX_GRANTS)
            if str(err) == "count"
            else tr("Das Ende muss in den nächsten {n} Tagen liegen", n=guest.MAX_DAYS)
        )
        connection.send_error(msg["id"], "invalid", text)
        return
    connection.send_result(msg["id"], {"id": gid, **guest.link_for(hass, token)})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/guest/update",
        vol.Optional("home"): vol.Any(None, str),
        vol.Required("guest"): str,
        vol.Optional("mode"): vol.In(guest.MODES),
        vol.Optional("tasks"): bool,
        vol.Optional("show"): vol.In(guest.SHOWS),
        vol.Optional("log"): bool,
        vol.Optional("blocked"): bool,
        vol.Optional("rooms"): ROOMS,
        vol.Optional("until"): str,
        vol.Optional("from"): vol.Any(None, str),
        vol.Optional("note"): NOTE,
        vol.Optional("push"): PUSH,
        vol.Optional("write"): bool,
        vol.Optional("track"): bool,
        vol.Optional("check"): bool,
        vol.Optional("to"): TO,
        vol.Optional("longer"): vol.Equal(False),
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_guest_update(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Rechte ändern, ohne einen neuen Link zu verschicken."""
    hub = _hub_or_error(hass, connection, msg)
    if hub is None:
        return
    changes = {k: msg[k] for k in ("mode", "tasks", "show", "log", "blocked", "rooms", "note", "push", "write", "track", "check", "longer", "to") if k in msg}
    try:
        if "until" in msg:
            changes["until"] = _end_of(msg["until"])
            if changes["until"] is None or changes["until"] <= dt_util.utcnow():
                raise ValueError
        if "from" in msg:
            changes["start"] = _start_of(msg["from"])
        if not _rooms_known(hub, msg.get("rooms")):
            connection.send_error(msg["id"], "invalid", tr("Raum nicht gefunden"))
            return
        home = hub.entry.entry_id
        ids = [g["id"] for g in guest.list_grants(hass, home)] if msg["guest"] == "all" else [msg["guest"]]
        found = all([await guest.async_update(hass, home, gid, **changes) for gid in ids])
    except ValueError:
        connection.send_error(msg["id"], "invalid", tr("Das Ende muss in den nächsten {n} Tagen liegen", n=guest.MAX_DAYS))
        return
    if not found:
        connection.send_error(msg["id"], "not_found", tr("Gastzugang nicht gefunden"))
        return
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/guest/renew", vol.Optional("home"): vol.Any(None, str), vol.Required("guest"): str}
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_guest_renew(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    hub = _hub_or_error(hass, connection, msg)
    if hub is None:
        return
    token = await guest.async_renew(hass, hub.entry.entry_id, msg["guest"])
    if token is None:
        connection.send_error(msg["id"], "not_found", tr("Gastzugang nicht gefunden"))
        return
    connection.send_result(msg["id"], {"id": msg["guest"], **guest.link_for(hass, token)})


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/guest/link", vol.Optional("home"): vol.Any(None, str), vol.Required("guest"): str}
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_guest_link(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Bestehenden Link noch einmal zeigen, ohne ihn zu ändern."""
    hub = _hub_or_error(hass, connection, msg)
    if hub is None:
        return
    token = guest.key_of(hass, hub.entry.entry_id, msg["guest"])
    if token is None:
        connection.send_error(msg["id"], "not_found", tr("Gastzugang nicht gefunden"))
        return
    connection.send_result(msg["id"], {"id": msg["guest"], **guest.link_for(hass, token)})


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/guest/delete", vol.Optional("home"): vol.Any(None, str), vol.Required("guest"): str}
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_guest_delete(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    hub = _hub_or_error(hass, connection, msg)
    if hub is None:
        return
    home = hub.entry.entry_id
    ids = [g["id"] for g in guest.list_grants(hass, home)] if msg["guest"] == "all" else [msg["guest"]]
    for gid in ids:
        await guest.async_delete(hass, home, gid)
    connection.send_result(msg["id"], {"ok": True})
