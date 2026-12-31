"""Gastzugang: was der Link darf – und vor allem, was nicht. Echte HTTP-Anfragen ohne Anmeldung."""

from __future__ import annotations

import asyncio
from datetime import timedelta
import json
from types import SimpleNamespace
from unittest.mock import patch

from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from custom_components.raumklima import guest, guest_tasks
from custom_components.raumklima.const import CONF_ENTRY_TYPE, DOMAIN, ENTRY_HUB, HUB_DEFAULTS
from custom_components.raumklima.health import Issue
from custom_components.raumklima.shared import domain_data

from .conftest import SENSOR

PAGE = guest.PAGE_URL
DATA = f"{PAGE}/data"
ACTION = f"{PAGE}/action"


@pytest.fixture(autouse=True)
def _fresh_rate():
    guest._RATE.clear()
    guest.guest_events._SEEN.clear()
    guest.guest_events._TEXTS.clear()


@pytest.fixture
async def home(hass: HomeAssistant, setup):
    """Zwei Wohnungen; das Bad gehört zur ersten, ein Messraum zur zweiten."""
    hub, room = setup
    # Vor dem ersten HTTP-Client: danach nimmt der Router keine neuen Adressen mehr an
    assert await async_setup_component(hass, "websocket_api", {})
    other = MockConfigEntry(
        domain=DOMAIN, title="Zweite", unique_id="hub_zweite", data={CONF_ENTRY_TYPE: ENTRY_HUB},
        options={**HUB_DEFAULTS, "name": "Zweite", "season_mode": "always"},
    )
    other.add_to_hass(hass)
    assert await hass.config_entries.async_setup(other.entry_id)
    foreign = MockConfigEntry(
        domain=DOMAIN, title="Fremd", unique_id="fremd",
        data={"name": "Fremd", "temp_sensor": SENSOR, "monitor": True, "hub_entry": other.entry_id, "home": other.entry_id},
    )
    foreign.add_to_hass(hass)
    await hass.config_entries.async_setup(foreign.entry_id)
    await hass.async_block_till_done()
    ctrl = domain_data(hass)["rooms"][room.entry_id]
    return ctrl.hub, ctrl, domain_data(hass)["hubs"][other.entry_id], foreign


async def _grant(hass, hub, mode="control", days=5):
    return await guest.async_create(hass, hub.entry.entry_id, "Gast", mode, dt_util.utcnow() + timedelta(days=days))


def _head(token):
    return {guest.HEADER: token}


async def test_besuch_heizt_auch_im_urlaub_und_laesst_nichts_zurueck(hass, home, hass_client_no_auth):
    hub, ctrl, *_ = home
    client = await hass_client_no_auth()
    hub.set_vacation(True)
    ctrl.target_temp = 15.0  # abgesenkter Wunsch, darf für den Gast nicht zählen
    _gid, token = await _grant(hass, hub)

    before = await (await client.get(DATA, headers=_head(token))).json()
    # Knöpfe gleich da, der Start ist die Wunschtemperatur und verrät die Absenkung nicht
    assert before["rooms"][0]["adjust"] and "target" not in before["rooms"][0]
    assert before["rooms"][0]["start"] == ctrl.comfort_temp
    assert ctrl.plan()[2] != "guest"

    resp = await client.post(ACTION, headers=_head(token), json={"action": "arrive", "for": "hours"})
    assert resp.status == 200
    assert ctrl.plan() == (True, ctrl.comfort_temp, "guest")

    room = (await resp.json())["rooms"][0]
    resp = await client.post(ACTION, headers=_head(token), json={"action": "temperature", "room": room["id"], "value": 21.5})
    assert resp.status == 200 and ctrl.plan()[1] == 21.5
    assert ctrl.target_temp == 15.0  # gespeicherter Wunsch unberührt

    await client.post(ACTION, headers=_head(token), json={"action": "leave"})
    assert ctrl.plan()[2] != "guest" and ctrl.target_temp == 15.0 and not hub.visit_targets


async def test_besuch_endet_von_selbst(hass, home, freezer):
    hub, ctrl, *_ = home
    gid, _ = await _grant(hass, hub)
    hub.start_visit(gid, dt_util.utcnow() + timedelta(hours=2))
    assert ctrl.plan()[2] == "guest"
    freezer.tick(timedelta(hours=2, minutes=2))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert not hub.visits and ctrl.plan()[2] != "guest"


async def test_bewohner_hat_das_letzte_wort(hass, home, freezer):
    hub, ctrl, *_ = home
    gid, _ = await _grant(hass, hub)
    hub.start_visit(gid, dt_util.utcnow() + timedelta(hours=5))
    freezer.tick(60)
    await ctrl.async_set_target(18.5)
    assert ctrl.plan()[1:] == (18.5, "manual")


async def test_besuch_uebersteht_neustart(hass, home):
    hub, *_ = home
    gid, _ = await _grant(hass, hub)
    hub.start_visit(gid, dt_util.utcnow() + timedelta(hours=5))
    hub.set_visit_target("x", 20.0)
    stored = json.loads(json.dumps(hub._stored()["visits"]))
    hub._init_visits()
    hub._load_visits(stored)
    assert gid in hub.active_visits() and hub.visit_targets == {"x": 20.0}


async def test_fremde_wohnung_bleibt_zu(hass, home, hass_client_no_auth):
    hub, ctrl, other, foreign = home
    client = await hass_client_no_auth()
    _gid, token = await _grant(hass, other)
    data = await (await client.get(DATA, headers=_head(token))).json()
    assert ctrl.entry.entry_id not in json.dumps(data)
    assert [r["name"] for r in data["rooms"]] == ["Fremd"]
    await client.post(ACTION, headers=_head(token), json={"action": "arrive", "for": "morning"})
    for room in (ctrl.entry.entry_id, foreign.entry_id, "climate.bad", "../bad", ""):
        resp = await client.post(ACTION, headers=_head(token), json={"action": "temperature", "room": room, "value": 20})
        assert resp.status == 400
    assert not hub.visits and ctrl.plan()[2] != "guest"


async def test_nur_ansehen(hass, home, hass_client_no_auth):
    hub, *_ = home
    client = await hass_client_no_auth()
    _gid, token = await _grant(hass, hub, "view")
    assert (await client.get(DATA, headers=_head(token))).status == 200
    for body in ({"action": "arrive", "for": "hours"}, {"action": "leave"}, {"action": "temperature", "room": "x", "value": 20}):
        assert (await client.post(ACTION, headers=_head(token), json=body)).status == 403
    assert not hub.visits


async def test_ungueltige_schluessel(hass, home, hass_client_no_auth):
    hub, *_ = home
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub)
    stored = guest._grants(hass)[gid]["hash"]
    # auch der gespeicherte Hash selbst öffnet nichts
    for bad in ("", "x", token[:-1], token + "A", token.swapcase(), stored, "A" * 22, "A" * 5000, "' OR 1=1 --" + "a" * 11):
        assert (await client.get(DATA, headers=_head(bad))).status == 404
        assert (await client.post(ACTION, headers=_head(bad), json={"action": "arrive", "for": "hours"})).status == 404
    assert (await client.get(DATA)).status == 404
    # Der Schlüssel zählt nur in der Kopfzeile, nicht in der Adresse (die stünde in Protokollen)
    assert (await client.get(f"{DATA}?token={token}")).status == 404
    assert not hub.visits


async def test_gesperrt_abgelaufen_erneuert(hass, home, hass_client_no_auth, freezer):
    hub, ctrl, *_ = home
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub)
    fresh = await guest.async_renew(hass, hub.entry.entry_id, gid)
    assert (await client.get(DATA, headers=_head(token))).status == 404
    await client.post(ACTION, headers=_head(fresh), json={"action": "arrive", "for": "hours"})
    assert ctrl.plan()[2] == "guest"
    await guest.async_delete(hass, hub.entry.entry_id, gid)
    assert (await client.get(DATA, headers=_head(fresh))).status == 404
    assert ctrl.plan()[2] != "guest"

    _gid, token = await _grant(hass, hub, days=1)
    freezer.tick(timedelta(days=1, minutes=1))
    assert (await client.get(DATA, headers=_head(token))).status == 404
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert not guest._grants(hass)  # im Hintergrund, samt Namen gelöscht


async def test_abrufen_aendert_nichts(hass, home, hass_client_no_auth):
    hub, *_ = home
    client = await hass_client_no_auth()
    _gid, token = await _grant(hass, hub)
    before = len(hub.log.entries)
    for url in (PAGE, DATA, f"{DATA}?action=arrive&for=hours"):
        assert (await client.get(url, headers=_head(token))).status == 200
    assert (await client.get(ACTION, headers=_head(token))).status == 405
    assert not hub.visits and len(hub.log.entries) == before


async def test_kaputte_eingaben(hass, home, hass_client_no_auth):
    hub, ctrl, *_ = home
    client = await hass_client_no_auth()
    _gid, token = await _grant(hass, hub)
    room = ctrl.entry.entry_id
    await client.post(ACTION, headers=_head(token), json={"action": "arrive", "for": "hours"})
    bodies = [
        b"", b"[]", b"null", b"{", b"\xff\xfe", b"[" * 500, b"x" * 100_000,
        b'{"action":"temperature","room":"%s","value":NaN}' % room.encode(),
        b'{"action":"temperature","room":"%s","value":1e999}' % room.encode(),
        *(json.dumps(b).encode() for b in (
            {"action": "temperature", "room": room, "value": 30},
            {"action": "temperature", "room": room, "value": 5},
            {"action": "temperature", "room": room, "value": "21"},
            {"action": "temperature", "room": room, "value": True},
            {"action": "temperature", "room": [room], "value": 20},
            {"action": "arrive", "for": "forever"},
            {"action": ["leave"]},
            {"action": "vacation"},
        )),
    ]
    for body in bodies:
        guest._RATE.clear()
        assert (await client.post(ACTION, headers=_head(token), data=body)).status == 400, body[:60]
    assert not hub.visit_targets


async def test_bremse(hass, home, hass_client_no_auth):
    hub, *_ = home
    client = await hass_client_no_auth()
    _gid, token = await _grant(hass, hub)
    codes = [(await client.post(ACTION, headers=_head(token), json={"action": "leave"})).status for _ in range(guest.RATE_COUNT + 3)]
    assert codes.count(200) == guest.RATE_COUNT and codes[-1] == 429


async def test_schluessel_oeffnet_home_assistant_nicht(hass, home, hass_client_no_auth, hass_ws_client):
    """Der Gast-Schlüssel ist keine Anmeldung: REST, WebSocket und Pfad-Tricks bleiben zu."""
    hub, *_ = home
    await async_setup_component(hass, "api", {})
    client = await hass_client_no_auth()
    _gid, token = await _grant(hass, hub)
    head = {**_head(token), "Authorization": f"Bearer {token}"}
    for path in ("/api/", "/api/states", "/api/config", "/api/services", f"/api/states?access_token={token}", f"/api/states?api_password={token}"):
        assert (await client.get(path, headers=head)).status == 401, path
    assert (await client.post("/api/services/lock/unlock", headers=head, json={})).status == 401
    for path in (f"{PAGE}/../states", f"{PAGE}/%2e%2e/states", f"{PAGE}/data/../../../states", f"{PAGE}//states"):
        assert (await client.get(path, headers=head)).status in (400, 401, 404), path
    ws = await client.ws_connect("/api/websocket")
    assert (await ws.receive_json())["type"] == "auth_required"
    await ws.send_json({"type": "auth", "access_token": token})
    assert (await ws.receive_json())["type"] == "auth_invalid"


async def test_kopfzeilen_und_keine_fehlanmeldung(hass, home, hass_client_no_auth):
    client = await hass_client_no_auth()
    with patch("homeassistant.components.http.ban.process_wrong_login") as wrong:
        for _ in range(12):
            await client.get(DATA, headers=_head("A" * 22))
        wrong.assert_not_called()  # sonst könnte ein Fremder die Nabu-Casa-Adresse sperren lassen
    resp = await client.get(PAGE)
    csp = resp.headers["Content-Security-Policy"]
    assert "default-src 'none'" in csp and "frame-ancestors 'none'" in csp and "unsafe" not in csp
    assert resp.headers["Referrer-Policy"] == "no-referrer" and resp.headers["Cache-Control"] == "no-store"
    assert "Access-Control-Allow-Origin" not in resp.headers
    html = await resp.text()
    assert "__NONCE__" not in html and "innerHTML" not in html and "http" not in html.replace("http://www.w3.org/2000/svg", "").split("<main>")[1]  # nur der SVG-Namensraum, keine fremde Adresse


async def test_antwort_ist_eine_feste_liste(hass, home, hass_client_no_auth):
    hub, *_ = home
    client = await hass_client_no_auth()
    _gid, token = await _grant(hass, hub)
    await guest.async_update(hass, hub.entry.entry_id, _gid, show="all")
    data = await (await client.post(ACTION, headers=_head(token), json={"action": "arrive", "for": "evening"})).json()
    assert set(data) == {"home", "name", "control", "logged", "until", "visit_until", "visit_whole", "told", "track", "here", "write", "note", "history", "plan", "outdoor", "tasks_on", "tasks", "fixed", "checks", "longer", "version", "page", "extend", "replies", "chat", "rooms"}
    assert set(data["rooms"][0]) == {"id", "name", "temperature", "humidity", "dryer", "window", "contact", "silent", "status", "next", "fits", "target", "min", "max", "adjust"}
    text = json.dumps(data)
    assert not any(x in text for x in ("climate.", "sensor.", "person.", "192.168", token))


async def test_schluessel_steht_nirgends(hass, home, hass_storage):
    hub, *_ = home
    gid, token = await _grant(hass, hub)
    hub.start_visit(gid, dt_util.utcnow() + timedelta(hours=1))
    assert guest.STORAGE_KEY in hass_storage
    # Zum erneuten Anzeigen liegt er nur in der eigenen, privaten Ablage
    elsewhere = {k: v for k, v in hass_storage.items() if k != guest.STORAGE_KEY}
    for text in (json.dumps(elsewhere, default=str), json.dumps(guest.list_grants(hass, hub.entry.entry_id)), json.dumps(hub.diagnostics(), default=str)):
        assert token not in text
    assert guest._grants(hass)[gid]["hash"] not in json.dumps(guest.list_grants(hass, hub.entry.entry_id))
    assert "Gast" not in [e.get("why") for e in hub.log.entries]


async def test_verwaltung_nur_fuer_admins(hass, home, hass_ws_client, hass_read_only_access_token):
    hub, *_ = home
    day = (dt_util.now() + timedelta(days=7)).date().isoformat()
    ws = await hass_ws_client(hass, hass_read_only_access_token)
    for msg in ({"type": "raumklima/guest/list"}, {"type": "raumklima/guest/create", "name": "A", "mode": "control", "until": day},
                {"type": "raumklima/guest/renew", "guest": "x"}, {"type": "raumklima/guest/delete", "guest": "x"},
                {"type": "raumklima/guest/update", "guest": "x", "mode": "control"},
                {"type": "raumklima/guest/address", "url": "https://boese.example"}):
        await ws.send_json_auto_id(msg)
        assert (await ws.receive_json())["error"]["code"] == "unauthorized"
    assert not guest._grants(hass)


async def test_anlegen_ueber_die_karte(hass, home, hass_ws_client):
    hub, *_ = home
    ws = await hass_ws_client(hass)

    async def ask(**msg):
        await ws.send_json_auto_id({"home": hub.entry.entry_id, **msg})
        return await ws.receive_json()

    def day(n):
        return (dt_util.now() + timedelta(days=n)).date().isoformat()

    for bad in (day(-1), day(guest.MAX_DAYS + 5), "unendlich"):
        assert not (await ask(type="raumklima/guest/create", name="Gast", mode="control", until=bad))["success"]
    with patch("custom_components.raumklima.guest.get_url", return_value="https://beispiel.ui.nabu.casa"):
        made = (await ask(type="raumklima/guest/create", name=" Gast ", mode="control", until=day(guest.MAX_DAYS)))["result"]
    assert made["url"].startswith("https://beispiel.ui.nabu.casa/api/rk#") and made["local"] is False
    listed = (await ask(type="raumklima/guest/list"))["result"]["guests"]
    assert listed[0]["name"] == "Gast" and "hash" not in listed[0]
    # aus einer anderen Wohnung heraus nicht löschbar
    assert not await guest.async_delete(hass, "andere", made["id"])
    assert (await ask(type="raumklima/guest/delete", guest=made["id"]))["success"]
    assert not guest._grants(hass)


async def test_wohnung_geloescht_zugang_weg(hass, home, hass_client_no_auth):
    _hub, _ctrl, other, foreign = home
    client = await hass_client_no_auth()
    _gid, token = await _grant(hass, other)
    await hass.config_entries.async_remove(foreign.entry_id)
    await hass.config_entries.async_remove(other.entry.entry_id)
    assert (await client.get(DATA, headers=_head(token))).status == 404
    assert not guest._grants(hass)


@pytest.mark.parametrize(("clock", "kind", "hour"), [("09:00", "evening", 22), ("21:30", "evening", 23), ("09:00", "morning", 11)])
async def test_ende_in_ortszeit(hass, freezer, clock, kind, hour):
    await hass.config.async_set_time_zone("Europe/Berlin")
    freezer.move_to(f"2026-12-31T{clock}:00+01:00")
    far = dt_util.utcnow() + timedelta(days=9)
    assert dt_util.as_local(guest.visit_end(kind, far)).hour == hour
    near = dt_util.utcnow() + timedelta(minutes=10)
    assert guest.visit_end(kind, near) == near  # nie länger als der Zugang


async def test_alle_sperren_nur_diese_wohnung(hass, home, hass_ws_client):
    hub, ctrl, other, _foreign = home
    first, _ = await _grant(hass, hub)
    await _grant(hass, hub, "view")
    foreign_gid, _ = await _grant(hass, other)
    hub.start_visit(first, dt_util.utcnow() + timedelta(hours=2))
    ws = await hass_ws_client(hass)
    await ws.send_json_auto_id({"type": "raumklima/guest/delete", "home": hub.entry.entry_id, "guest": "all"})
    assert (await ws.receive_json())["success"]
    assert list(guest._grants(hass)) == [foreign_gid]
    assert ctrl.plan()[2] != "guest"


async def test_sperren_ist_umkehrbar(hass, home, hass_client_no_auth, hass_ws_client):
    """Sperren wirkt sofort und beendet das Heizen; nach dem Freigeben gilt derselbe Link wieder, ohne dass es weiterheizt."""
    hub, ctrl, other, _foreign = home
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub)
    second, _ = await _grant(hass, hub, "view")
    foreign, _ = await _grant(hass, other)
    await client.post(ACTION, headers=_head(token), json={"action": "arrive", "for": "hours"})
    assert ctrl.plan()[2] == "guest"
    stored = json.loads(json.dumps(hub._stored()["visits"]))
    ws = await hass_ws_client(hass)

    async def block(which, value):
        await ws.send_json_auto_id({"type": "raumklima/guest/update", "home": hub.entry.entry_id, "guest": which, "blocked": value})
        assert (await ws.receive_json())["success"]

    await block("all", True)
    assert (await client.get(DATA, headers=_head(token))).status == 404
    assert (await client.post(ACTION, headers=_head(token), json={"action": "arrive", "for": "hours"})).status == 404
    assert ctrl.plan()[2] != "guest"
    hub._load_visits(stored)  # auch nach einem Absturz kommt der Besuch nicht wieder
    assert not hub.active_visits()
    state = {g["id"]: g["blocked"] for g in guest.list_grants(hass, hub.entry.entry_id)}
    assert state == {gid: True, second: True}
    assert not guest._grants(hass)[foreign].get("blocked")
    await block(gid, False)
    assert (await client.get(DATA, headers=_head(token))).status == 200
    assert ctrl.plan()[2] != "guest"


async def test_link_noch_einmal_zeigen(hass, home, hass_ws_client, hass_read_only_access_token):
    hub, _ctrl, other, _foreign = home
    await hass.config.async_update(external_url="https://haus.example.org")
    gid, token = await _grant(hass, hub)
    ws = await hass_ws_client(hass)

    async def show(which=hub):
        await ws.send_json_auto_id({"type": "raumklima/guest/link", "home": which.entry.entry_id, "guest": gid})
        return await ws.receive_json()

    assert (await show())["result"]["url"] == f"https://haus.example.org/api/rk#{token}"
    assert (await show(other))["error"]["code"] == "not_found"  # nur in der eigenen Wohnung
    fresh = await guest.async_renew(hass, hub.entry.entry_id, gid)
    assert (await show())["result"]["url"].endswith(fresh)
    await guest.async_update(hass, hub.entry.entry_id, gid, blocked=True)
    assert (await show())["error"]["code"] == "not_found"
    await guest.async_update(hass, hub.entry.entry_id, gid, blocked=False)
    guest._grants(hass)[gid].pop("key")  # Zugang aus einer älteren Version
    assert not guest.list_grants(hass, hub.entry.entry_id)[0]["shown"]
    assert (await show())["error"]["code"] == "not_found"
    reader = await hass_ws_client(hass, hass_read_only_access_token)
    await reader.send_json_auto_id({"type": "raumklima/guest/link", "guest": gid})
    assert (await reader.receive_json())["error"]["code"] == "unauthorized"


async def test_raumnamen_ohne_wohnung(hass, home):
    """Ein gelöschter Raum mit anderem Namen im Speicher darf die Kürzung nicht verhindern."""
    hub, ctrl, *_ = home
    other = SimpleNamespace(name="Ferienwohnung Küche")
    rooms = {**hub.rooms, "x": other}
    with patch.object(ctrl, "name", "Ferienwohnung Bad"), patch.object(type(hub), "rooms", rooms):
        hub.insights.data["rooms"]["weg"] = {}
        hub.insights.data.setdefault("names", {})["weg"] = "Altes Büro"
        short = hub.insights.short_names()
    assert (short[ctrl.entry.entry_id], short["x"], short["weg"]) == ("Bad", "Küche", "Altes Büro")


async def test_einzelner_raum_ohne_dauer(hass, home, hass_client_no_auth, freezer):
    """+ und − ohne gewählte Dauer: nur dieser Raum, 2 Stunden ab dem letzten Tippen, der Rest bleibt abgesenkt."""
    hub, ctrl, *_ = home
    hass.states.async_set("zone.home", "0", {"latitude": 52.5, "longitude": 13.4, "radius": 100})
    hass.states.async_set("person.b", "not_home", {"latitude": 53.5, "longitude": 10.0})
    hub.config.update(residents=["person.b"], zone="zone.home")
    hub.set_vacation(True)
    stage, plan = hub.stage, ctrl.plan()
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub)
    eid = ctrl.entry.entry_id

    async def post(**body):
        resp = await client.post(ACTION, headers=_head(token), json=body)
        assert resp.status == 200
        return await resp.json()

    data = await post(action="temperature", room=eid, value=20)
    assert ctrl.plan() == (True, 20, "guest") and data["rooms"][0]["target"] == 20
    assert data["visit_until"] and not data["visit_whole"]
    assert hub.stage == stage and not hub.guests_here and not hub.visit_covers("anderer")
    first = hub.visits[gid]
    freezer.tick(timedelta(hours=1))
    await post(action="temperature", room=eid, value=21)
    assert hub.visits[gid] > first
    # Neustart: Auswahl bleibt erhalten
    hub._load_visits(json.loads(json.dumps(hub._stored()["visits"])))
    assert ctrl.plan()[1] == 21 and not hub.visit_covers("anderer")
    # doch die ganze Wohnung, der gestellte Raum behält seinen Wert
    data = await post(action="arrive", **{"for": "morning"})
    assert data["visit_whole"] and hub.guests_here and hub.visit_covers("anderer") and ctrl.plan()[1] == 21
    until = hub.visits[gid]
    await post(action="temperature", room=eid, value=19)
    assert hub.visits[gid] == until and hub.visit_covers("anderer")
    await post(action="leave")
    assert ctrl.plan() == plan and hub.stage == stage and not hub.visit_rooms
    # läuft von selbst aus
    await post(action="temperature", room=eid, value=22)
    freezer.tick(timedelta(hours=2, minutes=1))
    hub.expire_visits()
    assert ctrl.plan() == plan and not hub.visit_rooms
    # nur ansehen darf weiterhin nichts
    await guest.async_update(hass, hub.entry.entry_id, gid, mode="view")
    guest._RATE.clear()
    assert (await client.post(ACTION, headers=_head(token), json={"action": "temperature", "room": eid, "value": 20})).status == 403
    assert "adjust" not in (await (await client.get(DATA, headers=_head(token))).json())["rooms"][0]


async def test_entfeuchter_schalten(hass, home, hass_client_no_auth, freezer):
    hub, ctrl, *_ = home
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub)
    eid = ctrl.entry.entry_id
    calls = []

    async def fake(self, entity, on):
        calls.append(on)
        hass.states.async_set(entity, "on" if on else "off")

    async def post(on, status=200, room=eid):
        guest._RATE.clear()
        resp = await client.post(ACTION, headers=_head(token), json={"action": "dryer", "room": room, "on": on})
        assert resp.status == status
        await hass.async_block_till_done()
        return (await resp.json()).get("rooms", [{}])[0].get("dryer")

    await post(True, 400)  # keiner gewählt
    ctrl.config["dehumidifier_entity"] = "switch.trockner"
    hass.states.async_set("switch.trockner", "off")
    ctrl.dehumidifier.update()
    dry = "custom_components.raumklima.room_dehumidify.DehumidifierManager"
    with patch(f"{dry}._call", fake), patch(f"{dry}.humidity", 45.0):
        assert (await post(True))["switched"]
        assert calls == [True] and ctrl.dehumidifier.active and not hub.visits  # heizt dabei nicht
        await post(False, 409)  # nicht hin und her
        for _ in range(3):  # trockene Luft: die Automatik schaltet nicht gleich wieder aus
            freezer.tick(timedelta(minutes=20))
            ctrl.dehumidifier.update()
            await hass.async_block_till_done()
        assert calls == [True]
        assert not (await post(False))["switched"]
        freezer.tick(timedelta(minutes=2))
        await post(True, 409)  # Kompressorschutz
        freezer.tick(timedelta(minutes=9))
        with patch.object(type(ctrl.dehumidifier), "window_open", True):
            await post(True, 409)
        for bad in ("ja", 1, None):
            await post(bad, 400)
        await post(True, 400, room="anderer")
        assert calls == [True, False]
        await guest.async_update(hass, hub.entry.entry_id, gid, show="little")
        await post(True, 400)
        await guest.async_update(hass, hub.entry.entry_id, gid, show="all", mode="view")
        await post(True, 403)
        assert calls == [True, False]


@pytest.mark.parametrize(("temp", "fits"), [(18.0, True), (15.6, True), (15.4, False), (None, None)])
async def test_temperatur_passt_zum_soll(hass, home, temp, fits):
    hub, ctrl, *_ = home
    gid, _ = await _grant(hass, hub, "view")
    with patch.object(ctrl, "peek_plan", return_value=(True, 16.0, "away_long")), patch.object(type(ctrl), "room_temperature", temp):
        def look(show):
            return guest.payload(gid, {**guest._grants(hass)[gid], "show": show}, hub)["rooms"][0]
        assert look("all")["fits"] is fits and look("all")["target"] == 16.0
        assert look("medium")["fits"] is fits and "target" not in look("medium")
        assert "fits" not in look("little")
    with patch.object(ctrl, "peek_plan", return_value=(False, 5.0, "off")):
        assert look("all")["fits"] is None


async def test_langsam_gesendet_und_inzwischen_gesperrt(hass, home, hass_client_no_auth):
    """Anfrage offen halten, gesperrt werden, dann erst abschicken: es darf kein Besuch beginnen."""
    hub, *_ = home
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub)

    async def slow():
        yield b'{"action":'
        await asyncio.sleep(0.05)
        await guest.async_delete(hass, hub.entry.entry_id, gid)
        yield b'"arrive","for":"morning"}'

    assert (await client.post(ACTION, headers=_head(token), data=slow())).status == 404
    assert not hub.visits


async def test_absenkung_vorher_und_nachher(hass, home, freezer):
    """Eingerichtete Anwesenheit, Urlaub, niemand da: abgesenkt → Besuch warm → wieder genauso abgesenkt."""
    hub, ctrl, *_ = home
    hass.states.async_set("zone.home", "0", {"latitude": 52.5, "longitude": 13.4, "radius": 100})
    hass.states.async_set("person.b", "not_home", {"latitude": 53.5, "longitude": 10.0})
    hub.config.update(residents=["person.b"], zone="zone.home")
    hub.set_vacation(True)
    lowered = ctrl.plan()
    assert lowered[2] == "away_long" and lowered[1] < ctrl.comfort_temp
    gid, _ = await _grant(hass, hub)
    for end in ("leave", "expire"):
        hub.start_visit(gid, dt_util.utcnow() + timedelta(hours=2))
        assert hub.stage == "guests" and ctrl.plan() == (True, ctrl.comfort_temp, "guest")
        if end == "leave":
            hub.end_visit(gid)
        else:
            freezer.tick(timedelta(hours=2, minutes=2))
            async_fire_time_changed(hass)
            await hass.async_block_till_done()
        assert ctrl.plan() == lowered and hub.vacation


async def test_ausgeschalteter_raum_bleibt_aus(hass, home, trv):
    hub, ctrl, *_ = home
    await ctrl.async_set_hvac_on(False)
    gid, _ = await _grant(hass, hub)
    hub.start_visit(gid, dt_util.utcnow() + timedelta(hours=2))
    await hass.async_block_till_done()
    assert not ctrl.hvac_on and trv.is_off


async def test_fortsetzen_gibt_dem_besuch_den_raum_zurueck(hass, home, freezer):
    hub, ctrl, *_ = home
    gid, _ = await _grant(hass, hub)
    hub.start_visit(gid, dt_util.utcnow() + timedelta(hours=5))
    freezer.tick(60)
    await ctrl.async_set_target(18.5)
    assert ctrl.plan()[2] == "manual"
    await ctrl.async_resume_manual()
    assert ctrl.plan()[2] == "guest"


async def test_gesperrter_besuch_kommt_nach_absturz_nicht_wieder(hass, home):
    hub, *_ = home
    gid, _ = await _grant(hass, hub)
    hub.start_visit(gid, dt_util.utcnow() + timedelta(hours=5))
    stored = json.loads(json.dumps(hub._stored()["visits"]))
    await guest.async_delete(hass, hub.entry.entry_id, gid)
    hub._load_visits(stored)
    assert not hub.active_visits()


async def test_adresse_der_links(hass, home):
    """Echte Auflösung: nur https von außen, sonst ehrlich „nur im WLAN“ oder gar kein Link."""
    async def use(**urls):
        await hass.config.async_update(**{"internal_url": None, "external_url": None, **urls})
        return guest.address(hass)

    assert await use(external_url="https://haus.example.org") == {"url": "https://haus.example.org", "source": "external"}
    both = await use(external_url="http://haus.example.org:8123", internal_url="http://192.168.1.5:8123")
    assert both == {"url": "http://192.168.1.5:8123", "source": "local"}  # nie unverschlüsselt über das Internet
    only_http = await use(external_url="http://haus.example.org:8123")
    assert "haus.example.org" not in str(only_http["url"])
    with patch("homeassistant.helpers.network._get_cloud_url", return_value="https://abc.ui.nabu.casa"):
        assert (await use(internal_url="http://192.168.1.5:8123"))["source"] == "cloud"
    await guest.async_set_base(hass, " https://eigene.example.org:8443/ ")
    assert guest.link_for(hass, "T") == {"url": f"https://eigene.example.org:8443{PAGE}#T", "local": False}
    for bad in ("http://x.example", "https://", "javascript:alert(1)", "https://a:b@x.example", "https://x.example/pfad", "https://x.example/?a=1", "x.example", "https://x.example/#a", "https://" + "a" * 300):
        with pytest.raises(ValueError):
            await guest.async_set_base(hass, bad)
    assert guest.address(hass)["source"] == "own"  # Fehleingabe ändert nichts
    await guest.async_set_base(hass, "")
    assert guest.address(hass)["source"] != "own"


async def test_eigene_ueberschrift(hass, home, hass_client_no_auth):
    hub, *_ = home
    client = await hass_client_no_auth()
    until = dt_util.utcnow() + timedelta(days=2)
    for title, shown in (("Bei uns am See", "Bei uns am See"), ("  ", hub.name)):
        _gid, token = await guest.async_create(hass, hub.entry.entry_id, "Gast", "control", until, title)
        assert (await (await client.get(DATA, headers=_head(token))).json())["home"] == shown
    assert not hub.visits  # Öffnen allein heizt nichts


def _broken(hub, ctrl):
    """Fühler weg, Batterie leer – und eine Meldung, die einen Gast nichts angeht."""
    hub.insights.issues[ctrl.entry.entry_id] = [
        Issue("sensor_missing", "warn", "t", "m"), Issue("battery:Thermostat Bad", "alert", "t", "m"),
        Issue("battery_forecast:Thermostat Bad", "warn", "t", "m"), Issue("setpoint_ignored", "warn", "t", "climate.trv_bad"),
        Issue("extra_trv_down:climate.geheim", "warn", "t", "m"),
    ]


async def test_stoerungen_nur_mit_erlaubnis(hass, home, hass_client_no_auth):
    hub, ctrl, *_ = home
    client = await hass_client_no_auth()
    _broken(hub, ctrl)
    gid, token = await _grant(hass, hub, "view")
    assert (await (await client.get(DATA, headers=_head(token))).json())["tasks"] == []
    tid = guest_tasks.open_tasks(hub)[0]["id"]
    assert (await client.post(ACTION, headers=_head(token), json={"action": "done", "task": tid})).status == 403
    await guest.async_update(hass, hub.entry.entry_id, gid, tasks=True)
    tasks = (await (await client.get(DATA, headers=_head(token))).json())["tasks"]
    assert [(t["type"], t["device"]) for t in tasks] == [("battery", "Thermostat Bad"), ("sensor", ""), ("trv", "")]
    assert "climate." not in json.dumps(tasks)


@pytest.fixture
def pushes(home):
    """Was bei den Bewohnern ankäme, und was davon im Protokoll steht."""
    hub, *_ = home
    sent = []

    async def fake(self, target, title, message, data=None):
        sent.append(message)

    with patch.object(type(hub), "_async_send", fake), patch.object(type(hub), "targets", lambda self, kind, channel="push": ["notify.x"] if channel == "push" else []), patch.object(guest.guest_events, "BUNDLE_SECONDS", 0):
        yield sent


async def test_nachrichten_je_gast(hass, home, hass_client_no_auth, pushes, freezer):
    hub, ctrl, *_ = home
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub)
    guest._grants(hass)[gid]["name"] = "Geheimname"

    async def act(**body):
        guest._RATE.clear()
        assert (await client.post(ACTION, headers=_head(token), json=body)).status == 200
        await hass.async_block_till_done()

    await client.get(DATA, headers=_head(token))
    await act(action="arrive", **{"for": "hours"})
    await act(action="leave")
    assert pushes == []  # ohne Auswahl keine Nachricht
    await guest.async_update(hass, hub.entry.entry_id, gid, push=["heat", "stop", "open", "quatsch"])
    assert guest._grants(hass)[gid]["push"] == ["heat", "stop", "open"]
    guest.guest_events.forget(gid)
    for _ in range(3):
        await client.get(DATA, headers=_head(token))
    await hass.async_block_till_done()
    assert len(pushes) == 1 and "geöffnet" in pushes[0]
    await act(action="arrive", **{"for": "hours"})
    await act(action="temperature", room=ctrl.entry.entry_id, value=20)  # gehört zum selben Besuch
    assert len(pushes) == 2 and "Geheimname heizt bis" in pushes[1]
    await act(action="leave")
    await act(action="leave")
    assert len(pushes) == 3
    # von selbst abgelaufen
    await act(action="arrive", **{"for": "hours"})
    freezer.tick(timedelta(hours=2, minutes=1))
    hub.expire_visits()
    await hass.async_block_till_done()
    assert len(pushes) == 5 and "beendet" in pushes[-1]
    assert "Geheimname" not in json.dumps(hub.log.entries, default=str)
    assert not guest._grants(hass)[gid].get("seen")  # Nachricht heißt nicht „festhalten“


async def test_gast_schreibt(hass, home, hass_client_no_auth, pushes):
    hub, *_ = home
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub, "view")

    async def write(text):
        guest._RATE.clear()
        resp = await client.post(ACTION, headers=_head(token), json={"action": "message", "text": text})
        await hass.async_block_till_done()
        return resp.status

    assert await write("Hallo") == 403
    await guest.async_update(hass, hub.entry.entry_id, gid, write=True)
    for bad in ("", "   ", None, 5, ["x"], "\u0000\n"):
        assert await write(bad) == 400
    assert await write("Heizkörper\n{{ states('x') }} <b>gluckert</b>") == 200
    assert not set("{}<>\n") & set(pushes[0]) and "gluckert" in pushes[0]
    assert "gluckert" not in json.dumps(hub.log.entries, default=str)
    assert "gluckert" not in json.dumps(hub.diagnostics(), default=str)
    assert await write("x" * 1500) == 200
    assert len(guest._grants(hass)[gid]["inbox"][-1]["text"]) == 300
    assert await write("x" * 5000) == 400
    assert [await write("noch eine") for _ in range(4)] == [200, 200, 200, 429]
    assert guest.list_grants(hass, hub.entry.entry_id)[0]["inbox"][0]["text"] == "noch eine"
    await guest.async_update(hass, hub.entry.entry_id, gid, write=False)
    assert "inbox" not in guest._grants(hass)[gid]


async def test_gueltig_ab_und_ende_verschieben(hass, home, hass_client_no_auth, hass_ws_client, freezer):
    hub, ctrl, *_ = home
    client = await hass_client_no_auth()
    ws = await hass_ws_client(hass)

    def day(n):
        return (dt_util.now() + timedelta(days=n)).date().isoformat()

    async def send(kind, **msg):
        await ws.send_json_auto_id({"type": f"raumklima/guest/{kind}", "home": hub.entry.entry_id, **msg})
        return await ws.receive_json()

    assert not (await send("create", name="A", mode="control", until=day(3), **{"from": day(4)}))["success"]
    made = (await send("create", name="A", mode="control", until=day(5), note=" Batterien im {Flur} ", **{"from": day(2)}))["result"]
    gid = made["id"]
    head = _head(guest._grants(hass)[gid]["key"])
    resp = await client.get(DATA, headers=head)
    assert resp.status == 403 and set(await resp.json()) == {"error", "from"}
    assert (await client.get(guest.PAGE_URL + "/history", headers=head)).status == 403
    assert (await client.post(ACTION, headers=head, json={"action": "arrive", "for": "hours"})).status == 403
    assert not hub.visits
    assert (await send("update", guest=gid, **{"from": None}))["success"]
    data = await (await client.get(DATA, headers=head)).json()
    assert data["note"] == "Batterien im (Flur)"
    # Ende vorziehen kürzt auch den laufenden Besuch
    assert (await client.post(ACTION, headers=head, json={"action": "arrive", "for": "morning"})).status == 200
    assert (await send("update", guest=gid, until=day(0)))["success"]
    assert hub.visits[gid] <= dt_util.as_utc(dt_util.start_of_local_day(dt_util.now() + timedelta(days=1)))
    for bad in (day(-1), day(200), "quatsch"):
        assert not (await send("update", guest=gid, until=bad))["success"]
    assert (await send("update", guest=gid, until=day(30)))["success"]
    # Beginn nach hinten: laufender Besuch endet
    assert (await send("update", guest=gid, **{"from": day(3)}))["success"]
    assert not hub.visits and ctrl.plan()[2] != "guest"


async def test_ankunft_anmelden(hass, home, hass_client_no_auth, freezer, pushes):
    hub, ctrl, *_ = home
    freezer.move_to(dt_util.as_utc(dt_util.start_of_local_day() + timedelta(days=1, hours=10)))
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub)
    await guest.async_update(hass, hub.entry.entry_id, gid, push=["heat"])

    async def act(status=200, **body):
        guest._RATE.clear()
        resp = await client.post(ACTION, headers=_head(token), json=body)
        assert resp.status == status, body
        return await resp.json()

    plan = {"action": "plan", "day": "today", "time": "18:00", "for": "evening"}
    for bad in ({"time": "09:00"}, {"time": "25:00"}, {"time": 18}, {"time": "18:00+05:00"}, {"day": "monday"}, {"for": "ever"}):
        await act(400, **{**plan, **bad})
    data = await act(**plan)
    assert data["plan"] and not data["visit_until"] and ctrl.plan()[2] != "guest"
    at, until = hub.visit_plans[gid]
    assert dt_util.as_local(at).hour == 18 and dt_util.as_local(until).hour == 22
    with patch.object(type(ctrl), "room_temperature", 16.0), patch.object(ctrl.heatup, "minutes_needed", return_value=60):
        assert hub.plan_start(gid) == at - timedelta(minutes=60)
        hub._load_visits(json.loads(json.dumps(hub._stored()["visits"])))  # Neustart
        freezer.move_to(at - timedelta(minutes=61))
        hub.expire_visits()
        assert not hub.visits
        freezer.move_to(at - timedelta(minutes=59))
        hub.expire_visits()
    assert ctrl.plan()[2] == "guest" and hub.visits[gid] == until and not hub.visit_plans
    await hass.async_block_till_done()
    assert len([p for p in pushes if "Gast heizt" in p]) == 1
    # morgen, dann abgesagt; gesperrt nimmt die Anmeldung mit
    tomorrow = {**plan, "day": "tomorrow", "time": "00:30", "for": "hours"}
    assert (await act(**tomorrow))["plan"]
    assert (await act(action="unplan"))["plan"] is None
    await act(**tomorrow)
    await guest.async_update(hass, hub.entry.entry_id, gid, mode="view")
    assert not hub.visit_plans and not hub.visits
    await act(403, **tomorrow)


async def test_verpasste_ankunft(hass, home, freezer):
    """Home Assistant war aus: kommt es noch während des Besuchs zurück, wird geheizt, sonst verworfen."""
    hub, *_ = home
    gid, _ = await _grant(hass, hub)
    now = dt_util.utcnow()
    hub.visit_plans[gid] = (now - timedelta(hours=1), now + timedelta(hours=1))
    hub.expire_visits()
    assert hub.visits[gid] == now + timedelta(hours=1)
    hub.end_visit(gid)
    hub.visit_plans[gid] = (now - timedelta(hours=3), now - timedelta(hours=1))
    hub.expire_visits()
    assert not hub.visits and not hub.visit_plans


async def test_verlauf_nur_bei_alles(hass, home, hass_client_no_auth):
    hub, ctrl, *_ = home
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub, "view")
    url, now = guest.PAGE_URL + "/history", dt_util.utcnow()
    assert (await client.get(url, headers=_head("x" * 22))).status == 404
    assert (await client.get(url, headers=_head(token))).status == 403
    await guest.async_update(hass, hub.entry.entry_id, gid, show="all")
    ctrl.series.clear()
    for minutes, value in ((1600, 10.0), (120, 18.0), (60, 19.0), (1, 20.0)):
        ctrl.series.maybe_add(now - timedelta(minutes=minutes), current=value, target=21, setpoint=21, valve=0, action="i")
    data = (await (await client.get(url, headers=_head(token))).json())["rooms"]
    assert data == {ctrl.entry.entry_id: {"t": [120, 60, 1], "v": [18.0, 19.0, 20.0]}}  # älter als 24 h fehlt
    await guest.async_update(hass, hub.entry.entry_id, gid, rooms=["anderer"])
    assert (await (await client.get(url, headers=_head(token))).json())["rooms"] == {}


async def test_nur_ausgewaehlte_raeume(hass, home, hass_client_no_auth, hass_ws_client):
    """Ein Zugang für einen anderen Raum sieht und stellt das Bad nicht – auch nicht über einen Besuch mit Dauer."""
    hub, ctrl, _other, foreign = home
    eid = ctrl.entry.entry_id
    client = await hass_client_no_auth()
    ws = await hass_ws_client(hass)
    day = (dt_util.now() + timedelta(days=7)).date().isoformat()

    async def send(kind, **msg):
        await ws.send_json_auto_id({"type": f"raumklima/guest/{kind}", "home": hub.entry.entry_id, **msg})
        return await ws.receive_json()

    listing = (await send("list"))["result"]
    assert [r["id"] for r in listing["rooms"]] == list(hub.rooms)
    for bad in ([], ["gibtsnicht"], [foreign.entry_id]):  # leer, unbekannt, aus einer anderen Wohnung
        assert not (await send("create", name="A", mode="control", until=day, rooms=bad))["success"]
    made = (await send("create", name="A", mode="control", until=day, rooms=[eid]))["result"]
    gid, token = made["id"], guest._grants(hass)[made["id"]]["key"]

    async def act(**body):
        guest._RATE.clear()
        resp = await client.post(ACTION, headers=_head(token), json=body)
        return resp.status, await resp.json()

    status, data = await act(action="arrive", **{"for": "hours"})
    assert status == 200 and [r["id"] for r in data["rooms"]] == [eid] and data["visit_whole"]
    assert ctrl.plan()[2] == "guest"
    assert not hub.guests_here  # die übrige Wohnung bleibt abgesenkt
    # Freigabe entzogen (als wäre nur noch ein anderer Raum erlaubt): wirkt sofort
    assert await guest.async_update(hass, hub.entry.entry_id, gid, rooms=["anderer"])
    assert ctrl.plan()[2] != "guest"
    _broken(hub, ctrl)
    await guest.async_update(hass, hub.entry.entry_id, gid, tasks=True)
    data = await (await client.get(DATA, headers=_head(token))).json()
    assert data["rooms"] == [] and data["tasks"] == []
    assert (await act(action="temperature", room=eid, value=20))[0] == 400
    ctrl.config["dehumidifier_entity"] = "switch.trockner"
    hass.states.async_set("switch.trockner", "off")
    assert (await act(action="dryer", room=eid, on=True))[0] == 400
    with patch.object(type(hub), "notify") as push:
        await act(action="done", task=guest_tasks.open_tasks(hub)[0]["id"])
        push.assert_not_called()
    # andere Änderungen lassen die Auswahl in Ruhe, null heißt wieder „alle“
    assert guest._grants(hass)[gid]["rooms"] == ["anderer"]
    assert (await send("update", guest=gid, rooms=None))["success"]
    assert ctrl.plan()[2] == "guest" and hub.guests_here


async def test_stummer_fuehler_sofort_sichtbar(hass, home, freezer):
    """Nicht erst nach einer Stunde – und die Seite behauptet nie, es laufe alles, solange Werte fehlen."""
    hub, ctrl, *_ = home
    gid, _ = await _grant(hass, hub, "view")
    await guest.async_update(hass, hub.entry.entry_id, gid, tasks=True)

    def look():
        hub.insights.issues.clear()  # die stündliche Prüfung hat noch nichts gemeldet
        data = guest.payload(gid, guest._grants(hass)[gid], hub)
        return data["rooms"][0]["silent"], [t["type"] for t in data["tasks"]]

    assert look() == ([], [])
    hass.states.async_set(SENSOR, "unavailable")
    assert look() == (["sensor"], [])
    freezer.tick(timedelta(minutes=6))
    assert look() == (["sensor"], ["sensor"])
    guest_tasks.mark_done(guest._grants(hass)[gid], guest_tasks.open_tasks(hub)[0])
    assert guest.list_grants(hass, hub.entry.entry_id)[0]["done"][0]["fixed"] is False
    hass.states.async_set(SENSOR, "unknown")  # Neustart: Zeit beginnt neu, behoben ist es trotzdem nicht
    assert look() == (["sensor"], [])
    assert guest.list_grants(hass, hub.entry.entry_id)[0]["done"][0]["fixed"] is False
    hass.states.async_set(SENSOR, "19.5")
    assert look() == ([], [])
    assert guest.list_grants(hass, hub.entry.entry_id)[0]["done"][0]["fixed"] is True


async def test_erledigt_meldet_genau_einmal(hass, home, hass_client_no_auth, freezer):
    hub, ctrl, *_ = home
    client = await hass_client_no_auth()
    _broken(hub, ctrl)
    gid, token = await _grant(hass, hub, "view")
    await guest.async_update(hass, hub.entry.entry_id, gid, tasks=True)
    tid = next(t["id"] for t in guest_tasks.open_tasks(hub) if t["type"] == "sensor")
    with patch.object(type(hub), "notify") as push:
        for _ in range(3):
            resp = await client.post(ACTION, headers=_head(token), json={"action": "done", "task": tid})
            assert resp.status == 200
        for bad in ("x", None, 5, ["a"], {"a": 1}):
            assert (await client.post(ACTION, headers=_head(token), json={"action": "done", "task": bad})).status == 200
        push.assert_called_once()
        assert "Gast" not in str(push.call_args.args[2]).replace("Gast-Link", "").replace("Gastzugang", "")  # kein Name
    assert next(t for t in (await resp.json())["tasks"] if t["id"] == tid)["done"] is True
    done = guest.list_grants(hass, hub.entry.entry_id)[0]["done"]
    assert len(done) == 1 and done[0]["fixed"] is False
    freezer.tick(timedelta(hours=25))
    _broken(hub, ctrl)
    # direkt statt per HTTP: nach dem Zeitsprung prüft der Hintergrund-Takt die Räume sofort neu
    tasks = guest.payload(gid, guest._grants(hass)[gid], hub)["tasks"]
    assert next(t for t in tasks if t["id"] == tid)["done"] is False  # hat nicht geholfen: wieder offen
    hub.insights.issues.clear()
    assert guest.list_grants(hass, hub.entry.entry_id)[0]["done"][0]["fixed"] is True


async def test_rechte_nachtraeglich_aendern(hass, home, hass_client_no_auth, hass_ws_client):
    """Derselbe Link: erst nur ansehen, dann heizen, dann wieder nicht – der Besuch endet sofort."""
    hub, ctrl, *_ = home
    client = await hass_client_no_auth()
    ws = await hass_ws_client(hass)
    gid, token = await _grant(hass, hub, "view")
    arrive = {"action": "arrive", "for": "hours"}

    async def update(**changes):
        await ws.send_json_auto_id({"type": "raumklima/guest/update", "home": hub.entry.entry_id, "guest": gid, **changes})
        return (await ws.receive_json())["success"]

    assert (await client.post(ACTION, headers=_head(token), json=arrive)).status == 403
    assert await update(mode="control")
    assert (await client.post(ACTION, headers=_head(token), json=arrive)).status == 200
    assert ctrl.plan()[2] == "guest"
    assert await update(mode="view")
    assert ctrl.plan()[2] != "guest" and not hub.visits
    assert (await client.post(ACTION, headers=_head(token), json=arrive)).status == 403
    assert not await update(mode="admin")
    assert not await guest.async_update(hass, "andere", gid, mode="control")


async def test_rechte_entzogen_waehrend_offener_anfrage(hass, home, hass_client_no_auth):
    hub, *_ = home
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub)

    async def slow():
        yield b'{"action":'
        await asyncio.sleep(0.05)
        await guest.async_update(hass, hub.entry.entry_id, gid, mode="view")
        yield b'"arrive","for":"morning"}'

    assert (await client.post(ACTION, headers=_head(token), data=slow())).status == 403
    assert not hub.visits


async def test_zeigt_zustand_und_naechste_heizzeit(hass, home, hass_client_no_auth, freezer):
    """Fenster, Heizstatus, Ziel und nächste Heizzeit – bei Abwesenheit als pausiert markiert."""
    hub, ctrl, *_ = home
    client = await hass_client_no_auth()
    _gid, token = await _grant(hass, hub, "view")
    await guest.async_update(hass, hub.entry.entry_id, _gid, show="all")

    async def room():
        return (await (await client.get(DATA, headers=_head(token))).json())["rooms"][0]

    first = await room()
    assert first["target"] == ctrl.plan()[1] and first["next"] is None and first["status"] in ("heating", "ok")
    start = dt_util.now() + timedelta(hours=3)
    ctrl.config["schedules"] = [{"start": start.strftime("%H:%M"), "end": (start + timedelta(hours=1)).strftime("%H:%M"), "temperature": 21.5, "days": []}]
    nxt = (await room())["next"]
    assert nxt["target"] == 21.5 and nxt["paused"] is False
    hass.states.async_set("zone.home", "0", {"latitude": 52.5, "longitude": 13.4, "radius": 100})
    hass.states.async_set("person.b", "not_home", {"latitude": 53.5, "longitude": 10.0})
    hub.config.update(residents=["person.b"], zone="zone.home")
    hub.set_vacation(True)
    away = await room()
    assert away["next"]["paused"] is True and away["target"] == ctrl.plan()[1]
    await ctrl.async_set_hvac_on(False)
    off = await room()
    assert off["status"] == "off" and "target" not in off and off["next"] is None


async def test_anzeige_in_stufen(hass, home, hass_client_no_auth):
    """„Wenig“ und „mittel“ verraten nicht, dass die Wohnung abgesenkt ist – der Server schickt es nicht."""
    hub, ctrl, *_ = home
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub)
    hub.set_vacation(True)
    hass.states.async_set("zone.home", "0", {"latitude": 52.5, "longitude": 13.4, "radius": 100})
    hass.states.async_set("person.b", "not_home", {"latitude": 53.5, "longitude": 10.0})
    hub.config.update(residents=["person.b"], zone="zone.home")
    hub.set_vacation(True)

    async def look(show=None):
        if show:
            assert await guest.async_update(hass, hub.entry.entry_id, gid, show=show)
        return await (await client.get(DATA, headers=_head(token))).json()

    knobs = {"start", "min", "max", "adjust"}
    base = {"id", "name", "temperature", "window", "contact", "silent"} | knobs
    with patch("custom_components.raumklima.guest._room_status", return_value="lowered"):
        assert guest.list_grants(hass, hub.entry.entry_id)[0]["show"] == "medium"
        assert set((await look())["rooms"][0]) == base | {"humidity", "dryer", "fits"}
        little = await look("little")
        assert little["rooms"][0]["start"] == ctrl.comfort_temp
        assert set(little["rooms"][0]) == base and little["outdoor"] is None
        full = (await look("all"))["rooms"][0]
        assert full["status"] == "lowered" and set(full) == base | {"humidity", "dryer", "status", "next", "target", "fits"}
    with patch("custom_components.raumklima.guest._room_status", return_value="heating"):
        assert (await look("medium"))["rooms"][0]["status"] == "heating"
        assert "status" not in (await look("little"))["rooms"][0]
    # wer heizen darf, sieht während des eigenen Besuchs Ziel und Knöpfe
    room = (await (await client.post(ACTION, headers=_head(token), json={"action": "arrive", "for": "hours"})).json())["rooms"][0]
    assert room["adjust"] and room["target"] == ctrl.comfort_temp and "next" not in room
    assert not await guest.async_update(hass, hub.entry.entry_id, gid, show="secret")


async def test_zugriffe_nur_wenn_eingeschaltet(hass, home, hass_client_no_auth, freezer):
    hub, *_ = home
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub)

    async def look():
        return await (await client.get(DATA, headers=_head(token))).json()

    def seen():
        return [x["what"] for x in guest.list_grants(hass, hub.entry.entry_id)[0]["seen"]]

    assert (await look())["logged"] is False
    assert seen() == [] and "seen" not in guest._grants(hass)[gid]
    await guest.async_update(hass, hub.entry.entry_id, gid, log=True)
    for _ in range(3):  # die Seite fragt laufend nach: zählt einmal
        assert (await look())["logged"] is True  # und der Gast erfährt es
    assert seen() == ["open"]
    await client.get(PAGE)  # Link-Vorschau eines Messengers: kein Schlüssel, kein Eintrag
    await client.get(DATA, headers=_head("A" * 22))
    await client.post(ACTION, headers=_head(token), json={"action": "arrive", "for": "hours"})
    await client.post(ACTION, headers=_head(token), json={"action": "leave"})
    assert seen() == ["stop", "heat", "open"]
    freezer.tick(guest.guest_events.LOG_GAP + 1)
    await look()
    assert seen()[0] == "open" and len(seen()) == 4
    assert set(guest._grants(hass)[gid]["seen"][0]) == {"at", "what"}  # keine Adresse, kein Gerät
    freezer.tick(timedelta(days=guest.guest_events.LOG_DAYS, hours=1))
    guest._grants(hass)[gid]["until"] = (dt_util.utcnow() + timedelta(days=1)).isoformat()
    await look()
    assert seen() == ["open"]  # Älteres ist weg
    await guest.async_update(hass, hub.entry.entry_id, gid, log=False)
    assert seen() == [] and "seen" not in guest._grants(hass)[gid]


IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1"
WINDOWS = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36 Edg/143.0.0.0"


async def test_geraeteliste_und_meldung_bei_neuem_geraet(hass, home, hass_client_no_auth, pushes, freezer):
    hub, *_ = home
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub)
    eid = hub.entry.entry_id

    async def look(device, agent=IPHONE):
        resp = await client.get(DATA, headers={**_head(token), guest.guest_devices.HEADER: device, "User-Agent": agent})
        await hass.async_block_till_done()
        return await resp.json()

    def row():
        return guest.list_grants(hass, eid)[0]

    # Aus: nichts wird gespeichert, auch wenn eine Kennung mitkommt
    assert (await look("a" * 32))["track"] is False
    assert row()["devices"] == [] and "devices" not in guest._grants(hass)[gid]

    await guest.async_update(hass, eid, gid, push=["device"])
    assert row()["track"] is True  # die Meldung braucht die Liste
    for _ in range(3):
        assert (await look("a" * 32 + "t"))["track"] is True
    assert pushes == []  # das erste Gerät ist der Gast selbst
    freezer.tick(guest.guest_events.LOG_GAP + 1)
    await look("a" * 32 + "t")
    assert [(d["kind"], d["browser"], d["count"]) for d in row()["devices"]] == [("iphone", "safari", 2)]

    freezer.tick(60)
    await look("b" * 32, WINDOWS)
    assert len(pushes) == 1 and "Edge" in pushes[0]
    assert [d["kind"] for d in row()["devices"]] == ["windows", "iphone"]
    raw = json.dumps(guest._grants(hass)[gid]["devices"])
    assert "Mozilla" not in raw and "a" * 32 not in raw and "127.0.0.1" not in raw
    assert "id" not in row()["devices"][0]

    # Unsinn und Flut: keine Einträge, kein endloses Melden
    for bad in ("", "x" * 32, "A" * 32, "a" * 500, "<b>"):
        await look(bad)
    for n in range(30):
        await look(f"{n:032x}")
    assert len(row()["devices"]) == guest.guest_devices.NEW_PER_HOUR
    assert len(pushes) == guest.guest_devices.NEW_PER_HOUR - 1

    await guest.async_renew(hass, eid, gid)
    assert row()["devices"] == [] and row()["track"] is True
    await guest.async_update(hass, eid, gid, track=False)
    assert row()["track"] is False and row()["push"] == [] and "devices" not in guest._grants(hass)[gid]


@pytest.mark.parametrize(
    ("agent", "touch", "kind", "browser"),
    [
        (IPHONE, True, "iphone", "safari"),
        (WINDOWS, False, "windows", "edge"),
        ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Version/18.5 Safari/605.1.15", True, "ipad", "safari"),
        ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Version/18.5 Safari/605.1.15", False, "mac", "safari"),
        ("Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 SamsungBrowser/28.0 Chrome/130.0.0.0 Mobile Safari/537.36", True, "phone", "samsung"),
        ("Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 Chrome/143.0.0.0 Safari/537.36", True, "tablet", "chrome"),
        ("Mozilla/5.0 (X11; Linux x86_64; rv:140.0) Gecko/20100101 Firefox/140.0", False, "linux", "firefox"),
        ("", False, "other", ""),
    ],
)
def test_geraeteart(agent, touch, kind, browser):
    assert (guest.guest_devices.kind_of(agent, touch), guest.guest_devices.browser_of(agent)) == (kind, browser)


async def test_da_ohne_heizen(hass, home, hass_client_no_auth, pushes, freezer):
    hub, ctrl, *_ = home
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub)
    await guest.async_update(hass, hub.entry.entry_id, gid, log=True)

    async def here():
        resp = await client.post(ACTION, headers=_head(token), json={"action": "here"})
        await hass.async_block_till_done()
        return resp.status, await resp.json()

    before = ctrl.peek_plan()
    status, data = await here()
    assert status == 200 and data["here"] is True and data["visit_until"] is None
    assert hub.active_visits() == {} and not hub.whole_visit and ctrl.peek_plan() == before  # nichts verstellt
    await here()
    assert len(pushes) == 1 and "in der Wohnung" in pushes[0]
    assert guest.list_grants(hass, hub.entry.entry_id)[0]["seen"][0]["what"] == "here"
    freezer.tick(timedelta(hours=12, minutes=1))
    assert (await (await client.get(DATA, headers=_head(token))).json())["here"] is False
    _gid, viewer = await _grant(hass, hub, "view")
    assert (await client.post(ACTION, headers=_head(viewer), json={"action": "here"})).status == 403


async def test_geht_gerade_nicht_ortsangabe_und_geht_wieder(hass, home, hass_client_no_auth, pushes, freezer):
    hub, ctrl, *_ = home
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub, "view")  # auch ohne Heizrecht
    room = ctrl.entry.entry_id

    async def act(**body):
        guest._RATE.clear()
        resp = await client.post(ACTION, headers=_head(token), json=body)
        await hass.async_block_till_done()
        return resp.status, await resp.json()

    hass.states.async_set(SENSOR, "unavailable")
    await guest.async_set_hint(hass, room, " Auf dem <Kühlschrank>, 2× AAA ")
    data = guest.payload(gid, guest._grants(hass)[gid], hub)
    assert "hint" not in data["rooms"][0] and data["fixed"] == []  # ohne „Störungen zeigen“ keine Ortsangabe
    assert (await act(action="stuck", task="x", text="y"))[0] == 403
    await guest.async_update(hass, hub.entry.entry_id, gid, tasks=True)
    assert guest.payload(gid, guest._grants(hass)[gid], hub)["rooms"][0]["hint"] == "Auf dem (Kühlschrank), 2× AAA"
    freezer.tick(timedelta(minutes=6))
    task = guest.payload(gid, guest._grants(hass)[gid], hub)["tasks"][0]
    assert task["type"] == "sensor" and task["hint"].startswith("Auf dem") and task["stuck"] is False

    status, data = await act(action="stuck", task=task["id"], text="Keine  Batterie {{ x }}")
    assert status == 200 and data["tasks"][0]["stuck"] is True and data["tasks"][0]["done"] is False
    assert len(pushes) == 1 and "Keine Batterie (( x ))" in pushes[0]
    assert "Keine Batterie" not in json.dumps(hub.log.entries, default=str)
    assert guest.list_grants(hass, hub.entry.entry_id)[0]["stuck"][0]["text"] == "Keine Batterie (( x ))"
    codes = [(await act(action="stuck", task=task["id"], text=str(n)))[0] for n in range(6)]
    assert codes.count(200) == guest.guest_events.TEXTS_PER_HOUR - 1 and codes[-1] == 429

    _, data = await act(action="done", task=task["id"])
    assert data["tasks"][0]["done"] is True and data["tasks"][0]["stuck"] is False and data["fixed"] == []
    hass.states.async_set(SENSOR, "19.5")
    data = guest.payload(gid, guest._grants(hass)[gid], hub)
    assert data["tasks"] == [] and data["fixed"] == [{"room": data["rooms"][0]["name"], "type": "sensor"}]
    freezer.tick(timedelta(hours=25))
    assert guest.payload(gid, guest._grants(hass)[gid], hub)["fixed"] == []
    await guest.async_set_hint(hass, room, "")
    assert guest.hints(hass) == {}


async def test_seitenkennung_steht_in_den_daten(hass, home, hass_client_no_auth):
    hub, *_ = home
    client = await hass_client_no_auth()
    _gid, token = await _grant(hass, hub)
    data = await (await client.get(DATA, headers=_head(token))).json()
    assert len(data["page"]) == 12


async def test_ortsangabe_nur_fuer_eigene_raeume(hass, home, hass_ws_client):
    _hub, ctrl, *_ = home
    ws = await hass_ws_client(hass)
    await ws.send_json({"id": 1, "type": "raumklima/guest/hint", "room": ctrl.entry.entry_id, "text": "Regal"})
    assert (await ws.receive_json())["success"]
    await ws.send_json({"id": 2, "type": "raumklima/guest/list"})
    assert (await ws.receive_json())["result"]["rooms"][0]["hint"] == "Regal"
    await ws.send_json({"id": 3, "type": "raumklima/guest/hint", "room": "fremd", "text": "x"})
    assert not (await ws.receive_json())["success"]


async def test_verlaengern_nur_waehrend_des_besuchs(hass, home, hass_client_no_auth, freezer):
    hub, ctrl, *_ = home
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub)

    async def act(**body):
        guest._RATE.clear()
        return await (await client.post(ACTION, headers=_head(token), json=body)).json()

    data = await act(action="extend")
    assert data["extend"] is False and hub.active_visits() == {}  # Verlängern startet nie von selbst das Heizen
    data = await act(action="temperature", room=ctrl.entry.entry_id, value=20)
    assert data["extend"] is True
    before = hub.active_visits()[gid]
    data = await act(action="extend")
    assert hub.active_visits()[gid] == before + timedelta(hours=2)
    assert data["visit_whole"] is False  # weiter nur dieser Raum
    for _ in range(80):
        data = await act(action="extend")
    assert data["extend"] is False and data["visit_until"] == guest._grants(hass)[gid]["until"]


async def test_warm_gegen_und_lueften(hass, home):
    hub, ctrl, *_ = home
    gid, _token = await _grant(hass, hub)
    grant = guest._grants(hass)[gid]
    hub.start_visit(gid, dt_util.utcnow() + timedelta(hours=2))

    def room():
        return guest.payload(gid, grant, hub)["rooms"][0]

    with patch.object(type(ctrl), "hvac_action", "heating"), patch.object(type(ctrl), "peek_plan", lambda self: (True, 23.0, "guest")):
        with patch.object(ctrl.heatup, "minutes_needed", lambda deficit, outdoor: None):
            assert "warm_at" not in room()  # noch nichts gelernt: lieber keine Angabe
        with patch.object(ctrl.heatup, "minutes_needed", lambda deficit, outdoor: 40):
            left = dt_util.parse_datetime(room()["warm_at"]) - dt_util.utcnow()
            assert timedelta(minutes=39) < left <= timedelta(minutes=40)
    assert "air" not in room()
    ctrl.vent.state = "please_open"
    assert room()["air"] == ctrl.vent.duration
    grant["show"] = "little"
    assert "air" not in room()


async def test_antwort_an_den_gast(hass, home, hass_client_no_auth, hass_ws_client):
    hub, *_ = home
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub, "view")
    ws = await hass_ws_client(hass)

    async def reply(num, text):
        await ws.send_json({"id": num, "type": "raumklima/guest/reply", "guest": gid, "text": text})
        return (await ws.receive_json())["success"]

    assert not await reply(1, "hallo")  # Schreiben ist aus
    await guest.async_update(hass, hub.entry.entry_id, gid, write=True)
    await client.post(ACTION, headers=_head(token), json={"action": "message", "text": "Wo sind Batterien?"})
    assert await reply(2, "Im Flur <links>")
    data = await (await client.get(DATA, headers=_head(token))).json()
    assert data["replies"] == ["Im Flur (links)"] and [m["me"] for m in data["chat"]] == [False, True]
    data = await (await client.post(ACTION, headers=_head(token), json={"action": "read"})).json()
    assert data["replies"] == [] and len(data["chat"]) == 2
    assert guest.list_grants(hass, hub.entry.entry_id)[0]["inbox"][0]["read"] is True


async def test_zusammenfassung_statt_heizen_aus(hass, home, hass_client_no_auth, pushes, freezer):
    hub, ctrl, *_ = home
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub)
    await guest.async_update(hass, hub.entry.entry_id, gid, push=["stop", "summary"], tasks=True)

    async def act(**body):
        guest._RATE.clear()
        await client.post(ACTION, headers=_head(token), json=body)
        await hass.async_block_till_done()

    await act(action="arrive", **{"for": "morning"})
    hass.states.async_set(SENSOR, "unavailable")
    freezer.tick(timedelta(minutes=70))
    await act(action="done", task=guest_tasks.open_tasks(hub)[0]["id"])
    pushes.clear()
    freezer.tick(timedelta(minutes=5))
    await act(action="leave")
    assert len(pushes) == 1 and "1:15" in pushes[0] and "Temperaturfühler" in pushes[0] and "beendet" in pushes[0]
    # von selbst abgelaufen
    await act(action="arrive", **{"for": "hours"})
    freezer.tick(timedelta(hours=2, minutes=1))
    hub.expire_visits()
    await hass.async_block_till_done()
    assert len(pushes) == 2 and "2:01" in pushes[1] and "Erledigt" not in pushes[1]
    assert hub.visit_since == {}


async def test_symbol_ohne_anmeldung(hass, home, hass_client_no_auth):
    client = await hass_client_no_auth()
    resp = await client.get("/api/rk/icon.png")
    assert resp.status == 200 and resp.content_type == "image/png" and (await resp.read())[:4] == b"\x89PNG"


async def test_version_nur_mit_link(hass, home, hass_client_no_auth):
    from custom_components.raumklima.const import VERSION

    hub, *_ = home
    client = await hass_client_no_auth()
    _gid, token = await _grant(hass, hub)
    assert (await (await client.get(DATA, headers=_head(token))).json())["version"] == VERSION
    assert VERSION not in await (await client.get(PAGE)).text()


async def test_ansicht_als_gast_loest_nichts_aus(hass, home, hass_client_no_auth, pushes):
    hub, *_ = home
    client = await hass_client_no_auth()
    gid, _token = await _grant(hass, hub)
    eid = hub.entry.entry_id
    await guest.async_update(hass, eid, gid, push=["open", "device"], log=True, write=True, blocked=True)
    head = {**_head(guest.preview_token(hass, eid, gid)), guest.guest_devices.HEADER: "a" * 32}
    data = await (await client.get(DATA, headers=head)).json()  # auch gesperrt ansehbar
    assert data["preview"] is True and data["track"] is False
    for body in ({"action": "arrive", "for": "hours"}, {"action": "message", "text": "x"}, {"action": "here"}):
        resp = await client.post(ACTION, headers=head, json=body)
        assert resp.status == 403 and (await resp.json())["error"] == "preview"
    await hass.async_block_till_done()
    row = guest.list_grants(hass, eid)[0]
    assert pushes == [] and row["seen"] == [] and row["devices"] == [] and row["inbox"] == [] and hub.active_visits() == {}
    assert guest.preview_token(hass, "fremd", gid) is None


async def test_ansicht_laeuft_ab(hass, home, hass_client_no_auth, freezer):
    hub, *_ = home
    client = await hass_client_no_auth()
    gid, _token = await _grant(hass, hub)
    head = _head(guest.preview_token(hass, hub.entry.entry_id, gid))
    assert (await client.get(DATA, headers=head)).status == 200
    freezer.tick(timedelta(minutes=guest.PREVIEW_MINUTES, seconds=1))
    assert (await client.get(DATA, headers=head)).status == 404


async def test_fenster_nach_dem_besuch(hass, home, hass_client_no_auth, pushes, freezer):
    hub, ctrl, *_ = home
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub)
    await guest.async_update(hass, hub.entry.entry_id, gid, push=["window"])
    hass.services.async_register("notify", "x", lambda call: None)  # beim Vorspulen nimmt der Raum alte Hinweise zurück

    async def act(**body):
        guest._RATE.clear()
        await client.post(ACTION, headers=_head(token), json=body)

    def sent():  # die Gesundheitsprüfung darf währenddessen eigenes melden
        return [p for p in pushes if "Noch offen" in p]

    async def later(minutes):
        freezer.tick(timedelta(minutes=minutes))
        hub.expire_visits()
        await hass.async_block_till_done()

    with patch.object(type(ctrl), "window_open", True):
        await act(action="leave")
        await later(50)
        assert sent() == []
        await later(11)
        assert len(sent()) == 1
        await later(120)
        assert len(sent()) == 1  # nur einmal
        await act(action="leave")
        await act(action="arrive", **{"for": "morning"})  # wieder da: keine Meldung
        await later(61)
        assert len(sent()) == 1
    await act(action="leave")
    await later(61)
    assert len(sent()) == 1  # alles zu


async def test_checkliste(hass, home, hass_client_no_auth, freezer):
    hub, *_ = home
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub, "view")
    eid = hub.entry.entry_id
    await guest.async_set_checklist(hass, eid, ["Müll", " Müll ", "", "Wasser <ab>"])
    assert guest.checklist(hass, eid) == ["Müll", "Wasser (ab)"]

    async def act(**body):
        resp = await client.post(ACTION, headers=_head(token), json=body)
        return resp.status, await resp.json()

    assert (await act(action="check", item="Müll", on=True))[0] == 400  # für diesen Gast nicht eingeschaltet
    await guest.async_update(hass, eid, gid, check=True)
    status, data = await act(action="check", item="Müll", on=True)
    assert status == 200 and data["checks"] == [{"text": "Müll", "done": True}, {"text": "Wasser (ab)", "done": False}]
    for bad in ({"item": "fremd", "on": True}, {"item": ["Müll"], "on": True}, {"item": "Müll", "on": 1}):
        assert (await act(action="check", **bad))[0] == 400
    assert (await act(action="check", item="Müll", on=False))[1]["checks"][0]["done"] is False
    await act(action="check", item="Müll", on=True)
    freezer.tick(timedelta(hours=25))
    assert not guest.list_grants(hass, eid)[0]["checked"][0]["done"]


async def test_laenger_bitte(hass, home, hass_client_no_auth, pushes):
    hub, *_ = home
    client = await hass_client_no_auth()
    eid = hub.entry.entry_id
    gid, token = await _grant(hass, hub, "view", days=30)
    grant = guest._grants(hass)[gid]
    from homeassistant.components.persistent_notification import _async_get_or_create_notifications

    notes = _async_get_or_create_notifications(hass)

    async def ask():
        guest._RATE.clear()
        data = await (await client.post(ACTION, headers=_head(token), json={"action": "longer"})).json()
        await hass.async_block_till_done()
        return data["longer"]

    assert await ask() is None and pushes == []  # noch lange gültig
    await guest.async_update(hass, eid, gid, until=dt_util.utcnow() + timedelta(days=3))
    assert await ask() == "asked" and await ask() == "asked"
    assert len(pushes) == 1 and len(notes) == 1 and guest.list_grants(hass, eid)[0]["wants"]
    await guest.async_update(hass, eid, gid, until=dt_util.utcnow() + timedelta(days=5))
    assert notes == {} and "wants" not in grant
    assert await ask() == "asked"
    await guest.async_update(hass, eid, gid, longer=False)
    assert notes == {} and await ask() is None and len(pushes) == 2  # abgelehnt: nicht noch einmal
    await guest.async_update(hass, eid, gid, until=dt_util.utcnow() + timedelta(days=6))
    assert await ask() == "asked" and len(notes) == 1
    await guest.async_delete(hass, eid, gid)
    assert notes == {}


async def test_foto_nur_bei_stoerung_und_ohne_aufnahmedaten(hass, home, hass_client_no_auth, hass_ws_client):
    import base64
    import io

    from PIL import Image

    hub, ctrl, *_ = home
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub, "view")
    room = ctrl.entry.entry_id
    exif = Image.Exif()
    exif[0x010E] = "GEHEIMER ORT"
    raw = io.BytesIO()
    Image.new("RGB", (2400, 1200), "red").save(raw, "JPEG", exif=exif)
    assert b"GEHEIMER ORT" in raw.getvalue()
    ws = await hass_ws_client(hass)

    async def upload(num, data):
        await ws.send_json({"id": num, "type": "raumklima/guest/photo", "room": room, "data": data})
        return (await ws.receive_json())["success"]

    for num, bad in enumerate(("kein base64", base64.b64encode(b"<svg onload=x>").decode()), 1):
        assert not await upload(num, bad)
    assert await upload(3, base64.b64encode(raw.getvalue()).decode())

    async def photo():
        return await client.get(f"/api/rk/photo/{room}", headers=_head(token))

    hass.states.async_set(SENSOR, "unavailable")
    assert (await photo()).status == 404  # „Störungen zeigen“ ist aus
    await guest.async_update(hass, hub.entry.entry_id, gid, tasks=True)
    assert guest.payload(gid, guest._grants(hass)[gid], hub)["rooms"][0]["photo"]
    resp = await photo()
    body = await resp.read()
    assert resp.status == 200 and resp.content_type == "image/jpeg" and b"GEHEIMER ORT" not in body
    assert max(Image.open(io.BytesIO(body)).size) == 1000
    assert (await client.get(f"/api/rk/photo/{room}", headers=_head("A" * 22))).status == 404
    hass.states.async_set(SENSOR, "20")
    assert (await photo()).status == 404  # nichts ausgefallen
    assert await upload(4, "")
    assert guest.guest_photos.tag(hass, room) == ""


async def test_meldungen_werden_gebuendelt(hass, home, hass_client_no_auth, pushes, freezer):
    from pytest_homeassistant_custom_component.common import async_fire_time_changed

    hub, *_ = home
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub)
    await guest.async_update(hass, hub.entry.entry_id, gid, push=["open", "heat", "device"], write=True)

    async def flush():
        freezer.tick(timedelta(seconds=91))
        async_fire_time_changed(hass)
        await hass.async_block_till_done()

    with patch.object(guest.guest_events, "BUNDLE_SECONDS", 90):
        await client.get(DATA, headers=_head(token))
        await client.post(ACTION, headers=_head(token), json={"action": "arrive", "for": "hours"})
        await hass.async_block_till_done()
        assert pushes == []
        await client.post(ACTION, headers=_head(token), json={"action": "message", "text": "Hallo"})
        await hass.async_block_till_done()
        assert len(pushes) == 1 and "Hallo" in pushes[0]  # Worte des Gastes warten nicht
        await flush()
        assert len(pushes) == 2 and pushes[1].count("\n") == 1 and "geöffnet" in pushes[1] and "heizt bis" in pushes[1]
        await flush()
        assert len(pushes) == 2
        guest.guest_events.seen_anew(gid)
        await client.get(DATA, headers=_head(token))
        await guest.async_delete(hass, hub.entry.entry_id, gid)  # gelöscht: nichts mehr nachschicken
        await flush()
        assert len(pushes) == 2


async def test_empfaenger_je_gast(hass, home):
    hub, *_ = home
    sent = []
    table = {"notify.mobile_app_a": ["health"], "notify.mobile_app_b": ["report"], "notify.mobile_app_c": ["health"]}

    async def fake(self, target, title, message, data=None):
        sent.append(target)

    gid, _token = await _grant(hass, hub)
    eid, real = hub.entry.entry_id, type(hub).opt
    grant = guest._grants(hass)[gid]
    with patch.object(type(hub), "_async_send", fake), patch.object(type(hub), "opt", lambda self, key, *a: table if key == "recipients" else real(self, key, *a)):
        async def ping():
            sent.clear()
            guest.guest_events.send(hub, grant, "x")
            await hass.async_block_till_done()
            return [t.removeprefix("notify.mobile_app_") for t in sent]

        assert await ping() == ["a", "c"]
        await guest.async_update(hass, eid, gid, to=["notify.mobile_app_b"])
        assert await ping() == ["b"]
        table.pop("notify.mobile_app_b")  # Empfänger entfernt: lieber alle als niemand
        assert await ping() == ["a", "c"]
        await guest.async_update(hass, eid, gid, to=None)
        assert guest.list_grants(hass, eid)[0]["to"] is None
        assert [(p["name"], p["health"]) for p in hub.recipient_choices()] == [("A", True), ("C", True)]


async def test_verlaengern_aus_der_handymeldung(hass, home, hass_client_no_auth, pushes):
    hub, *_ = home
    client = await hass_client_no_auth()
    eid = hub.entry.entry_id
    gid, token = await _grant(hass, hub, "view", days=3)
    grant = guest._grants(hass)[gid]

    async def tap(days, target=None):
        hass.bus.async_fire("mobile_app_notification_action", {"action": f"RAUMKLIMA_GUEST_{target or gid}_{days}"})
        await hass.async_block_till_done()

    async def ask():
        guest._RATE.clear()
        await client.post(ACTION, headers=_head(token), json={"action": "longer"})
        await hass.async_block_till_done()

    before = grant["until"]
    await tap(7)
    assert grant["until"] == before  # niemand hat gefragt
    await ask()
    await tap(99)
    await tap(7, "0" * 16)
    assert grant["until"] == before and grant["wants"]
    await tap(7)
    assert dt_util.parse_datetime(grant["until"]) - dt_util.parse_datetime(before) == timedelta(days=7)
    assert "wants" not in grant and "gilt jetzt bis" in pushes[-1]
    await tap(7)  # zweimal getippt zählt einmal
    assert dt_util.parse_datetime(grant["until"]) - dt_util.parse_datetime(before) == timedelta(days=7)
    await guest.async_update(hass, eid, gid, until=dt_util.utcnow() + timedelta(days=2))
    await ask()
    await tap(0)
    assert "wants" not in grant and grant["refused"] is True


async def test_geraet_steht_im_verlauf(hass, home, hass_client_no_auth, freezer):
    hub, *_ = home
    client = await hass_client_no_auth()
    gid, token = await _grant(hass, hub)
    eid = hub.entry.entry_id
    ipad = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Version/18.5 Safari/605.1.15"

    async def look(device, agent):
        await client.get(DATA, headers={**_head(token), "User-Agent": agent, **({guest.guest_devices.HEADER: device} if device else {})})

    def rows():
        return [(x["what"], (x.get("device") or {}).get("kind")) for x in guest.list_grants(hass, eid)[0]["seen"]]

    await guest.async_update(hass, eid, gid, log=True)
    await look("", IPHONE)
    assert rows() == [("open", None)]  # „Geräte festhalten“ ist aus
    await guest.async_update(hass, eid, gid, track=True)
    freezer.tick(guest.guest_events.LOG_GAP + 1)
    await look("", ipad)  # erster Abruf, der Browser hat noch keine Kennung
    await look("a" * 32 + "t", ipad)
    assert rows() == [("open", "ipad"), ("open", None)]
    freezer.tick(120)
    await look("b" * 32, WINDOWS)  # zweites Gerät kurz danach: eigene Zeile
    await look("b" * 32, WINDOWS)
    await client.post(ACTION, headers={**_head(token), "User-Agent": WINDOWS}, json={"action": "here"})
    assert rows()[:2] == [("here", "windows"), ("open", "windows")] and len(rows()) == 4
    await guest.async_update(hass, eid, gid, track=False)
    assert {kind for _what, kind in rows()} == {None}  # ausgeschaltet: auch im Verlauf weg
