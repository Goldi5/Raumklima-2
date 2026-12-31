"""Darstellungs-Layout je Wohnung (A3): nur bekannte Felder, nur brauchbare Werte."""

from __future__ import annotations

from custom_components.raumklima.layout import sanitize


def test_leeres_layout() -> None:
    leer = {"order": [], "hidden": [], "size": {}, "color": {}, "short": {}, "short_mode": "fit", "columns": 0, "beta_floors": False, "beta_panel": False, "old_settings": False}
    assert sanitize(None) == leer
    assert sanitize("kaputt") == leer


def test_unbekannte_felder_werden_ignoriert() -> None:
    out = sanitize({"order": ["climate.a"], "boese": "x"})
    assert out["order"] == ["climate.a"]
    assert "boese" not in out


def test_groesse_und_farbe_werden_geprueft() -> None:
    out = sanitize(
        {
            "size": {"climate.a": "big", "climate.b": "riesig", "climate.c": "medium"},
            "color": {"climate.a": "#12ab34", "climate.b": "rot"},
        }
    )
    assert out["size"] == {"climate.a": "big", "climate.c": "medium"}
    assert out["color"] == {"climate.a": "#12ab34"}


def test_listen_bleiben_reihenfolge() -> None:
    out = sanitize({"order": ["b", "a", "c"], "hidden": ["c"]})
    assert out["order"] == ["b", "a", "c"]
    assert out["hidden"] == ["c"]


def test_beta_stockwerke_nur_wenn_wirklich_an() -> None:
    """#80: die neue Anordnung bleibt aus, solange niemand sie ausdrücklich einschaltet."""
    assert sanitize({})["beta_floors"] is False
    assert sanitize({"beta_floors": "ja"})["beta_floors"] is False
    assert sanitize({"beta_floors": True})["beta_floors"] is True
    assert sanitize({"beta_panel": True})["beta_panel"] is True
    assert sanitize({"beta_panel": 1})["beta_panel"] is False


def test_neue_einstellungsseite_ist_standard() -> None:
    """Ab 2.0.4: die bisherige Seite nur, wenn sie ausdrücklich gewählt wurde – auch nach der Beta."""
    assert sanitize({})["old_settings"] is False
    assert sanitize({"beta_settings": False})["old_settings"] is False
    assert "beta_settings" not in sanitize({"beta_settings": True})
    assert sanitize({"old_settings": True})["old_settings"] is True
    assert sanitize({"old_settings": "ja"})["old_settings"] is False


def test_kurznamen_und_kachelzahl() -> None:
    out = sanitize({"short": {"climate.a": "  Arbeitsz. ", "climate.b": "", "climate.c": 5, "climate.d": "x" * 60}, "columns": 4})
    assert out["short"] == {"climate.a": "Arbeitsz.", "climate.d": "x" * 24}
    assert out["columns"] == 4
    for bad in (0, -1, 7, "4", 2.5, True, None):
        assert sanitize({"columns": bad})["columns"] == 0
    assert sanitize({"short_mode": "always"})["short_mode"] == "always"
    for bad in ("egal", None, 1, ["off"]):
        assert sanitize({"short_mode": bad})["short_mode"] == "fit"
