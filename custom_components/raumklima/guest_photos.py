"""Fotos zu „Wo liegen die Geräte?“: je Raum höchstens eins, in der privaten Ablage der Integration.

Jedes Bild wird hier neu gerechnet: Aufnahmeort und Kameradaten verschwinden, und was kein Bild ist, fällt durch.
Ausgeliefert wird es nur mit gültigem Gast-Link und nur, solange in dem Raum etwas ausgefallen ist.
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import io
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from .const import DOMAIN

_PHOTOS = "guest_photos"
_STORE = "guest_photo_store"
MAX_UPLOAD = 2_000_000  # Zeichen (base64); die Karte schickt schon verkleinert
MAX_SIDE = 1000
MAX_PIXELS = 40_000_000


async def async_setup(hass: HomeAssistant) -> None:
    store: Store = Store(hass, 1, f"{DOMAIN}.guest_photos", private=True)
    data = hass.data.setdefault(DOMAIN, {})
    data[_STORE] = store
    data[_PHOTOS] = {str(k): v for k, v in ((await store.async_load()) or {}).items() if isinstance(v, str)}


def _all(hass: HomeAssistant) -> dict[str, str]:
    return hass.data.setdefault(DOMAIN, {}).setdefault(_PHOTOS, {})


def tag(hass: HomeAssistant, entry_id: str) -> str:
    """Kennung des Fotos (ändert sich mit dem Bild), leer = keins hinterlegt."""
    raw = _all(hass).get(entry_id)
    return hashlib.sha256(raw.encode()).hexdigest()[:10] if raw else ""


def image(hass: HomeAssistant, entry_id: str) -> bytes | None:
    raw = _all(hass).get(entry_id)
    return base64.b64decode(raw) if raw else None


def _clean(raw: str) -> str:
    """Neu als JPEG rechnen; ValueError, wenn es kein Bild ist."""
    from PIL import Image, ImageOps

    try:
        with Image.open(io.BytesIO(base64.b64decode(raw, validate=True)), formats=("JPEG", "PNG", "WEBP")) as source:
            if source.width * source.height > MAX_PIXELS:
                raise ValueError("size")
            picture = ImageOps.exif_transpose(source).convert("RGB")
    except (OSError, SyntaxError, binascii.Error, Image.DecompressionBombError) as err:
        raise ValueError("image") from err
    picture.thumbnail((MAX_SIDE, MAX_SIDE))
    out = io.BytesIO()
    picture.save(out, "JPEG", quality=80, optimize=True)
    return base64.b64encode(out.getvalue()).decode()


async def async_set(hass: HomeAssistant, entry_id: str, raw: str) -> None:
    """Foto setzen, leer = entfernen."""
    if raw:
        _all(hass)[entry_id] = await hass.async_add_executor_job(_clean, raw)
    else:
        _all(hass).pop(entry_id, None)
    if (store := hass.data[DOMAIN].get(_STORE)) is not None:
        await store.async_save(_all(hass))


def needed(room: dict[str, Any], tasks: list[dict[str, Any]]) -> bool:
    """Ist in diesem Raum gerade etwas ausgefallen?"""
    return bool(room["silent"]) or any(t["room"] == room["name"] for t in tasks)
