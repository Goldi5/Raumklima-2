"""#137: Mehrere Temperaturfühler in einem Raum – jedes Thermostat regelt nach seinem Fühler."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import async_fire_time_changed

from custom_components.raumklima.room_zones import blend, parse_zones

from .conftest import SENSOR, FakeTrv
from .test_extra_trvs import TRV2, trv2  # noqa: F401 – Fixture
from .test_features import _setup

ZONE = "sensor.esstisch"
ZONE3 = "sensor.kueche"
TEMP = {"unit_of_measurement": "°C", "device_class": "temperature"}


def _set(hass: HomeAssistant, entity: str, value: Any) -> None:
    hass.states.async_set(entity, str(value), TEMP)


def _zones(*pairs: tuple[str, str]) -> list[dict[str, str]]:
    return [{"entity": e, "trv": t} for e, t in pairs]


def test_mischung_ist_schwach_und_begrenzt() -> None:
    assert blend(21.0, []) == 21.0
    assert blend(21.0, [20.0]) == 20.8
    assert blend(22.0, [16.0]) == 21.5, "eine kalte Ecke zieht höchstens 0,5 K"
    assert blend(19.0, [25.0]) == 19.5


def test_liste_wird_gesaeubert() -> None:
    raw = [{"entity": "sensor.a", "trv": "climate.x"}, {"entity": "sensor.a"}, {"entity": "sensor.main"}, {"entity": "light.b"}, "kaputt"]
    assert parse_zones(raw, "sensor.main") == [{"entity": "sensor.a", "trv": "climate.x"}]
    assert parse_zones(None, "sensor.main") == []


async def test_ohne_eintrag_bleibt_alles_gleich(hass: HomeAssistant, trv: FakeTrv, trv2: FakeTrv, sensors) -> None:  # noqa: F811
    _hub, room = await _setup(hass, extra_trvs=[TRV2], calibration_mode="target")
    c = room.runtime_data
    assert c.zones == [] and c.room_temperature == c.current_temperature
    assert c.zone_control(c.current_temperature) == c.current_temperature
    assert c.extra_trvs[0].zone is None
    assert c.extra_trvs[0].room_value == c._ext_value


async def test_warmer_teil_heizt_nicht_fuer_den_kuehlen_mit(hass: HomeAssistant, trv: FakeTrv, trv2: FakeTrv, sensors) -> None:  # noqa: F811
    """Der Fall aus dem Issue: Hauptfühler im kühlen Teil, zweites Thermostat im warmen."""
    _set(hass, SENSOR, 19.0)
    _set(hass, ZONE, 22.0)
    trv.set(current_temperature=19.0)
    trv2.set(current_temperature=22.0)
    opts = {"extra_trvs": [TRV2], "calibration_mode": "target", "comfort_temperature": 21.0}
    _hub, room = await _setup(hass, **opts, room_sensors=_zones((ZONE, TRV2)))
    c = room.runtime_data
    extra = c.extra_trvs[0]
    assert extra.zone == 21.5  # eigener Fühler, höchstens 0,5 K Richtung kühler Teil
    assert trv.setpoint >= 21.0, "der kühle Teil heizt"
    assert trv2.setpoint < 22.0, "Sollwert unter der eigenen Messung: Ventil zu"
    # Gegenprobe: mit nur einem Fühler bekäme das warme Thermostat einen Sollwert über seiner Messung
    c.zones = []
    assert extra.setpoint_for(21.0) > 22.0


async def test_hysterese_je_thermostat(hass: HomeAssistant, trv: FakeTrv, trv2: FakeTrv, sensors) -> None:  # noqa: F811
    _set(hass, SENSOR, 19.0)
    _set(hass, ZONE, 23.0)
    _hub, room = await _setup(hass, extra_trvs=[TRV2], calibration_mode="hysteresis", comfort_temperature=21.0, room_sensors=_zones((ZONE, TRV2)))
    c = room.runtime_data
    extra = c.extra_trvs[0]
    assert trv.setpoint == c.trv_max and trv2.setpoint == extra.tmin
    # Der zweite Teil kühlt aus: nur sein Fühler meldet, das Haupt-Thermostat bleibt, wie es ist
    _set(hass, ZONE, 19.0)
    await hass.async_block_till_done()
    assert trv2.setpoint == extra.tmax
    assert trv.setpoint == c.trv_max


async def test_ausfall_faellt_auf_hauptfuehler_zurueck(hass: HomeAssistant, trv: FakeTrv, trv2: FakeTrv, sensors, freezer) -> None:  # noqa: F811
    _set(hass, SENSOR, 20.0)
    _set(hass, ZONE, 23.0)
    _hub, room = await _setup(hass, extra_trvs=[TRV2], calibration_mode="target", room_sensors=_zones((ZONE, TRV2)))
    c = room.runtime_data
    assert c.room_temperature == 21.5
    hass.states.async_set(ZONE, "unavailable")
    await hass.async_block_till_done()
    assert c.extra_trvs[0].zone is None
    assert c.extra_trvs[0].room_value == 20.0
    assert c.room_temperature == 20.0
    assert c.zone_issues() == [], "kurzer Aussetzer ist keine Meldung wert"
    freezer.tick(timedelta(minutes=31))
    async_fire_time_changed(hass, dt_util.utcnow())
    await hass.async_block_till_done()
    assert [i.code for i in c.zone_issues()] == [f"zone_sensor:{ZONE}"]


async def test_hauptfuehler_faellt_aus_zweiter_regelt_weiter(hass: HomeAssistant, trv: FakeTrv, trv2: FakeTrv, sensors) -> None:  # noqa: F811
    _set(hass, ZONE, 22.0)
    _hub, room = await _setup(hass, extra_trvs=[TRV2], calibration_mode="target", room_sensors=_zones((ZONE, TRV2)))
    c = room.runtime_data
    hass.states.async_set(SENSOR, "unavailable")
    await hass.async_block_till_done()
    assert not c.ext_sensor_ok
    assert c.extra_trvs[0].room_ok and c.extra_trvs[0].zone == 22.0
    assert c.room_temperature == 22.0


async def test_haengender_fuehler_zaehlt_nicht(hass: HomeAssistant, trv: FakeTrv, trv2: FakeTrv, sensors, freezer) -> None:  # noqa: F811
    _set(hass, SENSOR, 20.0)
    _set(hass, ZONE, 18.0)
    trv2.set(current_temperature=18.0)
    _hub, room = await _setup(hass, extra_trvs=[TRV2], calibration_mode="target", room_sensors=_zones((ZONE, TRV2)))
    extra = room.runtime_data.extra_trvs[0]
    freezer.tick(timedelta(hours=3))
    await hass.async_block_till_done()
    assert extra.zone is not None, "ein ruhiger Wert bleibt gültig (Batteriefühler senden nur bei Änderung)"
    trv2.set(current_temperature=22.0)
    await hass.async_block_till_done()
    assert extra.zone is None, "seit 3 h stumm, Thermostat 4 K wärmer: der Fühler hängt"


async def test_fuehler_ohne_zuordnung_nur_im_mittelwert(hass: HomeAssistant, trv: FakeTrv, trv2: FakeTrv, sensors) -> None:  # noqa: F811
    _set(hass, SENSOR, 20.0)
    _set(hass, ZONE3, 22.0)
    _hub, room = await _setup(hass, extra_trvs=[TRV2], calibration_mode="target", room_sensors=_zones((ZONE3, "")))
    c = room.runtime_data
    assert c.room_temperature == 21.0
    assert hass.states.get("climate.bad").attributes["current_temperature"] == pytest.approx(21.0)
    assert c.current_temperature == 20.0, "Lernen und Fenster-Erkennung bleiben beim Hauptfühler"
    assert c.zone_control(20.0) == 20.4
    assert c.extra_trvs[0].zone is None


async def test_frostschutz_nach_der_kaeltesten_stelle(hass: HomeAssistant, trv: FakeTrv, trv2: FakeTrv, sensors) -> None:  # noqa: F811
    _set(hass, SENSOR, 12.0)
    _set(hass, ZONE, 3.0)
    _hub, room = await _setup(hass, extra_trvs=[TRV2], room_sensors=_zones((ZONE, TRV2)))
    c = room.runtime_data
    assert c.coldest_temperature == 3.0
    assert c.settings_summary()["room_sensors"] == [{"entity": ZONE, "trv": TRV2, "value": 3.0}]
