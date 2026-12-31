"""Anwesenheit der Wohnung: Ortung, Abwesenheitsstufen, Vorheizen nach Ankunftszeit."""

from __future__ import annotations

from collections import deque
from datetime import datetime, timedelta
import logging
from typing import TYPE_CHECKING, Any

from homeassistant.core import Event, EventStateChangedData, callback
from homeassistant.util import dt as dt_util

from .const import (
    CONF_AWAY_DELAY,
    CONF_CALENDAR,
    CONF_GUESTS_ROOMS,
    CONF_HOME_OFFICE_CHECK,
    CONF_HOME_OFFICE_CHECK_KM,
    CONF_HOME_OFFICE_CHECK_MINUTES,
    CONF_HOME_SENSORS,
    CONF_LONG_AWAY_HOURS,
    CONF_PREHEAT_ETA_KM,
    CONF_PREHEAT_KM,
    CONF_PRESENCE_OFF,
    CONF_PRESENCE_SOURCE,
    CONF_ROOM_PERSONS,
    CONF_VACATION_HOURS,
    CONF_VACATION_KM,
    CONF_WORK_ZONE_MINUTES,
    CONF_WORK_ZONES,
    KIND_PRESENCE,
    PRESENCE_SOURCE_BOTH,
    PRESENCE_SOURCE_GPS,
    PRESENCE_SOURCE_WIFI,
    PRESENCE_SOURCES,
)
from .decision_log import (
    CAT_PRESENCE,
)
from .hub_calendar import CalendarMixin
from .logic import to_float
from .msg import N_, dec, tr
from .occupancy import KIND_MMWAVE, KIND_PIR
from .planning import (
    AWAY_STAGES,
    CAL_AWAY,
    CAL_HOME,
    STAGE_AWAY_LONG,
    STAGE_AWAY_SHORT,
    STAGE_GUESTS,
    STAGE_HOME,
    STAGE_PREHEAT,
    Fix,
    PresenceInput,
    TrackerFilter,
    approaching,
    eta_minutes,
    haversine_km,
    presence_stage,
)
from .shared import all_hubs

if TYPE_CHECKING:
    pass


_LOGGER = logging.getLogger(__name__)

PREHEAT_HOLD = timedelta(minutes=90)

STAGE_TEXT = {
    STAGE_HOME: N_("jemand da"),
    STAGE_GUESTS: N_("Gäste da"),
    STAGE_PREHEAT: N_("Vorheizen"),
    STAGE_AWAY_SHORT: N_("kurz weg"),
    STAGE_AWAY_LONG: N_("länger weg"),
}


class PresenceMixin(CalendarMixin):
    """Anwesenheits-Teil der Zentrale."""

    @callback
    def _on_tracker_change(self, event: Event[EventStateChangedData]) -> None:
        # Kalender-Termin geändert: Cache verwerfen, damit sofort neu gelesen wird.
        if event.data.get("entity_id") == self.opt(CONF_CALENDAR):
            self._calendar_fetched = None
            self._calendar_fetch_pending = False
        self._evaluate_presence()

    @callback
    def _on_presence_tick(self, _now: datetime) -> None:
        # Anwesenheitsprofil: bei jedem Takt ein Messpunkt (nur ja/nein, keine Namen).
        self.presence_profile.mark(_now, self.stage not in AWAY_STAGES and not self.vacation)
        self.expire_visits()
        self._evaluate_presence()
        self.check_storm()  # Unwetter bei offenem Fenster
        self._check_presence_sleep()  # belegtes Schlafzimmer = Bettzeit
        for room in list(self.rooms.values()):
            room.record_usage()  # Nutzungsprofil (nur Räume mit Melder)
        if self.sleep_signals:
            self._handle_signal(self.signals.tick(dt_util.now()))

    def _km_from_home(self, lat: float, lon: float) -> float | None:
        """Entfernung zum Zuhause (für die Diagnose statt Koordinaten)."""
        geo = self._zone_geo()
        if geo is None:
            return None
        return round(haversine_km(lat, lon, geo[0], geo[1]), 1)

    def _zone_geo(self) -> tuple[float, float, float] | None:
        state = self.hass.states.get(self.zone) if self.zone else None
        if state is None:
            return None
        lat = to_float(state.attributes.get("latitude"))
        lon = to_float(state.attributes.get("longitude"))
        radius = to_float(state.attributes.get("radius")) or 100.0
        if lat is None or lon is None:
            return None
        return lat, lon, radius

    def _trackers_for(self, person: str) -> list[str]:
        """Handys/Geräte einer Person – auch wenn direkt ein Tracker eingetragen ist."""
        state = self.hass.states.get(person)
        if state is not None and not person.startswith("person."):
            return [person]
        return list((state.attributes.get("device_trackers") if state else None) or [])

    def _work_zone_hold(self, person: str, now: datetime) -> bool:
        """Ist die Person seit genug Minuten an einem eingetragenen Arbeitsplatz?

        Dann kommt sie so schnell nicht zurück: kein Vorheizen, keine Wartezeit.
        """
        zones = list(self.opt(CONF_WORK_ZONES) or [])
        if not zones:
            return False
        names = set()
        for zone in zones:
            state = self.hass.states.get(zone)
            if state is not None:
                names.add(str(state.attributes.get("friendly_name") or state.name or ""))
        names.discard("")
        if not names:
            return False
        inside = any(
            (st := self.hass.states.get(tracker)) is not None and st.state in names
            for tracker in self._trackers_for(person)
        )
        if not inside:
            self._work_since.pop(person, None)
            return False
        since = self._work_since.setdefault(person, now)
        return (now - since) >= timedelta(minutes=float(self.opt(CONF_WORK_ZONE_MINUTES) or 0))

    @property
    def presence_source(self) -> str:
        """Woher kommt „zu Hause“: GPS, WLAN/Router oder beides (#79)."""
        source = self.opt(CONF_PRESENCE_SOURCE) or PRESENCE_SOURCE_BOTH
        return source if source in PRESENCE_SOURCES else PRESENCE_SOURCE_BOTH

    def _person_status(self, person: str, geo: tuple[float, float, float] | None, now: datetime) -> dict[str, Any]:
        """Ist eine Person da? Je nach Quelle über GPS-Entfernung und/oder WLAN-/Router-Tracker."""
        state = self.hass.states.get(person)
        name = state.name if state else person
        present = False
        distance: float | None = None
        source = self.presence_source
        use_gps = source != PRESENCE_SOURCE_WIFI and geo is not None
        use_wifi = source != PRESENCE_SOURCE_GPS
        via: str | None = None
        if state is not None and not person.startswith("person."):
            # Kein person.*, sondern ein Gerätetracker direkt: als einzige Quelle nehmen
            trackers = [person]
        else:
            trackers = list((state.attributes.get("device_trackers") if state else None) or [])
        for tracker in trackers:
            tstate = self.hass.states.get(tracker)
            if tstate is None:
                continue
            lat = to_float(tstate.attributes.get("latitude"))
            lon = to_float(tstate.attributes.get("longitude"))
            if lat is None or lon is None:
                # WLAN-/Router-/Bluetooth-Tracker: keine Position, aber „im Netz“ = zu Hause
                if use_wifi and tstate.state == "home":
                    present = True
                    via = via or "wifi"
                continue
            if not use_gps:
                continue
            when = getattr(tstate, "last_reported", None) or tstate.last_updated
            accuracy = to_float(tstate.attributes.get("gps_accuracy")) or 0.0
            flt = self._filters.setdefault(tracker, TrackerFilter())
            if self._seen.get(tracker) != when:
                self._seen[tracker] = when
                if not flt.feed(Fix(lat, lon, when, accuracy)):
                    _LOGGER.debug("%s: Ortung von %s verworfen (Sprung/ungenau)", name, tracker)
                    last = self._reject_logged.get(tracker)
                    if last is None or now - last > timedelta(hours=1):
                        self._reject_logged[tracker] = now
                        far = haversine_km(lat, lon, geo[0], geo[1]) if lat is not None and lon is not None else None
                        self.log.add(
                            CAT_PRESENCE,
                            tr("Ortung von {name} ignoriert", name=name),
                            (tr("{tracker}: Sprung auf {km} km", tracker=tracker, km=f"{far:.0f}") if far is not None else tracker)
                            + (tr(", Genauigkeit {m} m", m=f"{accuracy:.0f}") if accuracy > 200 else tr(" – zu schnell für echte Bewegung (z. B. VPN)"))
                            + tr("; wird erst übernommen, wenn sie 30 min stabil bleibt"),
                        )
            fix = flt.accepted
            if fix is None:
                continue
            dist = haversine_km(fix.lat, fix.lon, geo[0], geo[1])
            if dist * 1000 <= geo[2] + min(fix.accuracy, 100.0):
                present = True
                via = "gps"
            distance = dist if distance is None else min(distance, dist)
        if use_wifi and not present and distance is None and state is not None and state.state == "home":
            # Ohne GPS (z. B. nur WLAN/Router) ist der Personen-Zustand die einzige Quelle.
            # Sobald Koordinaten vorliegen, entscheidet oben die echte Entfernung.
            present = True
        hist = self._history.setdefault(person, deque(maxlen=60))
        if distance is not None and (not hist or abs(hist[-1][1] - distance) > 0.05):
            hist.append((now, distance))
        while hist and now - hist[0][0] > timedelta(minutes=45):
            hist.popleft()
        return {
            "name": name,
            "present": present,
            "distance_km": round(distance, 1) if distance is not None else None,
            "approaching": approaching(list(hist), now) if distance is not None else False,
            "eta_min": eta_minutes(list(hist), now) if distance is not None and not present else None,
            "place": self._person_place(state),
            "source": via or ("state" if present else None),
            "trackers": trackers,
        }

    def _person_place(self, state: Any) -> str:
        """Wo ist die Person? Zonenname, „home", „away" oder „unknown" – für die Chips."""
        if state is None:
            return "unknown"
        for zone_id in state.attributes.get("in_zones") or []:
            if zone_id == "zone.home":
                continue
            zone = self.hass.states.get(zone_id)
            if zone is not None:
                return str(zone.attributes.get("friendly_name") or zone.name)
        raw = str(state.state)
        if raw == "home":
            return "home"
        if raw == "not_home":
            return "away"
        if raw in ("unknown", "unavailable", ""):
            return "unknown"
        return raw

    def _evaluate_presence(self, initial: bool = False) -> None:
        self._maybe_refresh_calendar()
        cal = self.calendar_mode
        now = dt_util.utcnow()
        geo = self._zone_geo()
        self._work_bypass = False
        # Harter Schalter: keine Auswertung, keine Absenkung, kein Vorheizen (Issue #10)
        # Ohne Koordinaten der Heimzone geht nur „nur WLAN“ (#79)
        if self.opt(CONF_PRESENCE_OFF) or not self.presence_configured or (geo is None and self.presence_source != PRESENCE_SOURCE_WIFI):
            self.persons = {}
            self.sensed = []
            self._cal_home_away_since = None
            self._cal_home_expired = False
            new = STAGE_HOME
            anyone = True
        else:
            # Beim Start ist der Kalender noch nicht abgefragt (der Abruf läuft als Task).
            # Dann die aus dem Speicher wiederhergestellte Stufe stehen lassen: sonst rechnet
            # ein Durchlauf mit calendar_mode=None und senkt die Wohnung für eine Sekunde ab,
            # bis „Homeoffice/zu Hause“ bekannt ist (im Log: Gäste → kurz weg → Gäste).
            # Der Kalenderabruf wertet danach selbst neu aus (siehe ``async_check_calendar``).
            if self.opt(CONF_CALENDAR) and self._calendar_fetched is None:
                return
            self.persons = {p: self._person_status(p, geo, now) for p in self.residents}
            phones = any(p["present"] for p in self.persons.values())
            # Präsenzmelder: jemand ist zu Hause, auch ohne Handy (nicht im Urlaub – Katze, Blumengießer)
            self.sensed = [] if (self.vacation or cal == CAL_AWAY) else self.sensed_rooms()
            anyone = phones or bool(self.sensed)
            # Arbeitsplatz: dort ist niemand „auf dem Weg nach Hause“
            at_work = [p for p in self.persons if self._work_zone_hold(p, now)]
            # Erst wenn wirklich alle Bewohner am Arbeitsplatz sind, ist keine Rückkehr
            # zu erwarten. Steht nur eine Person dort und die andere ist gerade kurz weg,
            # muss die normale Wartezeit weiter laufen (Issue #61).
            self._work_bypass = bool(at_work) and not anyone and len(at_work) == len(self.persons)
            for p in at_work:
                self.persons[p]["approaching"] = False
                self.persons[p]["eta_min"] = None
            self._auto_vacation(anyone, now)
            self._update_calendar_home(cal, anyone, now)
            if anyone:
                if self._was_present is False and self.vacation and phones:
                    _LOGGER.info("Ankunft – Urlaub beendet")
                    self.vacation = False
                    self.log.add(CAT_PRESENCE, tr("Urlaub beendet"), tr("jemand ist angekommen"))
                self.last_present = now
                self._preheat_until = None
            elif self.last_present is None:
                self.last_present = now  # Erster Start: als gerade gegangen werten
            # Vorheizen: jemand nähert sich und ist nah genug
            near = [
                p for p in self.persons.values()
                if p["distance_km"] is not None and p["distance_km"] <= float(self.opt(CONF_PREHEAT_KM))
            ]
            coming = [p for p in near if p["approaching"]]
            # Nach Ankunftszeit: so früh, wie der langsamste Raum zum Aufheizen braucht.
            # Eigene harte Obergrenze – 0 schaltet diesen Weg komplett aus. Damit lässt sich
            # das frühe Vorheizen im Außendienst abschalten oder enger begrenzen.
            need = self.preheat_needed_minutes()
            eta_limit = to_float(self.opt(CONF_PREHEAT_ETA_KM)) or 0.0
            timely = [
                p for p in self.persons.values()
                if eta_limit > 0 and p not in near and p["approaching"] and p.get("eta_min") is not None
                and need is not None and p["distance_km"] is not None and p["distance_km"] <= eta_limit
                and p["eta_min"] <= need + 10
            ]
            if not anyone and (coming or timely):
                if self._preheat_until is None:
                    who = (coming or timely)[0]
                    self._preheat_reason = (
                        tr("{who} ist in ~{eta} min da, Aufheizen dauert ~{need} min", who=who["name"], eta=f"{who['eta_min']:.0f}", need=need)
                        if who in timely else None
                    )
                self._preheat_until = now + PREHEAT_HOLD
                self._preheat_by = (coming or timely)[0]["name"]
            if self._preheat_until and (now > self._preheat_until or not (near or timely)):
                self._preheat_until = None
            if self._presence_since is None:
                self._presence_since = now
            started = now - self._presence_since > timedelta(minutes=15)
            if started and not anyone and not self.sensed and self.persons and self.presence_source != PRESENCE_SOURCE_WIFI:
                blind = [p for p in self.persons.values() if p["distance_km"] is None]
                stale = self._blind_logged is None or now - self._blind_logged > timedelta(hours=6)
                if len(blind) == len(self.persons) and stale:
                    self._blind_logged = now
                    self.log.add(
                        CAT_PRESENCE,
                        tr("Keine Ortung verfügbar"),
                        tr(
                            "Kein Handy der Bewohner meldet einen Standort – Standortfreigabe („Immer“), VPN oder Zonenradius prüfen."
                        ),
                    )
            minutes = (now - self.last_present).total_seconds() / 60 if self.last_present else None
            new = presence_stage(
                PresenceInput(
                    configured=True,
                    anyone_present=anyone,
                    minutes_since_present=minutes,
                    # Am Arbeitsplatz wartet niemand auf eine Rückkehr: sofort „weg“
                    away_delay_min=0.0 if self._work_bypass else float(self.opt(CONF_AWAY_DELAY)),
                    long_away_hours=float(self.opt(CONF_LONG_AWAY_HOURS)),
                    vacation=self.vacation or cal == CAL_AWAY,
                    guests=self.guests_here,
                    calendar_home=cal == CAL_HOME and not self._cal_home_expired,
                    preheat=self._preheat_until is not None,
                )
            )
        if anyone and self._was_present is False and not initial:
            # Jemand ist (wieder) da: offene Fenster nachträglich als Nachtlüften werten.
            for room in list(self.rooms.values()):
                room._recheck_night_airing()
        self._was_present = anyone
        # Anwesenheitsprofil: nur „jemand da“ oder nicht – keine Namen.
        self.presence_profile.mark(dt_util.now(), anyone and not self.vacation)
        if new != self.stage:
            old, self.stage = self.stage, new
            _LOGGER.info("Anwesenheit: %s → %s", old, new)
            self.log.add(
                CAT_PRESENCE,
                tr("Anwesenheit: {old} → {new}", old=tr(STAGE_TEXT.get(old, old)), new=tr(STAGE_TEXT.get(new, new))),
                self._presence_why(new),
                stage=new,
            )
            if not initial:
                self._announce_stage(old, new)
                if new == STAGE_HOME and old in (*AWAY_STAGES, STAGE_PREHEAT):
                    self.insights.on_arrival()
                if new == STAGE_PREHEAT:
                    self.insights.on_preheat()
            self._save()
            self._changed()
        else:
            self._save()
            self._changed(rooms=False)

    def _update_calendar_home(self, cal: str | None, anyone: bool, now: datetime) -> None:
        """Kalender-„jemand ist zu Hause“ auf Bewährung: prüfen, ob wirklich jemand da ist.

        Der Kalender ist der Rückfall, wenn keine Ortung verfügbar ist (Handy aus, kein
        Tracker, Gast ohne Handy). Sind dagegen alle Bewohner nachweislich weit weg und
        kommt niemand näher, gilt der Termin nach der eingestellten Zeit als überholt und
        die Wohnung wird normal abgesenkt. Der Schalter „Gäste da“ und ein von Hand
        eingeschaltetes Homeoffice bleiben davon unberührt.

        Die Prüfzeit wird *angehalten*, nicht zurückgesetzt, wenn eine Ortung kurz
        aussetzt oder jemand kurz „kommt näher“ meldet (GPS-Wackler): sonst käme die
        Frist bei lebendiger Ortung nie zum Ablauf. Zurückgesetzt wird nur, wenn jemand
        da ist oder wieder in die Nähe kommt. Die Frist selbst wird gespeichert, damit
        ein Neustart sie nicht wieder auf null stellt.
        """
        manual = self.home_office or self.home_office_entity_on()
        if (
            cal != CAL_HOME
            or not self.opt(CONF_HOME_OFFICE_CHECK)
            or manual
            or self.guests_here
            or self.vacation
            or anyone
            or not self.persons
        ):
            self._cal_home_away_since = None
            self._cal_home_expired = False
            return
        km = float(self.opt(CONF_HOME_OFFICE_CHECK_KM) or 0)
        minutes = float(self.opt(CONF_HOME_OFFICE_CHECK_MINUTES) or 0)
        valid = [p for p in self.persons.values() if p.get("distance_km") is not None]
        far = (
            km > 0
            and len(valid) == len(self.persons)
            and all(p["distance_km"] > km for p in valid)
            and not any(p.get("approaching") for p in valid)
        )
        if far:
            if self._cal_home_away_since is None:
                self._cal_home_away_since = now
            if self._cal_home_expired or now - self._cal_home_away_since < timedelta(minutes=minutes):
                return
            self._cal_home_expired = True
            away_min = f"{minutes:.0f}"
            away_km = dec(km, 0 if float(km).is_integer() else 1)
            self.log.add(
                CAT_PRESENCE,
                tr("Kalender-Heim gilt nicht mehr"),
                tr("alle Bewohner seit {m} min weiter als {km} km weg – abgesenkt", m=away_min, km=away_km),
            )
            return
        # Jemand ist wieder in der Nähe: der Termin ist wieder glaubwürdig.
        if km > 0 and any(p["distance_km"] <= km for p in valid):
            self._cal_home_away_since = None
            self._cal_home_expired = False
        # Sonst (Ortung kurz unbekannt oder Annäherungs-Flackern): Frist anhalten, nicht zurücksetzen.

    def _auto_vacation(self, anyone: bool, now: datetime) -> None:
        """Urlaub erkennen: alle Bewohner weit weg – und das schon eine Weile.

        Bewusst nicht relativ zum Zonenradius (100 m): „doppelt so weit" wäre der Supermarkt.
        Ohne gültige Ortung aller Bewohner wird nichts erkannt – ein Handy, das zu Hause
        liegen bleibt, soll keinen Urlaub auslösen.
        """
        km = float(self.opt(CONF_VACATION_KM) or 0)
        if km <= 0 or not self.persons:
            self._far_since = None
            return
        valid = [p for p in self.persons.values() if p.get("distance_km") is not None]
        far = (
            len(valid) == len(self.persons)
            and all(p["distance_km"] > km for p in valid)
            and not any(p.get("approaching") for p in valid)
        )
        if anyone or not far:
            self._far_since = None
            return
        if getattr(self, "_far_since", None) is None:
            self._far_since = now
            return
        hours = float(self.opt(CONF_VACATION_HOURS) or 12)
        if not self.vacation and now - self._far_since >= timedelta(hours=hours):
            self.vacation = True
            self.log.add(
                CAT_PRESENCE,
                tr("Urlaub erkannt"),
                tr(
                    "alle Bewohner seit {h} h weiter als {km} km entfernt",
                    h=f"{hours:.0f}",
                    km=f"{km:.0f}",
                ),
            )
            self._save()

    def room_person_present(self, entity_id: str) -> bool:
        """Zählt für „Gilt für Personen“: Person zu Hause – oder Schalter/Präsenz-Sensor an (#53)."""
        if entity_id.startswith("person."):
            return bool(self.persons.get(entity_id, {}).get("present"))
        state = self.hass.states.get(entity_id)
        return state is not None and state.state in ("on", "home")

    def _person_preheats(self, entity_id: str) -> bool:
        """Person fährt heran und ist im Vorheiz-Umkreis (wie fürs Vorheizen der Wohnung)."""
        p = self.persons.get(entity_id) or {}
        if not p.get("approaching") or p.get("present"):
            return False
        if self.stage == STAGE_PREHEAT:
            return True
        dist = p.get("distance_km")
        return dist is not None and dist <= float(self.opt(CONF_PREHEAT_KM))

    def room_persons_missing(self, entry_id: str) -> list[str]:
        """Namen der zugeordneten Personen, wenn der Raum nur wegen ihnen abgesenkt ist."""
        room = self.rooms.get(entry_id)
        if room is None or self.guests_here or self.stage in AWAY_STAGES:
            return []
        persons = list(room.config.get(CONF_ROOM_PERSONS) or [])
        if not persons or any(self.room_person_present(p) for p in persons):
            return []
        out = []
        for p in persons:
            name = self.persons.get(p, {}).get("name")
            if not name:
                state = self.hass.states.get(p)
                name = state.name if state is not None else p
            out.append(str(name))
        return out

    def stage_for_room(self, entry_id: str) -> str:
        """Stufe für einen Raum – „Gäste da" kann auf ausgewählte Räume begrenzt sein.

        Ohne Auswahl gilt sie wie bisher für die ganze Wohnung.
        """
        # Raum gehört bestimmten Personen: ist keine von ihnen da, wird abgesenkt – auch wenn
        # andere Bewohner zu Hause sind (Kinderzimmer, Gästezimmer).
        room = self.rooms.get(entry_id)
        if room is not None and not self.guests_here:
            persons = list(room.config.get(CONF_ROOM_PERSONS) or [])
            if persons and not any(self.room_person_present(p) for p in persons):
                # Fährt eine zugeordnete Person heran, wird auch ihr Raum vorgeheizt – auch wenn
                # schon jemand anderes zu Hause ist (sonst kühlte das Kinderzimmer ab, sobald ein
                # Elternteil vor dem Kind ankommt).
                if not self.vacation and any(self._person_preheats(p) for p in persons):
                    return STAGE_PREHEAT
                return STAGE_AWAY_LONG if self.stage == STAGE_AWAY_LONG else STAGE_AWAY_SHORT
        if self.stage != STAGE_GUESTS:
            return self.stage
        # Unbekannte Kennungen (z. B. „undefined“ aus einer alten Karte) zählen nicht als Auswahl
        chosen = [r for r in (self.opt(CONF_GUESTS_ROOMS) or []) if r and r not in ("undefined", "null")]
        if chosen and entry_id not in chosen:
            minutes = (
                (dt_util.utcnow() - self.last_present).total_seconds() / 60 if self.last_present else None
            )
            if minutes is None or minutes < float(self.opt(CONF_AWAY_DELAY)):
                return STAGE_HOME
            return (
                STAGE_AWAY_LONG
                if minutes >= float(self.opt(CONF_LONG_AWAY_HOURS)) * 60
                else STAGE_AWAY_SHORT
            )
        return self.stage

    def note_trv_blip(self, room: Any, seconds: float) -> None:
        """Ein Thermostat war kurz weg. Waren es alle gleichzeitig, ist es die Verbindung."""
        now = dt_util.utcnow()
        self._blips[room.entry.entry_id] = now
        rooms = list(self.rooms)
        if len(rooms) < 2:
            return
        recent = [eid for eid in rooms if (t := self._blips.get(eid)) and now - t <= timedelta(seconds=20)]
        if len(recent) < len(rooms):
            return
        if self.connection_blips and now - self.connection_blips[-1][0] <= timedelta(seconds=30):
            return
        self.connection_blips.append((now, seconds))
        self.insights.count("", "blips", home=True)
        day = [b for b in self.connection_blips if now - b[0] <= timedelta(hours=24)]
        if self._blip_logged is None or now - self._blip_logged >= timedelta(minutes=30):
            self._blip_logged = now
            self.log.add(
                "device",
                tr("Kurze Verbindungsunterbrechung zu allen Thermostaten"),
                tr("{s} s – heute {n}× (Zigbee2MQTT, MQTT oder VPN); die Regelung holt alles nach", s=f"{seconds:.0f}", n=len(day)),
                level="info",
            )

    def preheat_needed_minutes(self) -> int | None:
        """Längste gelernte Aufheizzeit aller Räume (None = noch nichts gelernt)."""
        needs = [n for r in list(self.rooms.values()) if (n := r.heatup_needed()) is not None]
        return max(needs) if needs else None


    def _presence_why(self, stage: str) -> str:
        parts = []
        if self.calendar_mode:
            parts.append(tr("Kalender: „{s}“", s=self.calendar_summary))
        if self.calendar_mode == CAL_HOME and self._cal_home_expired:
            parts.append(tr("Kalender-Heim gilt nicht – alle Bewohner weit weg"))
        if stage == STAGE_GUESTS and self.guests:
            # Nur der Schalter – ein Homeoffice-Termin im Kalender steht schon oben und darf
            # nicht als „Schalter ist an“ erscheinen.
            parts.append(tr("Schalter „Gäste da“ ist an"))
        if stage == STAGE_GUESTS and self.active_visits():
            parts.append(tr("Besuch über den Gastzugang"))
        if self.vacation:
            parts.append(tr("Urlaub ist an"))
        if stage == STAGE_PREHEAT and self._preheat_by:
            parts.append(self._preheat_reason or tr("{who} nähert sich (Vorheizen ab {km} km)", who=self._preheat_by, km=f"{float(self.opt(CONF_PREHEAT_KM)):.0f}"))
        for p in self.persons.values():
            if p["present"]:
                parts.append(tr("{name} ist da", name=p["name"]))
            elif p["distance_km"] is not None:
                parts.append(tr("{name} {km} km entfernt", name=p["name"], km=dec(p["distance_km"])) + (tr(" und kommt näher") if p["approaching"] else ""))
            else:
                parts.append(tr("{name}: Ort unbekannt", name=p["name"]))
        if stage in AWAY_STAGES and self.last_present:
            if stage == STAGE_AWAY_SHORT and self._work_bypass:
                parts.append(tr("alle am Arbeitsplatz – keine Wartezeit"))
            else:
                mins = (dt_util.utcnow() - self.last_present).total_seconds() / 60
                parts.append(
                    tr("seit {h} h niemand da", h=f"{mins / 60:.0f}") if mins >= 120 else tr("seit {m} min niemand da (Wartezeit {w} min)", m=f"{mins:.0f}", w=f"{float(self.opt(CONF_AWAY_DELAY)):.0f}")
                )
        if self.sensed:
            parts.append(tr("Präsenzmelder: jemand in {rooms}", rooms=", ".join(self.sensed)))
        if not self.presence_configured:
            parts.append(tr("Anwesenheit nicht eingerichtet – gilt als da"))
        return "; ".join(parts)

    def _announce_stage(self, old: str, new: str) -> None:
        if self.calendar_mode == CAL_HOME and self._cal_home_expired and new in AWAY_STAGES:
            # Eine Meldung statt „Alle weg“ + Extrameldung – mit dem Grund (Kalender-Termin).
            km = float(self.opt(CONF_HOME_OFFICE_CHECK_KM) or 0)
            minutes = float(self.opt(CONF_HOME_OFFICE_CHECK_MINUTES) or 0)
            self.notify(
                KIND_PRESENCE,
                tr("🏠 Homeoffice im Kalender, aber niemand da"),
                tr(
                    "Alle sind seit {m} min mehr als {km} km weg – die Heizung{where} ist abgesenkt.",
                    m=f"{minutes:.0f}",
                    km=dec(km, 0 if float(km).is_integer() else 1),
                    where=self._where(),
                ),
            )
        elif new == STAGE_AWAY_SHORT:
            self.notify(KIND_PRESENCE, tr("🏠 Alle weg"), tr("Heizung{where} ist abgesenkt (kurze Abwesenheit).", where=self._where()))
        elif new == STAGE_AWAY_LONG:
            self.notify(KIND_PRESENCE, tr("🧳 Länger weg"), tr("Heizung{where} ist auf die Abwesenheits-Temperatur abgesenkt.", where=self._where()))
        elif new == STAGE_PREHEAT:
            who = self._preheat_by or tr("Jemand")
            dist = next((p["distance_km"] for p in self.persons.values() if p["name"] == who), None)
            extra = f" ({dist:.0f} km)" if dist is not None else ""
            self.notify(KIND_PRESENCE, tr("🚗 {who} kommt{extra}", who=who, extra=extra), tr("Heize schon mal vor."))
        elif old in AWAY_STAGES and new == STAGE_HOME:
            self.notify(KIND_PRESENCE, tr("👋 Willkommen"), tr("Räume heizen wieder auf Wunschtemperatur."))

    def _where(self) -> str:
        """„ in <Wohnung>“ – nur wenn es mehrere Wohnungen gibt."""
        return tr(" in {name}", name=self.name) if len(all_hubs(self.hass)) > 1 else ""

    @property
    def away(self) -> bool:
        return self.stage in AWAY_STAGES

    @property
    def nobody_home(self) -> bool:
        """Niemand da (auch während der Wartezeit/beim Vorheizen)."""
        if (
            not self.presence_configured
            or self.guests_here
            or self.calendar_home
            or self.home_office_active
        ):
            return False
        return not any(p.get("present") for p in self.persons.values()) and not self.sensed

    def sensed_rooms(self) -> list[str]:
        """Räume, in denen ein Präsenzmelder gerade jemanden sieht (je nach Einstellung nur mmWave)."""
        mode = self.opt(CONF_HOME_SENSORS) or "mmwave"
        if mode == "off":
            return []
        kinds = (KIND_MMWAVE, KIND_PIR) if mode == "all" else (KIND_MMWAVE,)
        return [r.name for r in self.rooms.values() if r.presence_sensors and r.seen_recently(kinds)]

    def on_room_presence(self) -> None:
        """Ein Raum meldet: jemand gekommen oder gegangen."""
        if self.presence_configured:
            self._evaluate_presence()

    def set_vacation(self, on: bool) -> None:
        self.vacation = on
        self._evaluate_presence()
        self._save()
        self._changed()

    def set_home_office(self, on: bool) -> None:
        """Schalter „Homeoffice“: im eingestellten Fenster Wunsch statt Zeitplan.

        Aus während eines Kalender-Termins (#130): gilt bis zum Ende dieses Termins.
        """
        self.home_office = on
        if on:
            self.home_office_skip = False
        elif self.calendar_mode == "home":
            self.home_office_skip = True
            self.log.add(CAT_PRESENCE, tr("Homeoffice aus"), tr("gilt bis zum Ende des Kalendertermins „{s}“", s=self.calendar_summary or ""))
        self._evaluate_presence()
        self._save()
        self._changed()

    def set_guests(self, on: bool) -> None:
        self.guests = on
        self._evaluate_presence()
        self._save()
        self._changed()
