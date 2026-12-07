"""Bastis Diagnosen 4./7.12.: Offset wirkt nicht (IKEA/Matter), Absenkung gegen den Zeitplan."""

from __future__ import annotations

from custom_components.raumklima.health import check_offset_ineffective
from custom_components.raumklima.logic import offset_has_effect
from custom_components.raumklima.plan_presence import setback_target


def test_offset_wirkt_wenn_der_abstand_mitwandert() -> None:
    assert offset_has_effect(-3.0, -2.8), "Gerät übernimmt den Offset"
    assert offset_has_effect(3.0, 1.2), "teilweise ist genug"
    assert not offset_has_effect(-3.0, 0.1), "IKEA/Matter: Abstand bleibt stehen"
    assert not offset_has_effect(-4.0, 0.6)
    assert not offset_has_effect(-3.0, 2.0), "falsche Richtung zählt nicht"


def test_warnung_nur_wenn_angehalten() -> None:
    assert check_offset_ineffective(False) is None
    issue = check_offset_ineffective(True)
    assert issue is not None and issue.code == "offset_ineffective"
    assert "Sollwert-Ausgleich" in issue.message


def test_absenkung_unter_dem_zeitplan_obwohl_wunsch_niedrig() -> None:
    """Wunsch 16 °C, „kurz weg“ 16,5 °C, Zeitfenster 21 °C: abgesenkt bleibt 16 °C, nicht 21 °C."""
    wish, scheduled = 16.0, 21.0
    base = min(wish, scheduled)
    target = setback_target(base, "away_short", 16.5, 14.0, None)
    reference = max(wish, scheduled)
    assert target < reference, "früher verglich die Regel mit dem Wunsch (16 < 16 falsch) und gab auf"
    assert target <= 16.5


def test_zusatz_thermostat_wackelt_nicht_um_eine_stufe() -> None:
    from datetime import timedelta

    from homeassistant.util import dt as dt_util

    from custom_components.raumklima.room_extra_trvs import ExtraTrv

    class Fake(ExtraTrv):
        step = 0.5  # type: ignore[assignment]

    x = Fake.__new__(Fake)
    x._last_written, x._last_target = 19.0, 21.5
    x._last_written_at = dt_util.utcnow() - timedelta(minutes=10)
    assert x._steady(21.5, 19.5) == 19.0, "eine Stufe bei gleichem Ziel: stehen lassen"
    assert x._steady(21.5, 20.5) == 20.5, "größerer Sprung geht sofort raus"
    assert x._steady(16.5, 14.5) == 14.5, "neues Ziel geht sofort raus"
    x._last_written_at = dt_util.utcnow() - timedelta(minutes=31)
    assert x._steady(21.5, 19.5) == 19.5, "nach der Haltezeit darf die Stufe kommen"
