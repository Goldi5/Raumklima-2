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
