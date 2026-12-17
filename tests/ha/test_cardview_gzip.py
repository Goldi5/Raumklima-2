"""Karte gepackt ausliefern (2.0.4b20): ~0,9 MB → ~0,3 MB je Laden."""

from __future__ import annotations

import gzip

from custom_components.raumklima import cardview


def test_accept_encoding() -> None:
    assert cardview.accepts_gzip("gzip, deflate, br")
    assert cardview.accepts_gzip("br;q=1.0, gzip;q=0.8")
    assert not cardview.accepts_gzip("identity")
    assert not cardview.accepts_gzip("gzip;q=0")
    assert not cardview.accepts_gzip(None)


def test_gepackte_karte_ist_dieselbe() -> None:
    body = cardview.card_source()
    assert body, "gebaute Karte fehlt"
    packed = cardview._CACHE["gz"]
    assert isinstance(packed, bytes) and len(packed) < len(body.encode()) / 2
    assert gzip.decompress(packed).decode("utf-8") == body
