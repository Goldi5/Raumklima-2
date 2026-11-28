"""Beta #28 (Offset im eingeschwungenen Zustand) und #102 (grobe Fühler bei der Fenster-Erkennung)."""

from datetime import UTC, datetime, timedelta

from custom_components.raumklima.logic import calc_steady_offset
from custom_components.raumklima.plan_detect import detect_temp_drop, sensor_step

T0 = datetime(2026, 11, 28, 6, 0, tzinfo=UTC)


def _m(minutes: float) -> datetime:
    return T0 + timedelta(minutes=minutes)


def test_offset_wartet_bis_der_zustand_eingeschwungen_ist() -> None:
    samples = [(_m(m), -2.4) for m in range(0, 25, 5)]
    # erst 25 min im gleichen Zustand: noch nicht
    assert calc_steady_offset(samples, _m(25), _m(0), -2.9) is None


def test_offset_aus_dem_mittelwert() -> None:
    # Momentwerte schwanken (Heizkörper), Mittel −2,6
    vals = [-2.2, -3.0, -2.4, -2.8, -2.6, -2.6]
    samples = [(_m(10 + 6 * i), v) for i, v in enumerate(vals)]
    assert calc_steady_offset(samples, _m(45), _m(0), -3.4, threshold=0.5) == -2.6
    # Unterschied unter der Schwelle: nichts senden
    assert calc_steady_offset(samples, _m(45), _m(0), -2.8, threshold=0.5) is None


def test_offset_braucht_genug_werte() -> None:
    samples = [(_m(40), -2.0), (_m(42), -2.0)]
    assert calc_steady_offset(samples, _m(45), _m(0), -3.0) is None


def test_stufe_des_fuehlers() -> None:
    assert sensor_step([(_m(0), 21.0), (_m(1), 21.1), (_m(2), 21.3)]) == 0.1
    assert sensor_step([(_m(0), 26.0), (_m(1), 25.5), (_m(2), 25.0), (_m(3), 24.0)]) == 0.5
    assert sensor_step([(_m(0), 26.0), (_m(1), 25.0), (_m(2), 24.0)]) == 1.0


def test_grober_fuehler_ein_sprung_loest_nicht_aus() -> None:
    # #102: 25,0 → 24,0 in einem Schritt (Rundung), draußen −0,8 °C
    pts = [(_m(-60), 26.0), (_m(-30), 25.5), (_m(-16), 25.0), (_m(-2), 25.0), (_m(0), 24.0)]
    assert detect_temp_drop(pts, _m(0), -0.8) == 1.0  # bisher: ausgelöst
    assert detect_temp_drop(pts, _m(0), -0.8, coarse_guard=True) is None


def test_grober_fuehler_echter_sturz_loest_aus() -> None:
    pts = [(_m(-60), 22.0), (_m(-30), 21.5), (_m(-5), 22.0), (_m(-3), 21.5), (_m(-1), 21.0), (_m(0), 20.5)]
    assert detect_temp_drop(pts, _m(0), 0.0, coarse_guard=True) == 1.5


def test_feiner_fuehler_unveraendert() -> None:
    pts = [(_m(-4), 21.2), (_m(-2), 20.6), (_m(0), 20.1)]
    assert detect_temp_drop(pts, _m(0), 0.0, coarse_guard=True) == 1.1
