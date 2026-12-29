"""Jede Raum-Einstellung, die die Karte speichern kann, muss das Backend auch annehmen."""

from __future__ import annotations

from pathlib import Path
import re

from custom_components.raumklima.ws_common import ROOM_CHANGES

CARDS = Path(__file__).parents[1] / "frontend" / "src" / "cards"
FIELD = re.compile(r'_(?:select|num|optToggle|segs)\(scope, "(\w+)"')


def test_karte_sendet_nur_bekannte_raumfelder() -> None:
    known = {str(k) for k in ROOM_CHANGES.schema}
    sent = {key for name in ("schedule.js", "room.js") for key in FIELD.findall((CARDS / "settings" / name).read_text())}
    assert "schedule_from" in sent
    assert sent - known == set()


def test_zeitplan_von_anderem_raum_wird_gespeichert() -> None:
    assert ROOM_CHANGES({"schedule_from": "01ABC"}) == {"schedule_from": "01ABC"}
    assert ROOM_CHANGES({"schedule_from": None}) == {"schedule_from": None}
