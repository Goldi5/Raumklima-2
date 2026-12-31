"""WebSocket-Schnittstelle für die Karten im Dashboard – meldet die Befehle an.

Die Befehle selbst liegen nach Bereich in ws_hub.py, ws_room.py und ws_report.py,
Prüfregeln und Hilfen in ws_common.py.
"""

from __future__ import annotations

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback

from .batteries import ws_batteries, ws_battery_type
from .ws_common import _installed_version  # noqa: F401 – für Tests und Diagnose
from .ws_guest import (
    ws_guest_address,
    ws_guest_checklist,
    ws_guest_create,
    ws_guest_delete,
    ws_guest_hint,
    ws_guest_link,
    ws_guest_list,
    ws_guest_photo,
    ws_guest_preview,
    ws_guest_renew,
    ws_guest_reply,
    ws_guest_update,
)
from .ws_hub import (
    ws_config,
    ws_dashboards,
    ws_home_create,
    ws_hub_action,
    ws_hub_update,
    ws_mail_test,
    ws_notify_test,
    ws_room_template_apply,
    ws_room_template_delete,
    ws_room_template_save,
    ws_self_test,
)
from .ws_report import (
    ws_diagnostics,
    ws_energy,
    ws_energy_suggest,
    ws_export_link,
    ws_log,
    ws_log_subscribe,
    ws_pdf_create,
    ws_pdf_list,
    ws_report,
    ws_report_export,
    ws_trace,
    ws_trace_list,
)
from .ws_room import (
    ws_boost,
    ws_layout_get,
    ws_layout_save,
    ws_light_test,
    ws_room_create,
    ws_room_delete,
    ws_room_party,
    ws_room_reset,
    ws_room_resume,
    ws_room_schedules,
    ws_room_update,
    ws_room_why,
    ws_room_window_closed,
    ws_room_window_set,
)

HANDLERS = (ws_config, ws_hub_update, ws_dashboards, ws_layout_get, ws_layout_save, ws_room_update, ws_room_schedules, ws_room_reset, ws_room_resume, ws_room_party, ws_room_window_closed, ws_room_window_set, ws_room_create, ws_room_delete, ws_notify_test, ws_mail_test, ws_light_test, ws_hub_action, ws_boost, ws_self_test, ws_room_template_save, ws_room_template_apply, ws_room_template_delete, ws_report, ws_report_export, ws_energy, ws_energy_suggest, ws_pdf_list, ws_pdf_create, ws_log, ws_log_subscribe, ws_home_create, ws_diagnostics, ws_export_link, ws_trace, ws_trace_list, ws_room_why, ws_guest_list, ws_guest_create, ws_guest_renew, ws_guest_delete, ws_guest_address, ws_guest_update, ws_guest_link, ws_guest_hint, ws_guest_reply, ws_guest_photo, ws_guest_preview, ws_guest_checklist, ws_batteries, ws_battery_type)


@callback
def async_register_websocket(hass: HomeAssistant) -> None:
    for handler in HANDLERS:
        websocket_api.async_register_command(hass, handler)
