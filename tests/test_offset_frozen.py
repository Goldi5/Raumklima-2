"""Berlin, Dez. 2026: Thermostate meldeten fünf Tage keine Temperatur (Router ohne Strom).

`calc_offset` rechnet „Rohwert = gemeldet − Offset“. Ohne neue Meldung schob jede Runde den
Offset um denselben Fehler weiter – bis −9,9 / +9,8 K. Jetzt wird erst wieder nachgerechnet,
wenn das Gerät einen neuen Wert meldet, und die Gesundheit warnt.
"""

from __future__ import annotations

from custom_components.raumklima.health import check_trv_reading_frozen
from custom_components.raumklima.logic import calc_offset, trv_reading_moved


def test_ohne_neue_meldung_wird_nicht_nachgerechnet() -> None:
    assert trv_reading_moved(None, 18.7), "ohne Bezugswert darf gerechnet werden"
    assert trv_reading_moved(18.7, 18.2)
    assert not trv_reading_moved(18.7, 18.7), "gleicher Wert seit dem letzten Offset: warten"


def test_alter_ablauf_lief_bis_an_den_anschlag() -> None:
    """Der Fehler selbst: gleicher gemeldeter Wert, jede Runde −0,4 K weiter."""
    offset = 0.0
    for _ in range(40):
        new = calc_offset(18.3, 18.7, offset, threshold=0.3)
        if new is None:
            break
        offset = new
    assert offset == -10.0
    # Mit der Sperre: nach dem ersten Schritt steht der Offset, bis das Gerät meldet
    sent_at = 18.7
    offset = calc_offset(18.3, 18.7, 0.0, threshold=0.3) or 0.0
    for _ in range(40):
        if not trv_reading_moved(sent_at, 18.7):
            continue
        offset = calc_offset(18.3, 18.7, offset, threshold=0.3) or offset
    assert offset == -0.4


def test_warnung_erst_nach_stunden_und_bewegung_im_raum() -> None:
    assert check_trv_reading_frozen(None) is None
    assert check_trv_reading_frozen((3.0, 2.0)) is None, "zu kurz"
    assert check_trv_reading_frozen((12.0, 0.4)) is None, "Raum stand still – gleicher Wert ist plausibel"
    issue = check_trv_reading_frozen((30.0, 1.4))
    assert issue is not None and issue.code == "trv_reading_frozen"
    assert "30" in issue.message and "1,4" in issue.message
