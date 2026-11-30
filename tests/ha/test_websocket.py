"""WebSocket-Schnittstelle der Karte."""

from __future__ import annotations

from homeassistant.core import HomeAssistant

from custom_components.raumklima.const import DOMAIN

from .conftest import FakeTrv


async def test_config(hass: HomeAssistant, setup, hass_ws_client) -> None:
    hub, room = setup
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "raumklima/config"})
    msg = await client.receive_json()
    assert msg["success"]
    result = msg["result"]
    assert result["hub"]["entry_id"] == hub.entry_id
    assert [r["entry_id"] for r in result["rooms"]] == [room.entry_id]
    assert result["admin"] is True


async def test_config_empfaenger_je_wohnung(hass: HomeAssistant, setup, hass_ws_client) -> None:
    """Die Karte braucht die Empfänger aller Wohnungen für die Wohnungs-Auswahl."""
    hub, _room = setup
    hass.config_entries.async_update_entry(
        hub, options={**hub.options, "recipients": {"notify.a": ["health"]}}
    )
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "raumklima/home/create", "name": "Ferienwohnung"})
    msg = await client.receive_json()
    assert msg["success"], msg
    second = hass.config_entries.async_get_entry(msg["result"]["entry_id"])
    hass.config_entries.async_update_entry(
        second, options={**second.options, "recipients": {"notify.b": ["report"]}}
    )
    await hass.async_block_till_done()

    await client.send_json_auto_id({"type": "raumklima/config"})
    msg = await client.receive_json()
    assert msg["success"], msg
    homes = {h["name"]: h["recipients"] for h in msg["result"]["homes"]}
    assert homes["Allgemein"] == {"notify.a": ["health"]}
    assert homes["Ferienwohnung"] == {"notify.b": ["report"]}


async def test_room_update_live_without_reload(hass: HomeAssistant, setup, hass_ws_client, trv: FakeTrv) -> None:
    _hub, room = setup
    controller = hass.data[DOMAIN]["rooms"][room.entry_id]
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": "raumklima/room/update", "entry_id": room.entry_id, "changes": {"setback_short": 17.5, "window_open_delay": 30}}
    )
    msg = await client.receive_json()
    assert msg["success"], msg
    assert msg["result"]["reloaded"] is False
    assert hass.data[DOMAIN]["rooms"][room.entry_id] is controller  # derselbe Raum, kein Neustart
    assert controller.setback_short == 17.5
    assert controller.config["window_open_delay"] == 30
    assert room.options["setback_short"] == 17.5


async def test_room_update_room_type_reloads(hass: HomeAssistant, setup, hass_ws_client) -> None:
    _hub, room = setup
    controller = hass.data[DOMAIN]["rooms"][room.entry_id]
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": "raumklima/room/update", "entry_id": room.entry_id, "changes": {"room_type": "living"}}
    )
    msg = await client.receive_json()
    assert msg["success"], msg
    assert msg["result"]["reloaded"] is True
    await hass.async_block_till_done()
    assert hass.data[DOMAIN]["rooms"][room.entry_id] is not controller


async def test_room_update_invalid(hass: HomeAssistant, setup, hass_ws_client) -> None:
    _hub, room = setup
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": "raumklima/room/update", "entry_id": room.entry_id, "changes": {"setback_short": 99}}
    )
    msg = await client.receive_json()
    assert not msg["success"]
    assert msg["error"]["code"] == "invalid"


async def test_hub_update_and_log(hass: HomeAssistant, setup, hass_ws_client) -> None:
    hub, _room = setup
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "raumklima/hub/update", "changes": {"heating_limit": 14}})
    msg = await client.receive_json()
    assert msg["success"], msg
    await hass.async_block_till_done()
    assert hub.options["heating_limit"] == 14

    await client.send_json_auto_id({"type": "raumklima/log", "limit": 50})
    msg = await client.receive_json()
    assert msg["success"]
    titles = [e["msg"] for e in msg["result"]["entries"]]
    assert "Einstellungen geändert" in titles


async def test_oil_price_is_recorded(hass: HomeAssistant, setup, hass_ws_client) -> None:
    hub, _room = setup
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "raumklima/hub/update", "changes": {"energy_oil_price": 1.2}})
    msg = await client.receive_json()
    assert msg["success"], msg
    await hass.async_block_till_done()
    options = hass.config_entries.async_get_entry(hub.entry_id).options
    history = options["energy_oil_price_history"]
    assert history[-1]["price"] == 1.2
    assert history[-1]["date"]


async def test_hub_action_heat_today(hass: HomeAssistant, setup, hass_ws_client) -> None:
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "raumklima/hub/action", "action": "heat_today"})
    msg = await client.receive_json()
    assert msg["success"]
    assert hass.data[DOMAIN]["hub"].heat_today_until is not None


async def test_report(hass: HomeAssistant, setup, hass_ws_client) -> None:
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "raumklima/report"})
    msg = await client.receive_json()
    assert msg["success"]
    assert "issues" in msg["result"]


async def test_energy_defaults(hass: HomeAssistant, setup, hass_ws_client) -> None:
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "raumklima/energy", "days": 7})
    msg = await client.receive_json()
    assert msg["success"], msg
    result = msg["result"]
    assert result["days"] == 7
    assert result["energy"]["enabled"] is False
    assert result["money"] is None


async def test_energy_meter_config(hass: HomeAssistant, setup, hass_ws_client) -> None:
    hub, _room = setup
    hass.states.async_set(
        "sensor.strom",
        "120",
        {"unit_of_measurement": "kWh", "device_class": "energy", "state_class": "total_increasing"},
    )
    hass.config_entries.async_update_entry(
        hub,
        options={
            **hub.options,
            "energy_enabled": True,
            "energy_meter": "sensor.strom",
            "energy_source": "electric",
            "annual_cost": 1300,
        },
    )
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "raumklima/energy"})
    msg = await client.receive_json()
    assert msg["success"], msg
    energy = msg["result"]["energy"]
    assert energy["source"] == "electric" and energy["meter"] == "sensor.strom"
    assert energy["meter_unit"] == "kWh"


async def test_energy_price_sources_and_hot_water(hass: HomeAssistant, setup, hass_ws_client) -> None:
    """Neue Felder: Warmwasser, Hausstrom, Reserve-Preisquellen und Preisvorschau."""
    hub, _room = setup
    kwh = {"unit_of_measurement": "kWh", "device_class": "energy", "state_class": "total_increasing"}
    for eid in ("sensor.wp_strom", "sensor.wp_waerme", "sensor.ww_strom", "sensor.ww_waerme", "sensor.haus", "sensor.netz"):
        hass.states.async_set(eid, "100", kwh)
    hass.states.async_set("sensor.anbieter", "unavailable", {"unit_of_measurement": "€/kWh"})
    hass.states.async_set(
        "sensor.epex_total",
        "0.32",
        {
            "unit_of_measurement": "€/kWh",
            "data": [{"start_time": "2099-01-01T00:00:00+00:00", "end_time": "2099-01-01T01:00:00+00:00", "price_per_kwh": 0.3}],
        },
    )
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({
        "type": "raumklima/hub/update",
        "changes": {
            "energy_enabled": True,
            "energy_source": "heatpump",
            "energy_meter": "sensor.wp_strom",
            "energy_heat_entity": "sensor.wp_waerme",
            "energy_ww_meter": "sensor.ww_strom",
            "energy_ww_heat_entity": "sensor.ww_waerme",
            "energy_house_entity": "sensor.haus",
            "energy_grid_entity": "sensor.netz",
            "energy_tariff": "sensor.anbieter",
            "energy_tariff_fallbacks": ["sensor.epex_total"],
            "energy_tariff_dynamic": True,
            "energy_base_share": "usage",
        },
    })
    msg = await client.receive_json()
    assert msg["success"], msg
    await client.send_json_auto_id({"type": "raumklima/energy", "days": 7})
    msg = await client.receive_json()
    assert msg["success"], msg
    energy = msg["result"]["energy"]
    assert energy["ww_meter"] == "sensor.ww_strom" and energy["grid_entity"] == "sensor.netz"
    assert energy["base_share"] == "usage"
    assert energy["price_now"] == 0.32  # Hauptquelle liefert nichts → Reserve
    sources = {s["entity"]: s for s in energy["tariffs"]}
    assert sources["sensor.anbieter"]["primary"] and not sources["sensor.anbieter"]["active"]
    assert sources["sensor.epex_total"]["active"] and sources["sensor.epex_total"]["forecast"] == 1


async def test_energy_market_price(hass: HomeAssistant, setup, hass_ws_client) -> None:
    hub, _room = setup
    hass.states.async_set("sensor.oelmarkt", "1.05", {"unit_of_measurement": "€/L"})
    hass.config_entries.async_update_entry(
        hub,
        options={
            **hub.options,
            "energy_enabled": True,
            "energy_source": "oil",
            "energy_oil_price": 1.10,
            "energy_oil_market_entity": "sensor.oelmarkt",
        },
    )
    await hass.async_block_till_done()
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "raumklima/energy", "days": 30})
    msg = await client.receive_json()
    assert msg["success"], msg
    market = msg["result"]["energy"]["oil_market"]
    assert market["value"] == 1.05
    assert market["vs_your_price"] == -0.05


async def test_no_hub_error(hass: HomeAssistant, hass_ws_client) -> None:
    from custom_components.raumklima.websocket_api import async_register_websocket

    async_register_websocket(hass)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "raumklima/report"})
    msg = await client.receive_json()
    assert not msg["success"]
    assert msg["error"]["code"] == "no_hub"

async def test_password_never_in_log(hass: HomeAssistant, setup, hass_ws_client) -> None:
    _hub, _room = setup
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": "raumklima/hub/update", "changes": {"mail_password": "Geheim-123,x", "mail_port": 587}}
    )
    msg = await client.receive_json()
    assert msg["success"], msg
    await hass.async_block_till_done()
    await client.send_json_auto_id({"type": "raumklima/log", "limit": 50})
    msg = await client.receive_json()
    text = str(msg["result"]["entries"])
    assert "Geheim-123" not in text
    assert "mail_password: gesetzt" in text


def test_scrub_old_entries() -> None:
    from custom_components.raumklima.decision_log import scrub

    old = "mail_password: None → ab,c.9, mail_port: None → 587"
    assert scrub(old) == "mail_password: geändert, mail_port: None → 587"
    assert scrub("x: 1 → 2") == "x: 1 → 2"


async def test_new_home_starts_empty(hass: HomeAssistant, setup, hass_ws_client) -> None:
    """Eine neue Wohnung erbt weder Empfänger noch Wetter der bestehenden."""
    from custom_components.raumklima.shared import get_hub

    hub = get_hub(hass, None)
    hub.config["recipients"] = {"notify.a": ["too_cold"]}
    hub.config["weather_entity"] = "weather.berlin"
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "raumklima/home/create", "name": "Ferienwohnung"})
    msg = await client.receive_json()
    assert msg["success"]
    neu = hass.config_entries.async_get_entry(msg["result"]["entry_id"])
    assert not (neu.options or {}).get("recipients")
    assert not (neu.options or {}).get("weather_entity")
    # Pfad für das automatisch anzulegende Dashboard kommt mit
    assert msg["result"]["dashboard"] == "heizung-ferienwohnung"



async def test_energy_multiple_sources_werden_gelesen(hass: HomeAssistant, setup, hass_ws_client) -> None:
    """#113: Hauptquelle plus weitere Quellen und Pufferspeicher."""
    hub, _room = setup
    kwh = {"unit_of_measurement": "kWh", "device_class": "energy", "state_class": "total_increasing"}
    for eid in ("sensor.gas", "sensor.heizstab", "sensor.holz", "sensor.puffer"):
        hass.states.async_set(eid, "100", kwh)
    hass.config_entries.async_update_entry(
        hub,
        options={
            **hub.options,
            "energy_enabled": True,
            "energy_source": "gas",
            "energy_meter": "sensor.gas",
            "energy_sources": [
                {"id": "stab", "name": "PV-Heizstäbe", "type": "electric", "meter": "sensor.heizstab",
                 "factor": 1.0, "efficiency": 1.0, "price": 0.0},
                {"id": "holz", "name": "Holzofen", "type": "wood", "meter": "sensor.holz",
                 "factor": 4.0, "efficiency": 0.85, "price": 0.05},
            ],
            "energy_buffer_entity": "sensor.puffer",
            "energy_buffer_capacity": 1000,
        },
    )
    await hass.async_block_till_done()
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "raumklima/energy", "days": 7})
    msg = await client.receive_json()
    assert msg["success"], msg
    energy = msg["result"]["energy"]
    assert energy["mixed"] is True and energy["source"] == "mixed"
    assert [item["name"] for item in energy["sources"]] == ["Gas", "PV-Heizstäbe", "Holzofen"]
    assert energy["buffer"]["entity"] == "sensor.puffer" and energy["buffer_capacity"] == 1000
