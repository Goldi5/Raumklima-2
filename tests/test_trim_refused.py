"""#128: Nimmt das Thermostat die Überhitzungs-Zurücknahme nicht an, setzt Raumklima sie aus."""

from datetime import timedelta
from types import SimpleNamespace

from homeassistant.util import dt as dt_util

from custom_components.raumklima.room_trv import TrvMixin


class Stub(SimpleNamespace):
    _untrimmed_setpoint = TrvMixin._untrimmed_setpoint
    _trim_refused = TrvMixin._trim_refused
    _overheat_trim = TrvMixin._overheat_trim

    def _last_written_setpoint(self):
        return self._last_written_target

    def _own_write_recent(self):
        return False

    def _shift_for(self, target):
        return 0.0

    def _device_heating(self):
        return True

    def log(self, *a, **k):
        self.logged.append(a)


def _stub(**kw):
    base = dict(
        cal_mode="none", trv_step=0.5, trv_min=5.0, trv_max=30.0, trv_target=21.0,
        _last_written_target=20.0, _overheat_latch=21.0, current_temperature=21.6,
        ext_sensor_ok=True, _trim_refused_until=None, logged=[],
    )
    base.update(kw)
    return Stub(**base)


def test_geraet_springt_zurueck_zuruecknahme_aus() -> None:
    s = _stub()
    assert s._overheat_trim(21.0) == 0.0
    assert s._overheat_latch is None
    assert s._last_written_target == 21.0
    assert s._trim_refused_until > dt_util.utcnow() + timedelta(hours=23)
    assert len(s.logged) == 1
    # danach keine neue Zurücknahme, solange ausgesetzt
    assert s._overheat_trim(21.0) == 0.0


def test_geraet_folgt_zuruecknahme_bleibt() -> None:
    s = _stub(trv_target=20.0)
    assert s._overheat_trim(21.0) == 1.0
    assert s._trim_refused_until is None
