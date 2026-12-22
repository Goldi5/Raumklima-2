"""Fensterlogik eines Raums: Kontakte, Verzögerung, Nachtlüften, Fenster ohne Kontakt."""

from __future__ import annotations

from datetime import datetime, timedelta
import logging

from homeassistant.core import State, callback
from homeassistant.util import dt as dt_util

from .const import (
    CONF_NIGHT_AIRING,
    CONF_ROOM_TYPE,
    CONF_VIRT_COARSE,
    CONF_VIRTUAL_WINDOW,
    CONF_WINDOW_BUTTON,
    CONF_WINDOW_CLOSE_DELAY,
    CONF_WINDOW_OPEN_DELAY,
    KIND_WINDOW_AWAY,
    KIND_WINDOW_CLOSED,
)
from .decision_log import (
    CAT_TARGET,
    CAT_WINDOW,
    fmt_temp,
)
from .logic import (
    any_open,
    is_valid,
    window_open_state,
)
from .msg import dec, tr
from .planning import (
    NIGHT_AUTO,
    NIGHT_OFF,
    NIGHT_ON,
    NIGHT_ROOM_TYPES,
    VIRT_AUTO,
    VIRT_MAX_OPEN,
    VIRT_OFF,
    VIRT_ON,
    detect_temp_drop,
    in_time_window,
    night_airing_applies,
    virtual_window_close_reason,
)

_LOGGER = logging.getLogger(__name__)


MANUAL_WINDOW_ALARM = timedelta(hours=1)  # #133: Erinnerung, wenn „offen“ von Hand so lange steht
MANUAL_WINDOW_MAX = timedelta(hours=2)  # #133: vergessenes „offen“ läuft von selbst ab


class WindowMixin:
    """Fenster-Teil des Raum-Controllers (nutzt dessen Zustand)."""

    @property
    def paused(self) -> bool:
        """Heizung wegen offenem Fenster pausiert?"""
        return self.window_logic and self.window_paused

    @property
    def night_mode(self) -> str:
        return str(self.config.get(CONF_NIGHT_AIRING) or NIGHT_AUTO)

    def night_applies(self) -> bool:
        """Würde ein jetzt geöffnetes Fenster als Nachtlüften zählen?"""
        return self.night_reason()[0]

    def night_reason(self) -> tuple[bool, str]:
        """(Nachtlüften?, Begründung für das Protokoll)."""
        hub = self.hub
        if hub is None:
            return False, tr("keine Zentrale")
        local = dt_util.now()
        room_type = self.vent.room_type if self.vent else self.config.get(CONF_ROOM_TYPE)
        times = hub.times_for(local)
        start, end = times["night_start"], times["night_end"]
        in_window = in_time_window(local, start, end) or (bool(hub.sleep_signals) and hub.signals.asleep)
        home = not hub.nobody_home
        applies = night_airing_applies(self.night_mode, room_type, in_window, home)
        if self.night_mode == NIGHT_OFF:
            why = tr("Nachtlüften ist für diesen Raum aus")
        elif self.night_mode != NIGHT_ON and room_type not in NIGHT_ROOM_TYPES:
            why = tr("kein Schlafraum")
        elif not in_window:
            why = tr("{time} liegt nicht im Nachtlüften-Fenster {start}–{end}", time=f"{local:%H:%M}", start=start, end=end) + (
                tr(" (gelernt)") if times["source"]["night_start"] == "learned" else ""
            )
        elif not home:
            why = tr("niemand zu Hause")
        else:
            why = tr(
                "{what}, {time} im Fenster {start}–{end}, jemand da",
                what=tr("Schlafraum") if self.night_mode != NIGHT_ON else tr("Nachtlüften an"), time=f"{local:%H:%M}", start=start, end=end,
            )
        return applies, why

    def _recheck_night_airing(self, why_prefix: str | None = None) -> None:
        """Schon offenes Fenster nachträglich als Nachtlüften werten.

        Die Einstufung fiel bisher nur beim Öffnen: Wurde Nachtlüften erst danach eingeschaltet
        oder begann das Nachtfenster später, galt das Fenster die ganze Nacht als normales
        Lüften – mit „Raum kühlt aus“-Meldungen bis zum Morgen.
        """
        if not self._window_raw or self._raw_virtual or self.night_since is not None:
            return
        night, why = self.night_reason()
        if not night:
            return
        self.night_since = dt_util.utcnow()
        self.log(
            CAT_WINDOW,
            tr("Fenster offen – jetzt Nachtlüften"),
            tr("{why}: keine Lüft-Hinweise, Heizung wartet bis zum Schließen", why=why_prefix or why),
        )
        self._notify()

    @property
    def night_airing(self) -> bool:
        """Fenster offen, weil bei offenem Fenster geschlafen wird."""
        return self._window_raw and self.night_since is not None

    @property
    def window_open(self) -> bool:
        """Mindestens ein Fenster offen (ohne Verzögerung)."""
        return self._window_raw

    # ================================================================ Fenster ohne Kontakt
    @property
    def virtual_mode(self) -> str:
        return str(self.config.get(CONF_VIRTUAL_WINDOW) or VIRT_AUTO)

    def virtual_enabled(self) -> bool:
        """Temperatursturz-Erkennung aktiv? Automatisch nur ohne (erreichbaren) Kontakt."""
        mode = self.virtual_mode
        if mode == VIRT_OFF:
            return False
        if mode == VIRT_ON:
            return True
        return not self.windows or all(w in self._window_unavail_since for w in self.windows)

    @property
    def window_virtual(self) -> bool:
        """Fenster nur geschätzt offen (kein Kontakt meldet es)."""
        return self.virtual_open_at is not None and not any_open(self._last_valid_windows, self.windows)

    def _windows_open(self) -> bool:
        return (
            (any_open(self._last_valid_windows, self.windows) and not self.contact_ignored)
            or self.virtual_open_at is not None
            or self.manual_open_at is not None
        )

    @property
    def contact_open(self) -> bool:
        """Meldet mindestens ein Fensterkontakt „offen“ (unabhängig von der Überbrückung)?"""
        return any_open(self._last_valid_windows, self.windows)

    def _apply_window_now(self) -> None:
        """Von Hand gemeldet: ohne „Pause nach“/„Weiter nach“ sofort umsetzen (der Tipp ist gewollt)."""
        if self._window_timer:
            self._window_timer()
            self._window_timer = None
        self._window_timer_done()

    def set_manual_window(self, is_open: bool) -> bool:
        """#133: Fenster von Hand als offen oder geschlossen melden (nur wenn der Knopf im Raum aktiv ist).

        „Geschlossen“ beendet auch ein von Hand gemeldetes „offen“ und überbrückt einen Kontakt, der auf
        „offen“ hängt (Batterie leer, Sensor defekt), bis er das nächste Mal von selbst wechselt.
        Ein vergessenes „offen“ läuft nach MANUAL_WINDOW_MAX von selbst ab."""
        if not self.config.get(CONF_WINDOW_BUTTON):
            return False
        changed = False
        if self._manual_cancel:
            self._manual_cancel()
            self._manual_cancel = None
        if not is_open and self._manual_alarm_cancel:
            self._manual_alarm_cancel()
            self._manual_alarm_cancel = None
        if is_open:
            if self.manual_open_at is None:
                self.manual_open_at = dt_util.utcnow()
                changed = True
                self._manual_alarm_cancel = self._schedule(MANUAL_WINDOW_ALARM.total_seconds(), self._manual_window_alarm)
                self.log(CAT_WINDOW, tr("Fenster von Hand als offen gemeldet"), tr("Heizung pausiert, bis es von Hand wieder als geschlossen gemeldet wird (höchstens {h} h)", h=int(MANUAL_WINDOW_MAX.total_seconds() // 3600)))
            self._manual_cancel = self._schedule(MANUAL_WINDOW_MAX.total_seconds() + 5, lambda: self.set_manual_window(False))
        else:
            if self.manual_open_at is not None:
                self.manual_open_at = None
                changed = True
                self.log(CAT_WINDOW, tr("Fenster von Hand als geschlossen gemeldet"))
            if any_open(self._last_valid_windows, self.windows) and not self.contact_ignored:
                self.contact_ignored = True
                changed = True
                self.log(CAT_WINDOW, tr("Kontakt von Hand als defekt gemeldet"), tr("Der Raum gilt als geschlossen, bis der Kontakt das nächste Mal wechselt"))
        if changed:
            self._evaluate_windows()
            self._apply_window_now()
            self._notify()
        return True

    def _manual_window_alarm(self) -> None:
        """#133: „Fenster offen“ steht seit einer Stunde von Hand: an das Schließen erinnern."""
        self._manual_alarm_cancel = None
        hub = self.hub
        if self.manual_open_at is None or hub is None:
            return
        hub.notify(
            KIND_WINDOW_AWAY,
            tr("{room}: Fenster seit 1 Stunde als offen gemeldet", room=self.name),
            tr("Die Heizung pausiert noch. Nach spätestens {h} Stunden endet das von selbst.", h=int(MANUAL_WINDOW_MAX.total_seconds() // 3600)),
            data={"tag": f"{self.entry.entry_id}_manual_window", "group": "raumklima"},
            speak=False,
            room=self,
        )

    def _check_virtual_window(self, now: datetime, value: float) -> None:
        if not self._started:
            return
        if self._window_raw and self.virtual_open_at is None and not self._windows_open() and not self.windows:
            # #102: Ohne Kontakt kann nur das geschätzte Fenster offen sein. Ist das vorbei (oder nach
            # einem Neuladen nicht mehr da), darf der Raum nicht als „Fenster offen“ hängen bleiben.
            self._evaluate_windows()
        if self.virtual_open_at is not None:
            self._virtual_low = min(self._virtual_low, value)
            reason = virtual_window_close_reason(self.virtual_open_at, now, self._virtual_low, value)
            if reason:
                self._close_virtual(reason)
            return
        if not self.virtual_enabled() or self.paused:
            return
        hub = self.hub
        outdoor = hub.outdoor_temp() if hub is not None else None
        # #136: Hat jemand „Fenster ist zu“ getippt, darf derselbe Temperatursturz nicht gleich wieder auslösen
        ignore = self._virtual_ignore_until
        points = [(t, v) for t, v in self._temp_hist if ignore is None or t > ignore]
        drop = detect_temp_drop(points, now, outdoor, bool(self.config.get(CONF_VIRT_COARSE)))
        if drop is None:
            return
        self.virtual_open_at = now
        self._virtual_low = value
        self.log(
            CAT_WINDOW,
            tr("Fenster vermutlich offen"),
            tr("Temperatur in wenigen Minuten um {t} gefallen", t=fmt_temp(drop))
            + (tr(", draußen {t}", t=fmt_temp(outdoor)) if outdoor is not None else "")
            + tr(" – Heizung pausiert, bis es wieder wärmer wird (höchstens 30 min)"),
        )
        self._virtual_cancel = self._schedule(VIRT_MAX_OPEN.total_seconds() + 5, lambda: self._close_virtual("max"))
        self._evaluate_windows()

    def _close_virtual(self, reason: str) -> None:
        if self.virtual_open_at is None:
            return
        if self._virtual_cancel:
            self._virtual_cancel()
            self._virtual_cancel = None
        minutes = (dt_util.utcnow() - self.virtual_open_at).total_seconds() / 60
        self.virtual_open_at = None
        self.log(
            CAT_WINDOW,
            tr("Fenster vermutlich wieder zu"),
            tr("Temperatur steigt wieder (nach {m} min)", m=f"{minutes:.0f}")
            if reason == "recovered"
            else tr("von Hand als geschlossen bestätigt (nach {m} min)", m=f"{minutes:.0f}")
            if reason == "confirmed"
            else tr("nach {m} min – Heizung läuft wieder", m=f"{minutes:.0f}"),
        )
        self._evaluate_windows()

    def confirm_window_closed(self) -> bool:
        """#124: Geschätztes Fenster per Tipp als geschlossen bestätigen (nie bei echtem Kontakt)."""
        if self.virtual_open_at is None or any_open(self._last_valid_windows, self.windows):
            return False
        self._virtual_ignore_until = dt_util.utcnow()
        self._close_virtual("confirmed")
        if not self._windows_open():
            self._apply_window_now()  # der Tipp ist gewollt: nicht noch „Weiter nach“ abwarten
        self._notify()
        return True

    def _on_window(self, entity_id: str, new: State | None) -> None:
        if new is None or not is_valid(new.state):
            self._window_unavail_since.setdefault(entity_id, dt_util.utcnow())
            return  # Verbindungsabbruch: letzten echten Zustand behalten
        self._window_unavail_since.pop(entity_id, None)
        was = self._last_valid_windows.get(entity_id)
        self._last_valid_windows[entity_id] = window_open_state(entity_id, new)
        if self.contact_ignored and was is not None and was != self._last_valid_windows[entity_id]:
            self.contact_ignored = False  # Kontakt meldet wieder echte Wechsel
            self.log(CAT_WINDOW, tr("Kontakt meldet wieder"), tr("Von Hand gesetzte Sperre aufgehoben"))
        self._evaluate_windows()

    def _evaluate_windows(self) -> None:
        raw = self._windows_open()
        if raw == self._window_raw and (self._window_timer or raw == self.window_paused):
            return
        was_virtual = self._raw_virtual
        was_raw = self._window_raw
        self._window_raw = raw
        self._raw_virtual = raw and self.window_virtual
        if self._raw_virtual or (not raw and was_virtual):
            pass  # geschätztes Fenster: eigene Protokolleinträge, kein Nachtlüften
        elif raw and self.night_since is None:
            night, why = self.night_reason()
            if night:
                self.night_since = dt_util.utcnow()
                self.log(CAT_WINDOW, tr("Fenster auf – Nachtlüften"), tr("{why}: keine Lüft-Hinweise, Heizung wartet bis zum Schließen", why=why))
                if self.hub is not None:
                    self.hub.record_sleep("bed", dt_util.now(), f"Fenster {self.name}")
            else:
                if self.hub is not None:
                    self.hub.insights.count_airing(self.entry.entry_id)
                self.log(CAT_WINDOW, tr("Fenster auf"), tr("normales Lüften ({why})", why=why) if self.night_mode != NIGHT_OFF and why != tr("kein Schlafraum") else None)
        elif not raw:
            if self.night_since is not None:
                hours = (dt_util.utcnow() - self.night_since).total_seconds() / 3600
                self.log(CAT_WINDOW, tr("Fenster zu – Nachtlüften beendet"), tr("nach {h} h", h=dec(hours)))
                if self.hub is not None and hours >= 3:
                    self.hub.record_sleep("wake", dt_util.now(), f"Fenster {self.name}")
            else:
                if self.hub is not None and self.vent and self.vent.open_minutes >= 30:
                    self.hub.insights.count(self.entry.entry_id, "airings_long")
                self.log(CAT_WINDOW, tr("Fenster zu"))
                self._notify_window_closed(was_raw)
            self.night_since = None
        if raw != was_raw:
            self.fire_event("window", {"state": "open" if raw else "closed", "virtual": self._raw_virtual or was_virtual, "night": self.night_since is not None})
        if self.vent:
            self.vent.on_window_raw(raw)
        if self._window_timer:
            self._window_timer()
            self._window_timer = None
        if raw == self.window_paused:
            return  # vor Ablauf der Verzögerung zurückgewechselt
        delay = float(
            self.config[CONF_WINDOW_OPEN_DELAY if raw else CONF_WINDOW_CLOSE_DELAY]
        )
        self._window_timer = self._schedule(delay, self._window_timer_done)

    def _notify_window_closed(self, was_raw: bool) -> None:
        """Rückmeldung, dass das Fenster wieder zu ist (#107).

        Wer nicht vor Ort ist, bekommt sonst nur „Fenster offen, niemand da“ – und danach nichts.
        Die Meldung ist deshalb **nicht** an `PRESENT_ONLY_KINDS` gebunden und wird auch bei
        `nobody_home` gesendet; genau das ist der Fall, für den sie gedacht ist. Kein Nachtlüften:
        das hat mit „Fenster zu – Nachtlüften beendet“ schon eine eigene Rückmeldung.
        """
        hub = self.hub
        if hub is None or not was_raw or self._raw_virtual or not hub.has_targets(KIND_WINDOW_CLOSED):
            return
        minutes = self.vent.open_minutes if self.vent else 0.0
        hub.notify(
            KIND_WINDOW_CLOSED,
            tr("{room}: Fenster wieder geschlossen", room=self.name),
            tr("Das Fenster ist wieder zu – die Heizung läuft weiter."),
            data={
                "tag": f"{self.entry.entry_id}_closed",
                "group": "raumklima",
                "push": {"interruption-level": "passive"},
            },
            speak=False,
            room=self,
        )
        self.log(
            CAT_WINDOW,
            tr("Fenster wieder geschlossen"),
            tr("Rückmeldung an die Empfänger – nach {m} min offen", m=f"{minutes:.0f}"),
        )

    @callback
    def _window_timer_done(self) -> None:
        self._window_timer = None
        raw = self._windows_open()
        if raw != self.window_paused:
            self.window_paused = raw
            if not self._raw_virtual:
                # #105: nur Wechsel zählen, die die Verzögerung überdauert (= wirklich pausiert) haben
                self._window_flips.append(dt_util.utcnow())
            _LOGGER.info(
                "%s: Fenster %s", self.name, "offen – pausiere" if raw else "zu – fortsetzen"
            )
            delay = float(self.config[CONF_WINDOW_OPEN_DELAY if raw else CONF_WINDOW_CLOSE_DELAY])
            if self.window_logic and not self.monitor:
                # Überwachungsräume haben kein Thermostat: „Heizung pausiert" wäre dort falsch.
                self.fire_event("heating", {"state": "paused" if raw else "resumed"})
                if raw:
                    self.log(CAT_TARGET, tr("Heizung pausiert"), tr("Fenster seit {s} s offen", s=f"{delay:.0f}"))
                else:
                    self.log(CAT_TARGET, tr("Heizung läuft weiter"), tr("Fenster seit {s} s zu – Ziel {t}", s=f"{delay:.0f}", t=fmt_temp(self.plan()[1])))
            self._notify()
            self.hass.async_create_task(self._apply())
