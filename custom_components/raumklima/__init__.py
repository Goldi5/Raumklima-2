"""Raumklima – virtuelles Thermostat mit externem Fühler, Fensterlogik, Lüftungsassistent,
Abwesenheit und Heizsaison."""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path
from typing import Any

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.config_entries import SOURCE_IMPORT, ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .areas import assign_room_area
from .const import (
    CARD_URL,
    CONF_DEBUG_LOG,
    CONF_ENTRY_TYPE,
    CONF_NOTIFY,
    CONF_NOTIFY_TARGETS,
    CONF_QUIET_END,
    CONF_QUIET_START,
    CONF_RECIPIENTS,
    CONF_REPEAT_MINUTES,
    CONF_TTS,
    CONF_TTS_TARGETS,
    CONF_WEATHER,
    DEFAULT_PUSH_KINDS,
    DEFAULT_TTS_KINDS,
    DOMAIN,
    ENTRY_HUB,
    HUB_PLATFORMS,
    PLATFORMS,
    VERSION,
)

_LOGGER = logging.getLogger(__name__)
# Beim Import (läuft im Executor) lesen, nicht im Event-Loop

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

type RaumklimaConfigEntry = ConfigEntry[Any]


def is_hub_entry(entry: ConfigEntry) -> bool:
    """Zentrale „Allgemein“ statt Raum?"""
    return entry.data.get(CONF_ENTRY_TYPE) == ENTRY_HUB


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Karte (Frontend) einmalig bereitstellen und automatisch laden."""
    from .backup import async_register as async_register_backup
    from .shared import domain_data
    from .websocket_api import async_register_websocket

    domain_data(hass)
    _follow_language(hass)
    # Letzte Log-Zeilen der Integration mitschreiben (für die Diagnose-Datei).
    from . import debug_log

    debug_log.install()
    await debug_log.async_restore(hass)
    from . import layout as layout_store

    await layout_store.async_setup(hass)
    from . import guest

    await guest.async_setup(hass)
    from . import batteries, guest_photos

    await batteries.async_setup(hass)
    await guest_photos.async_setup(hass)
    await _async_register_card(hass)
    async_register_websocket(hass)
    async_register_backup(hass)
    if getattr(hass, "http", None) is not None:
        from .exports import ExportView
        from .reports import ReportView

        hass.http.register_view(ReportView())
        hass.http.register_view(ExportView())
        for view in guest.VIEWS:
            hass.http.register_view(view())
    return True


def _follow_language(hass: HomeAssistant) -> None:
    """Meldungen in der Sprache von Home Assistant; Änderungen gelten sofort."""
    from homeassistant.const import EVENT_CORE_CONFIG_UPDATE
    from homeassistant.core import Event, callback

    from .msg import set_language

    set_language(hass.config.language)

    @callback
    def _changed(_event: Event) -> None:
        set_language(hass.config.language)

    hass.bus.async_listen(EVENT_CORE_CONFIG_UPDATE, _changed)


def _card_hash(path: Path) -> str:
    """Kurzer Inhalts-Hash der ausgelieferten Karte (gegen Browser-Cache)."""
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()[:10]
    except OSError:
        return "0"


async def _async_register_card(hass: HomeAssistant) -> None:
    """Karte ausliefern und als Dashboard-Ressource eintragen."""
    # Auslieferung über eine eigene View statt statisch: sie protokolliert jede Anfrage
    # (Browser, Version, Cache-Header) und schickt "no-store" – so kann nach einem Update
    # keine alte Karte mehr im Browser hängen.
    from .cardview import CardView

    try:
        hass.http.register_view(CardView())
    except Exception as err:  # noqa: BLE001 – doppelte Registrierung ist harmlos
        _LOGGER.debug("Karte schon registriert: %s", err)
    await _async_register_resource(hass)


async def _async_register_resource(hass: HomeAssistant) -> None:
    """Karte als Dashboard-Ressource eintragen (nötig für die Dashboard-Strategie).

    Extra-Module lädt HA erst nach dem Dashboard-Aufbau – zu spät für
    Strategien. Ressourcen lädt HA vorher. Bei YAML-Ressourcen: Rückfall.
    """
    # Inhalt-Hash in der URL: ein Versionssprung allein reicht Safari auf dem iPad nicht
    # immer – mit geändertem Hash ist es für den Browser eine andere Datei.
    card = Path(__file__).parent / "www" / "raumklima-card.js"
    # Hash im Executor: die Karte ist ~0,5 MB, HA meldet sonst „blocking call" beim Start (#36).
    card_hash = await hass.async_add_executor_job(_card_hash, card)
    url = f"{CARD_URL}?v={VERSION}-{card_hash}"
    data = hass.data.get("lovelace")
    resources = getattr(data, "resources", None)
    if (
        resources is None
        or getattr(data, "resource_mode", "storage") != "storage"
        or not hasattr(resources, "async_create_item")
    ):
        add_extra_js_url(hass, url)
        return
    try:
        await resources.async_get_info()  # lädt die Sammlung bei Bedarf
        # Alle Einträge aktualisieren, nicht nur den ersten: Nach mehreren Updates können
        # Dubletten entstehen. Bliebe eine alte URL stehen, lädt der Browser weiter die alte
        # Karte – der Fix aus der neuen Version käme nie an.
        items = [
            item for item in resources.async_items()
            if str(item.get("url", "")).split("?")[0] == CARD_URL
        ]
        if items:
            for item in items:
                if item.get("url") != url:
                    await resources.async_update_item(item["id"], {"res_type": "module", "url": url})
            return
        await resources.async_create_item({"res_type": "module", "url": url})
    except Exception as err:  # noqa: BLE001 – interne API, lieber Rückfall als Absturz
        _LOGGER.warning("Ressource konnte nicht eingetragen werden (%s) – nutze Extra-Modul", err)
        add_extra_js_url(hass, url)


def _ensure_hub(hass: HomeAssistant, room: ConfigEntry) -> None:
    """Zentrale einmalig anlegen – mit den bisherigen Einstellungen des Raums."""
    from .shared import domain_data

    if any(is_hub_entry(e) for e in hass.config_entries.async_entries(DOMAIN)):
        return
    data = domain_data(hass)
    if data.get("hub_flow"):
        return
    data["hub_flow"] = True
    opts = {**room.data, **room.options}
    migrated = {
        CONF_RECIPIENTS: {t: list(DEFAULT_PUSH_KINDS) for t in opts.get(CONF_NOTIFY_TARGETS) or []},
        CONF_TTS: {t: list(DEFAULT_TTS_KINDS) for t in opts.get(CONF_TTS_TARGETS) or []},
        "quiet_start": opts.get(CONF_QUIET_START) or "22:00:00",
        "quiet_end": opts.get(CONF_QUIET_END) or "07:00:00",
        "repeat_minutes": opts.get(CONF_REPEAT_MINUTES) or 5,
        "weather_entity": opts.get(CONF_WEATHER),
        "notify_on_failure": opts.get(CONF_NOTIFY, True),
    }
    _LOGGER.info("Lege Raumklima Allgemein an (Einstellungen aus %s übernommen)", room.title)
    hass.async_create_task(
        hass.config_entries.flow.async_init(
            DOMAIN, context={"source": SOURCE_IMPORT}, data=migrated
        )
    )


async def async_setup_entry(hass: HomeAssistant, entry: RaumklimaConfigEntry) -> bool:
    """Einen Raum oder die Zentrale einrichten."""
    from .hub import RaumklimaHub
    from .shared import domain_data

    if is_hub_entry(entry):
        from . import debug_log
        hub = RaumklimaHub(hass, entry)
        debug_log.install(bool(hub.config.get(CONF_DEBUG_LOG, True)))
        entry.runtime_data = hub
        data = domain_data(hass)
        data["hubs"][entry.entry_id] = hub
        if hub.is_default or data.get("hub") is None:
            data["hub"] = hub
        await hass.config_entries.async_forward_entry_setups(entry, HUB_PLATFORMS)
        await hub.async_start()
        # Sprachassistenten (Assist mit KI-Agent) bekommen Werkzeuge für Räume und Werte
        from .assist import async_register as async_register_assist

        async_register_assist(hass)
        entry.async_on_unload(entry.add_update_listener(_async_hub_updated))
        for room in list(domain_data(hass)["rooms"].values()):
            room.on_hub_change()
        return True

    from .controller import RaumklimaController

    controller = RaumklimaController(hass, entry)
    entry.runtime_data = controller
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await controller.async_start()
    # Damit Assist „Wohnzimmer auf 22 Grad" findet: Entitäten in den Bereich legen
    assign_room_area(hass, controller)
    _ensure_hub(hass, entry)
    return True


async def _async_hub_updated(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await entry.runtime_data.async_options_updated()


async def async_unload_entry(hass: HomeAssistant, entry: RaumklimaConfigEntry) -> bool:
    """Einen Raum oder die Zentrale entladen."""
    from .shared import domain_data

    if is_hub_entry(entry):
        unloaded = await hass.config_entries.async_unload_platforms(entry, HUB_PLATFORMS)
        if unloaded:
            await entry.runtime_data.async_stop()
            data = domain_data(hass)
            data["hubs"].pop(entry.entry_id, None)
            if data.get("hub") is entry.runtime_data:
                data["hub"] = next(iter(data["hubs"].values()), None)
            data["hub_flow"] = False
            for room in list(data["rooms"].values()):
                room.on_hub_change()
        return unloaded
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        await entry.runtime_data.async_stop()
    return unloaded


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Zentrale gelöscht → beim nächsten Raumstart neu anlegen dürfen; Raum gelöscht → Speicher weg."""
    if is_hub_entry(entry):
        from .shared import domain_data

        domain_data(hass)["hub_flow"] = False
        from . import guest

        await guest.async_remove_home(hass, entry.entry_id)
        return
    # Gelernte Werte, Verlauf und Zustand des Raums liegen in .storage – sonst bliebe die
    # Datei nach dem Löschen für immer liegen.
    from homeassistant.helpers.storage import Store

    from .room_const import STORAGE_VERSION

    await Store(hass, STORAGE_VERSION, f"{DOMAIN}.{entry.entry_id}").async_remove()
