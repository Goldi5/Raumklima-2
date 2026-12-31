"""Alle Batterien aller Wohnungen auf einen Blick – mit Typ, damit daraus eine Einkaufsliste wird.

Home Assistant kennt den Batterietyp nicht, deshalb trägt ihn der Bewohner einmal je Gerät ein.
Auffällig ist ein Gerät, wenn die Batterie schwach oder bald leer ist, wenn es schweigt oder wenn es
immer wieder ausfällt (siehe ``dropouts``).
"""

from __future__ import annotations

from typing import Any

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.storage import Store
import voluptuous as vol

from .const import DOMAIN
from .guest_events import clean
from .health import BATTERY_WARN
from .logic import is_valid, to_float
from .msg import tr

_TYPES = "battery_types"
_STORE = "battery_store"
TYPE_MAX = 40
SOON_DAYS = 30


async def async_setup(hass: HomeAssistant) -> None:
    store: Store = Store(hass, 1, f"{DOMAIN}.batteries")
    data = hass.data.setdefault(DOMAIN, {})
    data[_STORE] = store
    data[_TYPES] = {str(k): str(v) for k, v in ((await store.async_load()) or {}).items() if v}


def types(hass: HomeAssistant) -> dict[str, str]:
    return hass.data.setdefault(DOMAIN, {}).setdefault(_TYPES, {})


async def async_set_type(hass: HomeAssistant, entity: str, text: str) -> None:
    if value := clean(text, TYPE_MAX):
        types(hass)[entity] = value
    else:
        types(hass).pop(entity, None)
    if (store := hass.data[DOMAIN].get(_STORE)) is not None:
        await store.async_save(types(hass))


def signal_of(hass: HomeAssistant, registry: er.EntityRegistry, device_id: str | None) -> dict[str, Any] | None:
    """Empfang des Geräts, wenn es ihn meldet: {"value", "unit", "level"} oder {"off": True}, wenn der Wert in HA aus ist."""
    off = False
    for entry in er.async_entries_for_device(registry, device_id, include_disabled_entities=True) if device_id else ():
        dclass = entry.device_class or entry.original_device_class
        lqi = entry.entity_id.endswith(("_linkquality", "_lqi"))
        if entry.domain != "sensor" or not (lqi or dclass == "signal_strength" or entry.entity_id.endswith("_rssi")):
            continue
        if entry.disabled_by:
            off = True
            continue
        state = hass.states.get(entry.entity_id)
        value = to_float(state.state) if state is not None and is_valid(state.state) else None
        if value is None:
            continue
        good, fair = (100, 50) if lqi else (-70, -85)
        return {"value": round(value), "unit": "LQI" if lqi else "dBm", "level": "good" if value >= good else "fair" if value >= fair else "weak"}
    return {"off": True} if off else None


def rows(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Ein Eintrag je Batterie; ein Gerät, das in zwei Räumen vorkommt, steht nur einmal da."""
    registry = er.async_get(hass)

    def device(entity: str | None) -> str | None:
        entry = registry.async_get(entity) if entity else None
        return entry.device_id if entry is not None else None

    found: dict[str, dict[str, Any]] = {}
    for hub in ((hass.data.get(DOMAIN) or {}).get("hubs") or {}).values():
        names = hub.insights.short_names()
        for eid, room in hub.rooms.items():
            mine = [e for e in (room.temp_sensor, *room.windows, None if room.monitor else room.trv) if e]
            shaky = {device(i.code.partition(":")[2]) for i in (hub.insights.dropouts.issues(room) if hub.insights.dropouts else [])}
            days = {f["entity_id"]: f["days_left"] for f in room.battery_forecast()}
            for name, entity in room._batteries.items():
                if entity in found:
                    continue
                did = device(entity)
                state = hass.states.get(entity)
                level = to_float(state.state) if state is not None and is_valid(state.state) else room._battery_last.get(name)
                parts = [hass.states.get(e) for e in mine if did and device(e) == did]
                why = []
                if parts and all(s is None or not is_valid(s.state) for s in parts):
                    why.append("silent")
                if did in shaky and did is not None:
                    why.append("flaky")
                if level is not None and level < BATTERY_WARN:
                    why.append("low")
                elif days.get(entity) is not None and days[entity] <= SOON_DAYS:
                    why.append("soon")
                found[entity] = {
                    "entity": entity,
                    "home": hub.name,
                    "room": names.get(eid) or room.name,
                    "name": name,
                    "level": None if level is None else round(level),
                    "days": days.get(entity),
                    "type": types(hass).get(entity, ""),
                    "why": why,
                    "signal": signal_of(hass, registry, did),
                }
    return sorted(found.values(), key=lambda r: (not r["why"], r["home"].casefold(), r["room"].casefold(), r["name"].casefold()))


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/batteries"})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_batteries(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    connection.send_result(msg["id"], {"batteries": rows(hass)})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/batteries/type",
        vol.Required("entity"): str,
        vol.Required("text"): vol.All(str, vol.Length(max=TYPE_MAX)),
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_battery_type(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    if not any(r["entity"] == msg["entity"] for r in rows(hass)):
        connection.send_error(msg["id"], "not_found", tr("Gerät nicht gefunden"))
        return
    await async_set_type(hass, msg["entity"], msg["text"])
    connection.send_result(msg["id"], {"ok": True})
