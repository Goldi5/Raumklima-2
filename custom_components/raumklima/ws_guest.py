"""Karten-Schnittstelle: Gastzugänge anlegen, neu ausgeben und sperren (nur Administratoren)."""

from __future__ import annotations

from datetime import date, datetime, time as dtime, timedelta
from typing import Any

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
import voluptuous as vol

from . import guest
from .const import DOMAIN
from .msg import tr
from .ws_common import _hub_or_error

# Mindestens ein Raum; None = alle. Eine leere Liste wäre mehrdeutig.
ROOMS = vol.Any(None, vol.All([str], vol.Length(min=1, max=100)))


def _rooms_known(hub: Any, rooms: list[str] | None) -> bool:
    return rooms is None or all(eid in hub.rooms for eid in rooms)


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
        {"guests": guest.list_grants(hass, hub.entry.entry_id), "max_days": guest.MAX_DAYS, "address": guest.address(hass), "rooms": guest.room_choices(hub)},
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
        vol.Required("type"): f"{DOMAIN}/guest/create",
        vol.Optional("home"): vol.Any(None, str),
        vol.Required("name"): vol.All(str, vol.Strip, vol.Length(min=1, max=40)),
        vol.Optional("title", default=""): vol.All(str, vol.Strip, vol.Length(max=40)),
        vol.Required("mode"): vol.In(guest.MODES),
        vol.Optional("tasks", default=False): bool,
        vol.Optional("show", default=guest.SHOW_MEDIUM): vol.In(guest.SHOWS),
        vol.Optional("log", default=False): bool,
        vol.Optional("rooms", default=None): ROOMS,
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
        gid, token = await guest.async_create(hass, hub.entry.entry_id, msg["name"], msg["mode"], until, msg["title"], msg["tasks"], msg["show"], msg["log"], msg["rooms"])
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
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_guest_update(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Rechte ändern, ohne einen neuen Link zu verschicken."""
    hub = _hub_or_error(hass, connection, msg)
    if hub is None:
        return
    changes = {k: msg[k] for k in ("mode", "tasks", "show", "log", "blocked", "rooms") if k in msg}
    if not _rooms_known(hub, msg.get("rooms")):
        connection.send_error(msg["id"], "invalid", tr("Raum nicht gefunden"))
        return
    home = hub.entry.entry_id
    ids = [g["id"] for g in guest.list_grants(hass, home)] if msg["guest"] == "all" else [msg["guest"]]
    if not all([await guest.async_update(hass, home, gid, **changes) for gid in ids]):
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
