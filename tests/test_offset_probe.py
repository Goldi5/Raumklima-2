"""D#122: „Offset wirkt nicht“ wird je Schritt gemessen, nicht über Stunden (Aufheizen verfälscht)."""

from types import SimpleNamespace

from custom_components.raumklima.room_trv import TrvMixin


class Stub(SimpleNamespace):
    _offset_ineffective = TrvMixin._offset_ineffective

    def log(self, *a, **k):
        self.logged.append(a)


def _step(s, old, new, trv_before, ext, trv_after):
    s.trv_temperature, s._ext_value = trv_before, ext
    s._offset_probe = {"old": old, "new": new, "gap": trv_before - ext, "trv": trv_before}
    s.trv_temperature = trv_after
    return s._offset_ineffective(new)


def _stub():
    return Stub(trv_temperature=None, _ext_value=None, _offset_probe=None, _offset_ref=None, _offset_dead=False, logged=[])


def test_geraet_uebernimmt_offset_kein_alarm() -> None:
    s = _stub()
    # drei Schritte je −1 K, Gerät meldet jeweils ~1 K weniger
    assert not _step(s, 0.0, -1.0, 22.0, 20.0, 21.0)
    assert not _step(s, -1.0, -2.0, 21.2, 20.0, 20.2)
    assert not _step(s, -2.0, -3.0, 20.5, 20.0, 19.6)
    assert not s.logged


def test_ikea_matter_wird_erkannt() -> None:
    s = _stub()
    # Gerät meldet neue Werte, aber ohne den Offset: Abstand bleibt bei ~2 K
    _step(s, 0.0, -1.0, 22.0, 20.0, 22.1)
    _step(s, -1.0, -2.0, 22.1, 20.0, 22.0)
    assert _step(s, -2.0, -3.0, 22.0, 20.0, 22.1)
    assert len(s.logged) == 1


def test_ohne_neuen_messwert_wird_nicht_gewertet() -> None:
    s = _stub()
    s.trv_temperature, s._ext_value = 22.0, 20.0
    s._offset_probe = {"old": 0.0, "new": -1.0, "gap": 2.0, "trv": 22.0}
    assert not s._offset_ineffective(-1.0)
    assert s._offset_probe is not None


# ---------------------------------------------------------------- #140: Fehlalarm trotz Wirkung

# (Offset-Schritt, Änderung Gerät − Raum) aus dem HA-Verlauf im Issue, 01.01.2027
AUFHEIZEN = [
    (2.4, 2.2), (-0.4, 0.6), (-1.6, -1.4), (-1.2, -0.8), (-1.0, -0.2), (-0.4, -0.2),
    (-0.6, -0.6), (3.8, 3.8), (-0.6, -0.2), (-2.0, -2.0), (-1.0, -0.8), (-0.8, -0.5),
]  # fmt: skip


def _replay(schritte):
    s, offset, trv = _stub(), 0.0, 25.0
    for step, gap in schritte:
        _step(s, offset, offset + step, trv, 20.0, trv + gap)
        offset, trv = offset + step, trv + gap
    return s


def test_schritte_hoch_und_runter_sind_kein_alarm() -> None:
    s = _replay(AUFHEIZEN)
    assert not s._offset_dead and not s.logged


def test_geraet_ohne_wirkung_wird_bei_denselben_schritten_erkannt() -> None:
    s = _replay([(step, gap - step or 0.1) for step, gap in AUFHEIZEN])
    assert s._offset_dead


class Room(TrvMixin):
    """Raum mit einem Thermostat, dessen Offset wirkt oder nicht."""

    def __init__(self, effective: bool) -> None:
        self.effective, self.raw, self.offset, self.now = effective, 24.0, 0.0, 0
        self.config = {"offset_min_interval": 5.0, "offset_threshold": 0.3}
        self.monitor = self.paused = False
        self.cal_mode, self.cal_entity, self.ext_sensor_ok = "offset", "number.x", True
        self._ext_value, self._last_cal_send, self._last_cal_value = 20.0, None, None
        self.name, self.logged, self.sent = "Test", [], []
        self.hass = SimpleNamespace(states=SimpleNamespace(get=self._get))
        self.sync = SimpleNamespace(is_pending=lambda _k: False, request=self._request)

    def _get(self, _entity):
        return SimpleNamespace(state=str(self.offset), attributes={"min": -10, "max": 10, "step": 0.1})

    @property
    def trv_temperature(self):
        # winzige Bewegung je Minute, damit immer ein „neuer Messwert“ vorliegt
        return round(self.raw + (self.offset if self.effective else 0.0) + (self.now % 2) * 0.01, 2)

    def trv_reachable(self):
        return True

    def log(self, *a, **k):
        self.logged.append(a)

    async def _request(self, _kind, _what, _send, _ok, why=""):
        new = self._last_cal_value
        self.sent.append(new)
        self.offset = new


async def _run(room, minutes, monkeypatch):
    from datetime import UTC, datetime, timedelta

    from custom_components.raumklima import room_trv

    start = datetime(2027, 1, 1, tzinfo=UTC)
    monkeypatch.setattr(room_trv.dt_util, "utcnow", lambda: start + timedelta(minutes=room.now))

    for _ in range(minutes):
        room.now += 1
        await room._calibrate_main()


async def test_sperre_loest_sich_von_selbst(monkeypatch) -> None:
    room = Room(effective=False)
    await _run(room, 30, monkeypatch)
    assert room.offset_ineffective
    room.effective, room.raw = True, 22.0  # Alarm war falsch: das Gerät folgt dem Offset
    await _run(room, 70, monkeypatch)
    assert not room.offset_ineffective
    assert abs(room.trv_temperature - 20.0) <= 0.3


async def test_probeschritt_schiebt_offset_nicht_an_den_anschlag(monkeypatch) -> None:
    room = Room(effective=False)
    await _run(room, 30, monkeypatch)
    stand, gesendet = room.offset, len(room.sent)
    room.raw = 21.5  # damit ein Probeschritt möglich ist, auch wenn der Offset schon weit gewandert ist
    await _run(room, 48 * 60, monkeypatch)
    assert room.offset_ineffective
    assert room.offset == stand
    assert 2 <= len(room.sent) - gesendet <= 14  # wenige Versuche in zwei Tagen, Pausen wachsen


async def test_falsch_gemeldeter_offset_zaehlt_nicht(monkeypatch) -> None:
    room = Room(effective=True)
    await _run(room, 5, monkeypatch)
    room.offset = 3.6  # Gerät meldet einen Wert, den niemand gesendet hat
    await room._send_offset(3.2)
    assert room._offset_probe is None
