"""#127: Menüeintrag im Optionsdialog heißt wie der Bereich in der Karte."""

import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "custom_components" / "raumklima"
EXPECTED = {"de": "Personen & Anwesenheit", "en": "People & presence", "fr": "Personnes et présence"}


def test_anwesenheit_heisst_ueberall_gleich() -> None:
    for lang, label in EXPECTED.items():
        data = json.loads((BASE / "translations" / f"{lang}.json").read_text(encoding="utf-8"))
        opts = data["options"]["step"]
        assert opts["hub_menu"]["menu_options"]["presence"] == label, lang
        assert opts["presence"]["title"] == label, lang
    strings = json.loads((BASE / "strings.json").read_text(encoding="utf-8"))
    assert strings["options"]["step"]["hub_menu"]["menu_options"]["presence"] == EXPECTED["en"]


def test_karte_kennt_den_namen() -> None:
    for lang, label in (("en", EXPECTED["en"]), ("fr", EXPECTED["fr"])):
        src = (BASE.parents[1] / "frontend" / "src" / "i18n" / f"{lang}.js").read_text(encoding="utf-8")
        assert f'"Personen & Anwesenheit": "{label}"' in src
        assert "Anwesenheit & Absenkung" not in src
