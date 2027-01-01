"""Thermostat ansteuern: Zustand lesen, Ein/Aus-Art, Presets, Offset, Schutz gegen Endlosschleifen."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.components import persistent_notification
from homeassistant.const import ATTR_ENTITY_ID, ATTR_TEMPERATURE
from homeassistant.core import State, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

from .const import (
    CAL_HYSTERESIS,
    CAL_OFFSET,
    CAL_TARGET,
    CONF_FOLLOW_TRV,
    CONF_HYSTERESIS_K,
    CONF_KEEP_MODE,
    CONF_NOTIFY,
    CONF_OFF_METHOD,
    CONF_OFF_TEMP,
    CONF_OFFSET_MIN_INTERVAL,
    CONF_OFFSET_STEADY,
    CONF_OFFSET_THRESHOLD,
    CONF_ON_PRESET,
    CONF_SOLAR_FACADE,
    CONF_TARGET_VIA,
    DOMAIN,
    KEEP_MODE_PLATFORMS,
    KIND_HEALTH,
    KIND_TRV_FAILURE,
    OFF_AUTO,
    OFF_HVAC,
    OFF_MIN_TEMP,
    OFF_PRESET,
    OFF_SETPOINT,
    OFF_SOURCE_TRV,
    OFF_TEMP_DEFAULT,
    OFFSET_DEAD_K,
    OFFSET_MATCH_TOLERANCE,
    OFFSET_MAX,
    OFFSET_MIN,
    OFFSET_STEP,
    OFFSET_TRIAL_MAX_MIN,
    OFFSET_TRIAL_MIN,
    OFFSET_TRIAL_STEP_K,
    ON_PRESET_AUTO,
    ON_PRESET_AVOID,
    ON_PRESET_CANDIDATES,
    OVERHEAT_TRIM_AT,
    OVERHEAT_TRIM_K,
    PRESET_GRACE_SECONDS,
    SETPOINT_MATCH_TOLERANCE,
    SHIFT_MAX_K,
    SIBLING_ECHO_MINUTES,
    SLOW_RETRY_INTERVAL,
    VALVE_HEATING_MIN,
)
from .decision_log import (
    CAT_DEVICE,
    CAT_MANUAL,
    fmt_temp,
)
from .health import TRV_SCHEDULE_MODES
from .logic import (
    calc_offset,
    calc_steady_offset,
    choose_on_preset,
    clamp,
    compensated_shift,
    device_step,
    is_valid,
    offset_has_effect,
    round_device,
    setpoint_tolerance,
    to_float,
    trv_reading_moved,
    values_match,
)
from .msg import dec, tr
from .planning import (
    AWAY_STAGES,
)
from .room_zones import ctl
from .state_hold import StateHold
from .sync import SyncJob

_LOGGER = logging.getLogger(__name__)

MANUAL_OVERRIDE = timedelta(hours=3)  # Drehen am Regler während Absenkung
# Presets, in denen das Thermostat auf den gesendeten Sollwert regelt – gleichwertig.
# Tuya-TRVs (z. B. TRV602Z) springen beim Sollwert-Setzen selbst zwischen eco und comfort.
HEAT_PRESETS = frozenset({"manual", "heat", "eco", "comfort", "none"})
PRESET_FIGHT_COUNT = 4  # so oft springt das Thermostat selbst aufs gleiche Preset …
PRESET_FIGHT_WINDOW = timedelta(minutes=10)  # … in dieser Zeit → nicht mehr dagegen ankämpfen
PRESET_BACKOFF = timedelta(minutes=30)
SEND_LIMIT = 40  # mehr Befehle in 10 min → Bremse
SEND_WINDOW = timedelta(minutes=10)
SEND_BACKOFF = timedelta(minutes=15)


# Eigene Schreibvorgänge kommen als Gerätemeldung zurück: ein TRVZB schaltet beim Sollwert
# selbst von „off" auf „heat". Eine solche Meldung darf nicht als Handeingriff gelten – sonst
# wird der Raum eingeschaltet, obwohl der Nutzer ihn ausgeschaltet hatte (Issue #37).
# Die Frist skaliert mit dem Meldetakt, weil langsame Geräte erst beim nächsten Poll melden.
OWN_WRITE_GRACE = 90.0  # s (Mindestwert)
TRIM_REFUSED_HOURS = 24  # #128: so lange keine Zurücknahme, wenn das Gerät sie nicht annimmt
# Ein Handeingriff gilt erst, wenn der Wert so lange unverändert am Gerät steht.
# Tuya-Thermostate zählen zum Tageswechsel (00:05) ihre Sollwerte durch – drei Werte in
# vier Sekunden; ohne diese Frist würde jeder davon als „Am Thermostat gedreht" übernommen.
MANUAL_STABLE_SECONDS = 45.0


class TrvMixin:
    """Thermostat-Teil des Raum-Controllers."""

    # ================================================================ Zustände
    def _trv_state(self) -> State | None:
        """Zustand des Thermostats – bei kurzem Aussetzer (< 3 min) der letzte gültige."""
        hold = self.__dict__.get("_trv_hold")
        if hold is None:
            hold = self._trv_hold = StateHold()
        return hold.get(self.hass, self.trv)

    def trv_reachable(self) -> bool:
        """Wirklich erreichbar (ohne Überbrückung) – Voraussetzung zum Schreiben."""
        if not self.trv:
            return False
        state = self.hass.states.get(self.trv)
        return state is not None and is_valid(state.state)

    def _trv_attr(self, attr: str, default: Any = None) -> Any:
        state = self._trv_state()
        return state.attributes.get(attr, default) if state else default

    def trv_available(self) -> bool:
        """TRV erreichbar? (Überwachungsräume haben keins)"""
        if not self.trv:
            return False
        state = self._trv_state()
        return state is not None and is_valid(state.state)

    @property
    def trv_min(self) -> float:
        return to_float(self._trv_attr("min_temp")) or 5.0

    @property
    def trv_max(self) -> float:
        return to_float(self._trv_attr("max_temp")) or 30.0

    @property
    def trv_temperature(self) -> float | None:
        """Vom TRV gemeldete Ist-Temperatur (inkl. Offset)."""
        return to_float(self._trv_attr("current_temperature"))

    def _shift_for(self, target: float) -> float:
        """Anzuwendender Abgleich – beim Aufheizen nicht bremsen.

        Ohne brauchbaren Raumfühler (Ausfall, hängender Fühler, keiner eingetragen) regelt der Raum
        auf den Thermostatfühler selbst. Der Abgleich übersetzt aber gerade Raumfühler → Gerätefühler;
        im Notbetrieb würde er doppelt wirken: Im gemeldeten Fall stand bei 18 °C Ziel 19,5 °C am
        Bad-Thermostat (+1,3 K), obwohl das Gerät selbst schon 18,6 °C maß. Deshalb dann kein Abgleich.
        """
        if not self.ext_sensor_ok:
            return 0.0
        return compensated_shift(self.shift, target, ctl(self, self.current_temperature))

    @property
    def trv_step(self) -> float:
        """Schrittweite des Geräts – Moes BRT-100 kann nur ganze Grad, Tuya 0,5 K."""
        return device_step(self._trv_attr("target_temp_step"))

    @property
    def setpoint_tol(self) -> float:
        """Wie weit darf das Gerät vom Wunsch abweichen, ohne als „nicht bestätigt" zu gelten?"""
        return setpoint_tolerance(self.trv_step, SETPOINT_MATCH_TOLERANCE)

    @property
    def trv_target(self) -> float | None:
        """Sollwert, der gerade **am Thermostat** steht.

        Kann von Raumklimas Ziel abweichen – etwa wenn am Gerät ein eigener Zeitplan läuft,
        jemand von Hand gedreht hat oder ein Boost aktiv ist. Erklärt „Heizt“ trotz erreichtem Ziel.
        """
        return to_float(self._trv_attr("temperature"))

    @property
    def trv_expected_target(self) -> float | None:
        """Sollwert, der am Thermostat stehen **müsste** (Ziel + gelernter Abgleich).

        Die Gegenprobe zu :attr:`trv_target`: weichen beide dauerhaft ab, führt das Gerät einen
        eigenen Zeitplan oder hat den Wert nicht übernommen – sichtbar in den Attributen und in
        :func:`health.check_setpoint_ignored`.

        Maßgeblich ist der **zuletzt geschriebene** Wert, nicht der gerade berechnete (#104): Der
        Erwartungswert hängt an der Raumtemperatur und driftet mit jedem Messwert, während das Gerät
        nur alle 10–30 Minuten nachzieht. Glitt der Aufschlag nahe dem Ziel aus (`compensated_shift`),
        verschob schon ein halbes Kelvin den Erwartungswert um zwei Kelvin – die Prüfung lief der
        eigenen Regelung hinterher und meldete einen Fehler, den sie selbst erzeugt hatte.
        """
        if not self.trv:
            return None
        if self._written_restored:
            self._drop_stale_restored()
        last = self._last_written_setpoint()
        if last is not None:
            return last
        target = self.effective_target
        if self.floor_mode:
            # Ohne commit: die Prüfung darf den Takt des Schreibpfads nicht vorziehen (#104).
            last = getattr(self, "_floor_last_setpoint", None)
            if last is not None:
                return clamp(last, self.trv_min, self.trv_max)
            return clamp(self.floor_setpoint(target, commit=False), self.trv_min, self.trv_max)
        if self.cal_mode == CAL_HYSTERESIS:
            return self._hysteresis_setpoint(target, update=False)
        if self.overheat_trim_active:
            # Gerät heizt bei warmem Raum: der zurückgenommene Sollwert ist gewollt.
            target = max(self.trv_min, target - OVERHEAT_TRIM_K)
        if self.cal_mode == CAL_TARGET:
            # Denselben Abgleich benutzen wie der Schreibpfad: solange der Raum unter dem Ziel
            # liegt, wird kein negativer Abschlag angewandt – dann darf er auch nicht erwartet
            # werden, sonst meldet die Gegenprobe einen Fehler, den wir selbst erzeugt haben.
            return clamp(
                round_device(target + self._shift_for(target), self.trv_step), self.trv_min, self.trv_max
            )
        return clamp(target, self.trv_min, self.trv_max)

    def _drop_stale_restored(self) -> None:
        """#128: Nach dem Neustart geladenen „zuletzt geschriebenen“ Wert prüfen.

        Steht das Gerät beim ersten Messwert schon auf dem Wert, den Raumklima jetzt selbst
        berechnet, ist der gespeicherte Wert veraltet (z. B. noch vor einer Sollwert-Änderung).
        Dann zählt der aktuelle Erwartungswert, sonst bliebe die Warnung bis zum nächsten Schreiben.
        """
        actual = self.trv_target
        if actual is None or self._own_write_recent():
            return
        self._written_restored = False
        saved = self._last_written_target
        if saved is None:
            return
        tol = max(0.1, (self._step_of(self.trv) or self.trv_step or 0.5) / 2)
        self._last_written_target = None
        live = self.trv_expected_target
        if live is not None and values_match(actual, live, tol) and not values_match(saved, actual, tol):
            return  # veralteter Wert verworfen
        self._last_written_target = saved

    def _mark_own_write(self) -> None:
        """Zeitpunkt des letzten eigenen Schreibbefehls merken (Issue #37)."""
        self._own_write_at = dt_util.utcnow()

    def _last_written_setpoint(self) -> float | None:
        """Zuletzt an das Gerät geschriebener Sollwert – Referenz für die Gegenprobe (#104).

        Der live berechnete Erwartungswert driftet mit jedem Messwert; das Gerät zieht nur im
        Meldetakt nach. Deshalb wird gegen den Wert geprüft, den wir selbst geschrieben haben.
        """
        return to_float(getattr(self, "_last_written_target", None))

    def _own_write_recent(self) -> bool:
        """Kam die Gerätemeldung als Folge unseres eigenen Schreibens?"""
        at = getattr(self, "_own_write_at", None)
        if at is None:
            return False
        interval = float(getattr(self, "trv_expected_interval", 0) or 0)
        return (dt_util.utcnow() - at).total_seconds() < max(OWN_WRITE_GRACE, 2 * interval)

    def _device_own_program(self, state: State | None) -> bool:
        """Fährt das Gerät gerade seinen eingebauten Zeitplan (HVAC „auto“), obwohl Raumklima regeln soll?

        Nicht, wenn der Raum bewusst auf „Auto“ steht (Karten-Modus) oder wenn Raumklima selbst über
        ``comfort_temperature`` schreibt (TRV602Z – dort heißt der Regelmodus „auto“), und nur bei
        Geräten, die einen „heat“-Modus haben, auf den sich zurückstellen lässt.
        """
        if state is None or self.hvac_auto or self.target_via == "comfort_temperature":
            return False
        if str(state.state).lower() not in TRV_SCHEDULE_MODES:
            return False
        return "heat" in (state.attributes.get("hvac_modes") or [])

    def _detect_manual_change(self, old: State, new: State) -> None:
        """Änderungen direkt am TRV erkennen (nicht von uns gesendet)."""
        if self.sync.jobs or self.paused or self._apply_lock.locked():
            return
        if self._device_own_program(new):
            # Das Gerät ist in seinen eingebauten Zeitplan zurückgefallen (Tado: manuelle Einstellung
            # „bis zum nächsten Zeitblock“ abgelaufen). Der Sollwert kommt dann aus dem Geräteplan,
            # nicht von einer Hand am Thermostat – nicht als Wunsch übernehmen, sondern zurückstellen.
            new_t = to_float(new.attributes.get(ATTR_TEMPERATURE))
            if not self._device_own_program(old) or new_t != to_float(old.attributes.get(ATTR_TEMPERATURE)):
                self._own_program_events.append(dt_util.utcnow())
                self.log(
                    CAT_DEVICE,
                    tr("Thermostat folgt seinem eigenen Zeitplan ({t}) – zurückgestellt", t=fmt_temp(new_t) if new_t is not None else "–"),
                    tr("Gerät steht auf „Auto“; das ist kein Drehen am Thermostat"),
                )
            self.hass.async_create_task(self._apply())
            return
        if self._own_write_recent() and not self.hvac_on:
            # Gerät reagiert auf unseren eigenen Befehl (off → heat beim Sollwertschreiben):
            # kein Handeingriff – sonst schaltet sich ein ausgeschalteter Raum selbst ein.
            # Nur in diesem Fall: soll der Raum heizen, ist eine Gerätemeldung eine normale
            # Aktualisierung und darf nicht verschluckt werden (sonst bliebe ein echtes
            # „am Gerät einschalten" bis zu einer halben Stunde wirkungslos).
            _LOGGER.debug("%s: Gerätemeldung nach eigenem Schreiben – ignoriert", self.name)
            method = self._off_method()
            if not self._is_trv_off(new, method):
                # Das Gerät ist unserem Befehl nicht gefolgt, sondern hat von sich aus in den
                # Heizmodus geschaltet (typisch: Setzen der Minimaltemperatur beim Abschalten).
                # Ohne Nachziehen bleibt es bis zum nächsten Abgleich – bei einem 5-Minuten-Gerät
                # bis zu zehn Minuten – im Heizmodus stehen (Issue #37, Nachtrag).
                # Nur wenn das Gerät *nicht* aus ist: wäre es korrekt aus, würde jeder Poll einen
                # weiteren Schreibbefehl auslösen.
                self.hass.async_create_task(self._apply())
            return
        if self._own_write_recent():
            # Nach einem eigenen Schreibbefehl kommen manche Geräte (Tuya/Zigbee) in den
            # folgenden 90 s bis zwei Meldetakte lang mit abweichenden Zwischenwerten
            # zurück (z. B. 19,0 → 20,0 → 19,5 in einer Minute, mehrere Räume gleichzeitig).
            # Diese sind kein Handeingriff des Nutzers, sondern Rückmeldungen unserer
            # eigenen Befehle – als „Am Thermostat gedreht" würden sie den Wunsch still
            # überschreiben. Nur reine Sollwert-Meldungen ignorieren: ein Aus- oder
            # Preset-Wechsel am Gerät bleibt ein echter Handeingriff.
            method = self._off_method()
            if (
                old.attributes.get("preset_mode") == new.attributes.get("preset_mode")
                and self._is_trv_off(old, method) == self._is_trv_off(new, method)
            ):
                _LOGGER.debug("%s: Gerätemeldung im Nachlauf eines eigenen Schreibens – ignoriert", self.name)
                return
        method = self._off_method()
        follow = bool(self.config[CONF_FOLLOW_TRV])
        was_off = self._is_trv_off(old, method)
        now_off = self._is_trv_off(new, method)
        old_p = old.attributes.get("preset_mode")
        new_p = new.attributes.get("preset_mode")
        if was_off != now_off and method != OFF_MIN_TEMP:
            if follow:
                self.hvac_on = not now_off
                self.off_source = OFF_SOURCE_TRV if now_off else None
                self._save()
                _LOGGER.info("%s: TRV am Gerät %s", self.name, "aus" if now_off else "an")
                self.log(CAT_MANUAL, tr("Am Thermostat ausgeschaltet") if now_off else tr("Am Thermostat eingeschaltet"), tr("„Drehen am Thermostat übernehmen“ ist an"))
            else:
                self.log(CAT_MANUAL, tr("Am Thermostat geschaltet – zurückgestellt"), tr("„Drehen am Thermostat übernehmen“ ist aus"))
                self.hass.async_create_task(self._apply())
            return
        if now_off:
            return
        if new_p != old_p:
            # Preset-Wechsel lädt am TRV oft einen gespeicherten Wert (z. B.
            # eco_temperature). Den nicht als Wunsch übernehmen, sondern
            # Preset und Sollwert der Integration wiederherstellen.
            _LOGGER.info(
                "%s: Preset am TRV auf '%s' geändert – stelle '%s' wieder her",
                self.name,
                new_p,
                self._on_preset(),
            )
            if new_p == self._on_preset():
                return  # steht schon auf dem gewünschten Preset
            if new_p in HEAT_PRESETS and old_p in HEAT_PRESETS and new_p != "none":
                # eco ↔ comfort: regelt weiter auf den Sollwert. Nicht zurückstellen,
                # nur den Sollwert prüfen (das Thermostat lädt beim Wechsel evtl. einen eigenen Wert).
                self.hass.async_create_task(self._apply())
                return
            if self._handle_preset_fight(new_p):
                return
            self.log(
                CAT_DEVICE,
                tr("Preset am Thermostat „{new}“ – stelle „{back}“ wieder her", new=new_p, back=self._on_preset()),
                tr("Preset-Wechsel laden am Gerät alte Werte, das ist kein Wunsch"),
            )
            self.hass.async_create_task(self._apply())
            return
        old_t = to_float(old.attributes.get(ATTR_TEMPERATURE))
        new_t = to_float(new.attributes.get(ATTR_TEMPERATURE))
        if new_t is None or old_t == new_t:
            return
        # Beim Sollwert-Ausgleich steht am Gerät „Wunsch + Abgleich". Alles andere wurde am
        # Gerät verstellt – auch dann übernehmen, wenn der Versatz mitgeschrieben wird (#11).
        if values_match(new_t, self._desired_setpoint(), self.setpoint_tol):
            return
        if self._sibling_echo(new_t):
            # Wert, den Raumklima gerade einem anderen Thermostat des Raums geschickt hat: tado (und
            # andere) gleichen die Geräte eines Raums untereinander an. Kein Handgriff – zurückstellen.
            _LOGGER.debug("%s: Sollwert %s kommt von einem Geräte-Abgleich im Raum – ignoriert", self.name, new_t)
            self.hass.async_create_task(self._apply())
            return
        if self._preset_changed_at and dt_util.utcnow() - self._preset_changed_at < timedelta(
            seconds=PRESET_GRACE_SECONDS
        ):
            # Tuya lädt beim Preset-Wechsel den gespeicherten Wert oft erst im
            # nächsten Update nach – das ist kein Wunsch des Nutzers.
            _LOGGER.debug("%s: Sollwert %s kurz nach Preset-Wechsel ignoriert", self.name, new_t)
            self.hass.async_create_task(self._apply())
            return
        if not follow:
            self.hass.async_create_task(self._apply())
            return
        # Erst übernehmen, wenn der Wert stabil steht (siehe MANUAL_STABLE_SECONDS).
        self._queue_manual_setpoint(new_t)

    def _sibling_echo(self, value: float) -> bool:
        """Hat Raumklima diesen Sollwert kürzlich einem Zusatz-Thermostat desselben Raums geschickt?"""
        now = dt_util.utcnow()
        for extra in getattr(self, "extra_trvs", []) or []:
            written = getattr(extra, "_last_written", None)
            at = getattr(extra, "_last_written_at", None)
            if written is None or at is None or now - at > timedelta(minutes=SIBLING_ECHO_MINUTES):
                continue
            if values_match(value, written, self.setpoint_tol):
                return True
        return False

    def _queue_manual_setpoint(self, value: float) -> None:
        """Handeingriff vormerken und nach kurzer Standzeit übernehmen."""
        self._manual_candidate = value
        if getattr(self, "_manual_timer", None):
            self._manual_timer()
            self._manual_timer = None
        self._manual_timer = self._schedule(MANUAL_STABLE_SECONDS, self._manual_confirm)

    def _manual_confirm(self) -> None:
        """Nach der Standzeit prüfen: steht der Wert noch? Dann ist es ein Handeingriff."""
        self._manual_timer = None
        value = getattr(self, "_manual_candidate", None)
        self._manual_candidate = None
        if value is None or self.sync.jobs or self.paused:
            return
        current = to_float(self._trv_attr(ATTR_TEMPERATURE))
        if current is None or not values_match(current, value, self.setpoint_tol):
            _LOGGER.debug("%s: Sollwert %.1f war nicht stabil – kein Handeingriff", self.name, value)
            return
        self._adopt_manual_setpoint(value)

    def _adopt_manual_setpoint(self, new_t: float) -> None:
        """Wert vom Gerät als neuen Wunsch übernehmen."""
        _LOGGER.info("%s: Sollwert am TRV geändert auf %s", self.name, new_t)
        away = self.plan()[2] in AWAY_STAGES
        wish = new_t
        shift = 0.0
        if self.cal_mode == CAL_TARGET:
            # Am Gerät steht der Wunsch plus der Abgleich, der gerade angewandt war – zurückrechnen.
            # Am Ziel ist der Aufschlag ausgeblendet (#89): dann gilt der Wert am Gerät direkt.
            shift = self._shift_for(self.target_temp)
            wish = clamp(round_device(new_t - shift, self.trv_step), self.trv_min, self.trv_max)
        why = (
            tr("wird neue Wunschtemperatur {w} (am Gerät steht Wunsch + Abgleich {s} K)", w=fmt_temp(wish), s=("+" if shift > 0 else "") + dec(shift))
            if wish != new_t
            else tr("wird neue Wunschtemperatur")
        )
        self.log(
            CAT_MANUAL,
            tr("Am Thermostat gedreht: {t}", t=fmt_temp(new_t)),
            why + (tr("; Absenkung für 3 h ausgesetzt") if away else ""),
        )
        if away:
            self._manual_until = dt_util.utcnow() + MANUAL_OVERRIDE
        elif self.override_minutes > 0:
            # #122: wie eine Verstellung in der Karte – sonst gewinnt im laufenden Zeitfenster
            # sofort wieder der Zeitplan und der gedrehte Wert ist weg.
            self._manual_until = dt_util.utcnow() + timedelta(minutes=self.override_minutes)
        self._manual_set_at = dt_util.utcnow()
        self.target_temp = wish
        self._save()
        self._notify()
        self.hass.async_create_task(self._apply())

    # ================================================================ TRV steuern
    def _off_method(self) -> str:
        method = self.config[CONF_OFF_METHOD]
        if self.keep_mode and method in (OFF_PRESET, OFF_HVAC):
            method = OFF_AUTO  # Betriebsart nie umschalten (#99): nur Sollwerte
        if method != OFF_AUTO:
            return method
        if self.keep_mode:
            return OFF_MIN_TEMP
        if self._trv_platform() in KEEP_MODE_PLATFORMS:
            # Viessmann/ViCare: „aus“ heißt dort Standby – dann auch kein Warmwasser (#58).
            # Mit Minimaltemperatur bleibt der Kessel im Heizbetrieb, das Warmwasser läuft weiter.
            return OFF_MIN_TEMP
        if "off" in (self._trv_attr("preset_modes") or []):
            return OFF_PRESET
        if "off" in (self._trv_attr("hvac_modes") or []):
            return OFF_HVAC
        return OFF_MIN_TEMP

    def _trv_platform(self) -> str | None:
        """Integration hinter dem Thermostat (aus der Entitäten-Registry, einmal gemerkt)."""
        cached = getattr(self, "_trv_platform_cache", None)
        if cached is not None and cached[0] == self.trv:
            return cached[1]
        platform = None
        try:
            from homeassistant.helpers import entity_registry as er

            entry = er.async_get(self.hass).async_get(self.trv) if self.trv else None
            platform = entry.platform if entry is not None else None
        except Exception:  # noqa: BLE001 – ohne Registry (Tests, sehr früh beim Start)
            platform = None
        if platform is not None:
            self._trv_platform_cache = (self.trv, platform)
        return platform

    def _is_trv_off(self, state: State | None, method: str) -> bool:
        if state is None:
            return False
        if method == OFF_PRESET:
            return state.attributes.get("preset_mode") == "off"
        if method == OFF_HVAC:
            return state.state == "off"
        if method == OFF_SETPOINT:
            return values_match(state.attributes.get(ATTR_TEMPERATURE), self.off_temperature, SETPOINT_MATCH_TOLERANCE)
        return values_match(
            state.attributes.get(ATTR_TEMPERATURE), self.trv_min, SETPOINT_MATCH_TOLERANCE
        )

    @property
    def keep_mode(self) -> bool:
        """Betriebsart des Geräts nie umschalten (#99) – z. B. eine ViCare-Anlage für das ganze Haus."""
        return bool(self.config.get(CONF_KEEP_MODE))

    @property
    def off_temperature(self) -> float:
        """Fester „Aus“-Sollwert (#99), in den Gerätegrenzen."""
        value = to_float(self.config.get(CONF_OFF_TEMP))
        value = OFF_TEMP_DEFAULT if value is None else value
        return clamp(round_device(value, self.trv_step), self.trv_min, self.trv_max)

    def _handle_preset_fight(self, new_p: str | None) -> bool:
        """Springt das Thermostat immer wieder selbst auf ein Preset? Dann nicht endlos dagegenhalten."""
        now = dt_util.utcnow()
        if self._restore_paused_until and now < self._restore_paused_until:
            return True  # Pause: nicht zurückstellen
        self._preset_flips.append((now, str(new_p)))
        same = [t for t, p in self._preset_flips if p == str(new_p) and now - t <= PRESET_FIGHT_WINDOW]
        if len(same) < PRESET_FIGHT_COUNT:
            return False
        self._preset_flips.clear()
        available = self._trv_attr("preset_modes") or []
        if new_p and new_p in available and new_p not in ON_PRESET_AVOID and new_p != "off":
            self.preset_learned = new_p
            self._save()
            self.log(
                CAT_DEVICE,
                tr("Thermostat bleibt bei „{p}“ – wird übernommen", p=new_p),
                tr("es ist {n}× in 10 min von selbst darauf gesprungen; „{p}“ regelt genauso auf den Sollwert, also kein Hin und Her mehr", n=len(same), p=new_p),
                level="warn",
            )
            self.hass.async_create_task(self._apply())
            return True
        self._restore_paused_until = now + PRESET_BACKOFF
        self.log(
            CAT_DEVICE,
            tr("Thermostat springt immer wieder auf „{p}“ – 30 min Pause", p=new_p),
            tr("damit Thermostat und Integration sich nicht endlos verstellen (Batterie). Zeitplan oder Automatik am Thermostat prüfen."),
            level="warn",
        )
        return True

    def _on_preset(self) -> str | None:
        available = self._trv_attr("preset_modes") or []
        if self.preset_learned and self.preset_learned in available:
            return self.preset_learned
        return choose_on_preset(
            self._trv_attr("preset_modes") or [],
            self.config.get(CONF_ON_PRESET),
            self.trv_on_preset,
            candidates=ON_PRESET_CANDIDATES,
            avoid=ON_PRESET_AVOID,
            auto_value=ON_PRESET_AUTO,
        )

    def _prestop_amount(self, target: float) -> float:
        """Vor-Stopp gegen Überschwingen durch Sonne – nur beim Aufheizen, mit Hysterese.

        Früher galt er immer, sobald der Raum ``Ziel − pre_stop`` erreichte: Der Raum blieb dann
        dauerhaft bis zu 0,5 K unter dem Wunsch, und der Sollwert sprang bei jedem Messwert an
        dieser Grenze hin und her. Jetzt rastet er nur während einer Aufheiz-Phase bei erwarteter
        Sonne ein und löst sich, wenn das Ziel erreicht ist, der Raum deutlich fällt oder sich
        das Ziel ändert.
        """
        latch = getattr(self, "_prestop_latch", None)
        cur = ctl(self, self.current_temperature)
        if latch is not None:
            amount, latched_for = latch
            if cur is None or abs(latched_for - target) > 0.05 or cur >= target or cur < target - amount - 0.3:
                self._prestop_latch = None
                return 0.0
            return amount
        if cur is None:
            return 0.0
        # „Scharf“ nur, wenn der Raum für dieses Ziel deutlich darunter lag (= echte Aufheiz-Phase)
        armed = getattr(self, "_prestop_armed", None)
        if cur <= target - 1.0:
            self._prestop_armed = armed = target
        if armed is None or abs(armed - target) > 0.05:
            self._prestop_armed = None
            return 0.0
        amount = self.heatup.pre_stop()
        if not amount or cur < target - amount:
            return 0.0
        hub = self.hub
        if hub is None or not hub.sun_expected(self.config.get(CONF_SOLAR_FACADE) or None):
            return 0.0
        self._prestop_latch = (amount, target)
        self._prestop_armed = None  # eine Aufheiz-Phase, ein Vor-Stopp
        return amount

    def _device_heating(self) -> bool:
        """Meldet das Hauptthermostat selbst, dass es heizt (oder steht sein Ventil offen)?"""
        if self._trv_attr("hvac_action") == "heating" or self._trv_attr("running_state") == "heat":
            return True
        valve = self.valve_position
        if valve is None:
            valve = to_float(self._trv_attr("valve_position"))
        return valve is not None and valve >= VALVE_HEATING_MIN

    def _device_satisfied(self, target: float) -> bool:
        """Misst das Thermostat selbst schon klar mehr als den Sollwert, den es bekäme?

        IKEA (Matter) meldet dauernd „heizt“, auch bei 17 °C Sollwert und 20,9 °C am eigenen Fühler.
        Dann regelt das Gerät von sich aus zu, ein Zurücknehmen des Sollwerts bringt nichts und kostet
        nur Funkbefehle. Geräte, die am Heizkörper zu kalt messen (tado), bleiben unter der Schwelle.
        """
        own = self.trv_temperature
        return own is not None and own >= self._untrimmed_setpoint(target) + OVERHEAT_TRIM_K

    def _overheat_trim(self, target: float, commit: bool = True) -> float:
        """Sollwert zurücknehmen, wenn das Gerät heizt, obwohl der Raum schon warm ist.

        tado und ähnliche Geräte regeln nach ihrem eigenen Fühler am Heizkörper. Misst der kälter
        als der Raumfühler, heizt das Gerät weiter, obwohl der Raum schon über dem Ziel liegt. Dann
        stellt Raumklima den Sollwert um ``OVERHEAT_TRIM_K`` zurück, bis der Raum wieder am Ziel ist
        (Hysterese: kein Hin und Her, sobald das Gerät aufhört zu heizen).
        """
        latch = getattr(self, "_overheat_latch", None)
        cur = ctl(self, self.current_temperature)
        now = dt_util.utcnow()
        refused = getattr(self, "_trim_refused_until", None)
        if refused is not None and now < refused:
            return 0.0
        if latch is not None:
            if cur is None or not self.ext_sensor_ok or abs(latch - target) > 0.05 or cur <= target:
                if commit:
                    self._overheat_latch = None
                return 0.0
            if commit and self._trim_refused(target):
                return 0.0
            return OVERHEAT_TRIM_K
        if cur is None or not self.ext_sensor_ok or cur < target + OVERHEAT_TRIM_AT or not self._device_heating():
            return 0.0
        if self._device_satisfied(target):
            return 0.0
        if commit:
            self._overheat_latch = target
            self.log(
                CAT_DEVICE,
                tr("Thermostat heizt, Raum schon {c} – Sollwert {k} K zurück", c=fmt_temp(cur), k=dec(OVERHEAT_TRIM_K)),
                tr("Das Gerät misst am Heizkörper weniger als der Raumfühler; bis der Raum wieder am Ziel ist"),
            )
        return OVERHEAT_TRIM_K

    def _untrimmed_setpoint(self, target: float) -> float:
        """Sollwert ohne Zurücknahme – so, wie er ohne Überhitzungs-Schutz am Gerät stünde."""
        if self.cal_mode == CAL_TARGET:
            return clamp(round_device(target + self._shift_for(target), self.trv_step), self.trv_min, self.trv_max)
        return clamp(target, self.trv_min, self.trv_max)

    def _trim_refused(self, target: float) -> bool:
        """#128: Das Gerät stellt sich nach der Zurücknahme wieder auf den alten Wert.

        Homematic-Thermostate in einer Gruppe mit Wandthermostat (oder mit CCU-Programm) übernehmen
        den Wert vom Wandthermostat zurück. Dann hilft die Zurücknahme nicht, und die Gegenprobe
        meldete dauerhaft „übernimmt den Sollwert nicht“ (immer genau 1 K). Für 24 h aussetzen.
        """
        written = self._last_written_setpoint()
        actual = self.trv_target
        if written is None or actual is None or self._own_write_recent():
            return False
        plain = self._untrimmed_setpoint(target)
        if values_match(written, plain, 0.05) or not values_match(actual, plain, max(0.1, self.trv_step / 2)):
            return False
        self._overheat_latch = None
        self._trim_refused_until = dt_util.utcnow() + timedelta(hours=TRIM_REFUSED_HOURS)
        self._last_written_target = plain  # Gegenprobe: der Gerätewert ist jetzt der erwartete
        self.log(
            CAT_DEVICE,
            tr("Thermostat nimmt die Zurücknahme nicht an – für {h} h ausgesetzt", h=TRIM_REFUSED_HOURS),
            tr("Das Gerät steht wieder auf {t}, vermutlich über Wandthermostat oder eigenes Programm", t=fmt_temp(plain)),
        )
        return True

    @property
    def overheat_trim_active(self) -> bool:
        return getattr(self, "_overheat_latch", None) is not None

    def _desired_setpoint(self) -> float:
        self._update_shift()  # Abgleich vor dem Rechnen auffrischen
        target = self.effective_target
        if self.floor_mode:
            return clamp(self.floor_setpoint(target), self.trv_min, self.trv_max)
        if self.cal_mode == CAL_HYSTERESIS:
            return self._hysteresis_setpoint(target)
        pre_stop = self._prestop_amount(target) + self._overheat_trim(target)
        if pre_stop:
            target = max(self.trv_min, target - pre_stop)
        if self.cal_mode == CAL_TARGET:
            # Gelernten Abgleich immer anwenden – nicht nur, wenn gerade ein Messwert anliegt.
            return clamp(
                round_device(target + self._shift_for(target), self.trv_step), self.trv_min, self.trv_max
            )
        return clamp(target, self.trv_min, self.trv_max)

    def guard_setpoint(self, setpoint: float) -> float:
        """Sollwert auf einen plausiblen Abstand zum Ziel begrenzen.

        Früher wurde ein Wert, der mehr als 2 K über dem Ziel und dem zuletzt geschriebenen Wert
        lag, gar nicht gesendet. Damit sperrte sich Raumklima selbst aus (#139): Die Hysterese
        öffnet mit dem höchsten Sollwert, der gelernte Abgleich darf bis ``SHIFT_MAX_K`` reichen.
        Stand das Gerät auf 8 °C, blieb es dort. Deshalb wird nur noch begrenzt, nie verschwiegen.
        """
        if self.floor_mode or self.cal_mode == CAL_HYSTERESIS:
            return setpoint  # ganz auf und ganz zu sind hier gewollt
        return min(setpoint, round_device(self.effective_target + SHIFT_MAX_K, self.trv_step))

    async def _call_climate(self, service: str, **data: Any) -> None:
        self._mark_own_write()
        await self.hass.services.async_call(
            "climate",
            service,
            {ATTR_ENTITY_ID: self.trv, **data},
            blocking=True,
        )

    def _find_comfort_number(self) -> str | None:
        """Zahl-Entität mit der Komfort-Temperatur am Thermostat-Gerät.

        Tuya TRV602Z kennt keinen manuellen Modus für den Sollwert: ``preset "on"`` öffnet das
        Ventil dauerhaft (gemessen 100 %). Geregelt wird dort über ``preset "comfort"`` und die
        Zahl ``…_comfort_temperature``.
        """
        registry = er.async_get(self.hass)
        entry = registry.async_get(self.trv)
        if entry is None or not entry.device_id:
            return None
        for other in er.async_entries_for_device(registry, entry.device_id):
            if other.domain == "number" and str(other.entity_id).endswith("_comfort_temperature"):
                return other.entity_id
        return None

    @property
    def comfort_number(self) -> str | None:
        if not hasattr(self, "_comfort_num"):
            self._comfort_num = self._find_comfort_number()
        return self._comfort_num

    @property
    def target_via(self) -> str:
        """Wohin der Sollwert geschrieben wird."""
        wanted = str(self.config.get(CONF_TARGET_VIA) or "auto")
        if wanted != "auto":
            return wanted
        presets = self._trv_attr("preset_modes") or []
        if self.comfort_number and "comfort" in presets:
            return "comfort_temperature"
        return "setpoint"

    async def _write_setpoint(self, value: float) -> None:
        """Sollwert schreiben – je Gerät an der richtigen Stelle."""
        # Referenz für die Gegenprobe (#104): zählt in beiden Wegen, also vor dem Verzweigen.
        self._last_written_target = float(value)
        if self.target_via == "comfort_temperature" and self.comfort_number:
            if str(self._trv_attr("preset_mode") or "").lower() != "comfort":
                await self._call_climate("set_preset_mode", preset_mode="comfort")
            self._mark_own_write()
            await self.hass.services.async_call(
                "number",
                "set_value",
                {ATTR_ENTITY_ID: self.comfort_number, "value": round(float(value), 1)},
                blocking=True,
            )
            return
        await self._call_climate("set_temperature", temperature=value)

    def _setpoint_matches(self, value: float) -> bool:
        """Bestätigt das Gerät den Sollwert? (an der Stelle, an die wir schreiben)"""
        if self.target_via == "comfort_temperature" and self.comfort_number:
            state = self.hass.states.get(self.comfort_number)
            return values_match(state.state if state else None, value, self.setpoint_tol)
        return values_match(self._trv_attr(ATTR_TEMPERATURE), value, self.setpoint_tol)

    @callback
    def _on_sync_event(self, event: str, job: SyncJob) -> None:
        if event == "send":
            now = dt_util.utcnow()
            self._sends.append(now)
            recent = [t for t in self._sends if now - t <= SEND_WINDOW]
            if len(recent) > SEND_LIMIT and not (self.throttled_until and now < self.throttled_until):
                self.throttled_until = now + SEND_BACKOFF
                self._sends.clear()
                self.log(
                    CAT_DEVICE,
                    tr("Zu viele Befehle – 15 min Pause"),
                    tr("{n} Befehle in 10 min ans Thermostat; irgendetwas stellt es immer wieder zurück. Schützt die Batterie.", n=len(recent)),
                    level="warn",
                )
            self.log(CAT_DEVICE, tr("Thermostat: {what}", what=job.description), job.why)
        elif event == "confirmed":
            self.log(CAT_DEVICE, tr("Thermostat bestätigt: {what}", what=job.description), tr("nach {n} Versuchen", n=job.attempts))
        elif event == "failed":
            self.log(
                CAT_DEVICE,
                tr("Thermostat reagiert nicht: {what}", what=job.description),
                tr("{n} Versuche ohne Bestätigung – versuche weiter, die Pausen wachsen bis 30 min", n=job.attempts),
                level="warn",
            )

    # ================================================================ Offset
    def _hysteresis_setpoint(self, target: float, update: bool = True) -> float:
        """Zweipunkt-Regelung nach dem Raumfühler (Issue #54).

        Unter Ziel − h/2: Sollwert ganz hoch → Ventil auf. Über Ziel + h/2: ganz runter → zu.
        Dazwischen bleibt der letzte Zustand – so bewegt sich das Ventil nur zweimal je Zyklus.
        """
        band = max(0.1, float(self.config.get(CONF_HYSTERESIS_K) or 0.5))
        cur = ctl(self, self.current_temperature)
        state = getattr(self, "_hyst_open", None)
        if cur is not None:
            if cur <= target - band / 2:
                state = True
            elif cur >= target + band / 2:
                state = False
            elif state is None:
                state = cur < target
        if update:
            self._hyst_open = state
        if state is None:
            return clamp(target, self.trv_min, self.trv_max)
        return self.trv_max if state else self.trv_min

    def _cal_interval_passed(self) -> bool:
        if self._last_cal_send is None:
            return True
        minutes = float(self.config[CONF_OFFSET_MIN_INTERVAL])
        return dt_util.utcnow() - self._last_cal_send >= timedelta(minutes=minutes)

    async def async_calibrate(self, force: bool = False) -> None:
        if self.monitor:
            return  # Überwachungsraum: keine Kalibrierung
        """Offset für das Haupt-Thermostat und alle weiteren Thermostate im Raum."""
        await self._calibrate_main(force)
        for extra in getattr(self, "extra_trvs", []):
            await extra.calibrate(force)

    async def _calibrate_main(self, force: bool = False) -> None:
        """Automatischen Offset berechnen und senden."""
        if self.cal_mode == CAL_HYSTERESIS:
            # Kein Offset: neuer Messwert → prüfen, ob die Schaltgrenze erreicht ist
            await self._apply(from_measurement=True)
            return
        if self.cal_mode != CAL_OFFSET or not self.cal_entity:
            if self.cal_mode == CAL_TARGET and force:
                self._last_cal_send = None
                self._last_target_setpoint = None
                await self._apply(from_measurement=True)
            return
        if self.paused and not force:
            return  # Zugluft verfälscht den Fühler
        if not self.ext_sensor_ok or not self.trv_reachable():
            return  # ohne eigenen Raumfühler gibt es nichts abzugleichen
        cal_state = self.hass.states.get(self.cal_entity)
        if cal_state is None or cal_state.state == "unavailable":
            return
        if self.sync.is_pending("offset"):
            return  # vorherigen Offset erst bestätigen lassen
        if cal_state.state == "unknown":
            # Tuya-TRVs melden den Offset erst nach dem ersten Setzen. Einmal 0
            # senden, damit ein bekannter Ausgangswert für die Rechnung existiert.
            await self._send_offset(0.0)
            return
        self._track_trv_reading()
        if force:
            self._offset_dead = False
            self._offset_ref = None
            self._offset_trial = None
        elif self._offset_ineffective(to_float(cal_state.state)):
            back, self._offset_back = getattr(self, "_offset_back", None), None
            if back is not None:
                # Probeschritt ohne Wirkung: zurücknehmen, sonst wandert der Offset bis an den Anschlag
                await self._send_offset(back)
                self._offset_probe = None
                return
            if not self._offset_trial_due():
                return
        trial = not force and self.offset_ineffective
        if not force and not trv_reading_moved(getattr(self, "_cal_trv_temp", None), self.trv_temperature):
            # Seit dem letzten Offset kein neuer Messwert vom Thermostat: der gemeldete Wert kennt
            # den neuen Offset noch nicht – nachrechnen würde ihn immer weiter schieben.
            return
        steady = bool(self.config.get(CONF_OFFSET_STEADY)) and not force
        if steady:
            self._note_offset_sample(to_float(cal_state.state))
        if not force and not self._cal_interval_passed():
            return

        low = max(OFFSET_MIN, to_float(cal_state.attributes.get("min")) or OFFSET_MIN)
        high = min(OFFSET_MAX, to_float(cal_state.attributes.get("max")) or OFFSET_MAX)
        step = to_float(cal_state.attributes.get("step")) or OFFSET_STEP
        if steady:
            # Beta (#28): Mittelwert im eingeschwungenen Zustand statt Momentwert – sonst gleicht der
            # Offset den Heizkörper aus, der mit jedem Heizzyklus um ~1 K schwankt, und bremst das
            # Thermostat bei jedem Anlauf wieder aus.
            new = calc_steady_offset(
                list(self._offset_hist),
                dt_util.utcnow(),
                self._offset_action_since,
                to_float(cal_state.state),
                threshold=float(self.config[CONF_OFFSET_THRESHOLD]),
                low=low,
                high=high,
                step=step,
            )
        else:
            new = calc_offset(
                ctl(self, self._ext_value),
                self.trv_temperature,
                to_float(cal_state.state),
                threshold=0.0 if force else float(self.config[CONF_OFFSET_THRESHOLD]),
                low=low,
                high=high,
                step=step,
            )
        if new is None:
            return
        if trial:
            old = to_float(cal_state.state)
            if old is None or abs(new - old) < OFFSET_TRIAL_STEP_K:
                return  # fast richtig eingestellt – ein so kleiner Schritt würde nichts beweisen
            # Ausgangswert behalten, falls ein früherer Probeschritt nie bestätigt wurde
            self._offset_trial.setdefault("back", old)
            self._offset_trial["since"] = dt_util.utcnow()
        _LOGGER.debug(
            "%s: Offset %s -> %s (Raum %s, TRV %s)",
            self.name,
            cal_state.state,
            new,
            ctl(self, self._ext_value),
            self.trv_temperature,
        )
        await self._send_offset(new)

    def _note_offset_sample(self, current_offset: float | None) -> None:
        """Unterschied Raum − Thermostat-Rohwert merken, und seit wann das Thermostat so arbeitet."""
        from collections import deque

        now = dt_util.utcnow()
        if not hasattr(self, "_offset_hist"):
            self._offset_hist = deque(maxlen=240)
            self._offset_action = None
            self._offset_action_since = None
        action = self._trv_attr("hvac_action")
        if action != self._offset_action:
            self._offset_action = action
            self._offset_action_since = now
            self._offset_hist.clear()  # neuer Zustand: alte Werte gehören zum anderen Takt
        ext, trv = ctl(self, self._ext_value), self.trv_temperature
        if ext is None or trv is None:
            return
        self._offset_hist.append((now, float(ext) - (float(trv) - (current_offset or 0.0))))

    def _offset_ineffective(self, current: float | None) -> bool:
        """Kommt der Offset in der gemeldeten Temperatur an? Wenn nicht: nicht weiter verstellen.

        Manche Geräte (IKEA über Matter) melden ihre Temperatur ohne den eingestellten Offset. Dann
        sieht der Abgleich nie eine Wirkung und dreht bis an den Anschlag (Basti, Küche: −10 K).
        Gemessen wird je Schritt (D#122: Fehlalarm, wenn man den Abstand über Stunden vergleicht – dann
        verschiebt das Aufheizen des Heizkörpers ihn stärker als der Offset): direkt vor dem Senden
        und beim ersten neuen Messwert danach. Über einen Weg von ``OFFSET_DEAD_K`` summiert: hat
        sich der Abstand Gerät − Raum dabei nicht mindestens zu einem Drittel mitbewegt, wirkt der
        Offset nicht. Gezählt wird der Weg, nicht das Ergebnis (#140): Schritte hoch und wieder
        runter heben sich sonst auf, und übrig bleibt nur das Aufwärmen des Heizkörpers.
        """
        trv, ext = self.trv_temperature, ctl(self, self._ext_value)
        dead = bool(getattr(self, "_offset_dead", False))
        probe = getattr(self, "_offset_probe", None)
        if probe is None or trv is None or ext is None or current is None:
            return dead
        if not trv_reading_moved(probe["trv"], trv):
            return dead  # noch kein neuer Messwert seit dem Senden
        self._offset_probe = None
        if not values_match(current, probe["new"], OFFSET_MATCH_TOLERANCE):
            return dead  # Offset (noch) nicht übernommen – diesen Schritt nicht werten
        step = probe["new"] - probe["old"]
        # Änderung des Abstands in Richtung des Schritts: positiv = das Gerät ist gefolgt
        followed = ((trv - ext) - probe["gap"]) * (1 if step > 0 else -1)
        trial = getattr(self, "_offset_trial", None)
        if dead and trial and trial.get("back") is not None:
            back = trial.pop("back")
            if offset_has_effect(abs(step), followed):
                self._offset_dead = False
                self._offset_trial = None
                self._offset_ref = None
                self.log(CAT_DEVICE, tr("Offset wirkt – Abgleich läuft wieder"), tr("Ein Probeschritt kam in der gemeldeten Temperatur an."))
                return False
            trial["wait"] = min(trial["wait"] * 2, OFFSET_TRIAL_MAX_MIN)
            trial["since"] = dt_util.utcnow()
            self._offset_back = back
            return True
        acc = getattr(self, "_offset_ref", None) or {"moved": 0.0, "gap": 0.0}
        acc["moved"] += abs(step)
        acc["gap"] += followed
        self._offset_ref = acc
        moved = acc["moved"]
        if moved < OFFSET_DEAD_K:
            return dead
        self._offset_ref = None
        if offset_has_effect(moved, acc["gap"]):
            self._offset_dead = False
            return False
        if not dead:
            self.log(
                CAT_DEVICE,
                tr("Offset wirkt nicht – Abgleich angehalten"),
                tr(
                    "Der Offset wurde um {k} K verstellt, die gemeldete Temperatur des Thermostats hat sich kaum bewegt. "
                    "Besser auf „Sollwert-Ausgleich“ umstellen und den Offset am Gerät auf 0 setzen.",
                    k=dec(moved),
                ),
            )
            self._offset_trial = {"since": dt_util.utcnow(), "wait": OFFSET_TRIAL_MIN}
        self._offset_dead = True
        return True

    def _offset_trial_due(self) -> bool:
        """Abgleich angehalten: Ist es Zeit, mit einem einzelnen Schritt nachzusehen (#140)?"""
        trial = getattr(self, "_offset_trial", None)
        if trial is None:
            return False
        return dt_util.utcnow() - trial["since"] >= timedelta(minutes=trial["wait"])

    @property
    def offset_ineffective(self) -> bool:
        return bool(getattr(self, "_offset_dead", False))

    def _track_trv_reading(self) -> None:
        """Merken, seit wann das Thermostat denselben Wert meldet und wie weit der Raumfühler lief."""
        now = dt_util.utcnow()
        value = self.trv_temperature
        ext = ctl(self, self._ext_value)
        seen = getattr(self, "_trv_reading", None)
        if value is None:
            return
        if seen is None or abs(seen["value"] - value) > 1e-6:
            self._trv_reading = {"value": value, "since": now, "ext_min": ext, "ext_max": ext}
            return
        if ext is not None:
            seen["ext_min"] = ext if seen["ext_min"] is None else min(seen["ext_min"], ext)
            seen["ext_max"] = ext if seen["ext_max"] is None else max(seen["ext_max"], ext)

    def trv_reading_frozen(self) -> tuple[float, float] | None:
        """(Stunden, Kelvin), wenn das Thermostat lange denselben Wert meldet, der Raum sich aber bewegt."""
        seen = getattr(self, "_trv_reading", None)
        if not seen or seen.get("ext_min") is None or seen.get("ext_max") is None:
            return None
        hours = (dt_util.utcnow() - seen["since"]).total_seconds() / 3600
        return hours, seen["ext_max"] - seen["ext_min"]

    async def _send_offset(self, new: float) -> None:
        if not self.cal_entity:
            return
        self._last_cal_send = dt_util.utcnow()
        last_sent, self._last_cal_value = self._last_cal_value, new
        self._cal_trv_temp = self.trv_temperature
        entity = self.cal_entity
        old = to_float((self.hass.states.get(entity) or State(entity, "unknown")).state)
        trv, ext = self.trv_temperature, ctl(self, self._ext_value)
        # Für die Prüfung „wirkt der Offset?“: Abstand Gerät − Raum direkt vor diesem Schritt.
        # Meldet das Gerät einen anderen Offset, als zuletzt gesendet wurde (#140: +3,6 statt −2,2),
        # ist der Startwert unklar und der Schritt zählt nicht.
        known = last_sent is None or values_match(old, last_sent, OFFSET_MATCH_TOLERANCE)
        self._offset_probe = (
            {"old": old, "new": new, "gap": trv - ext, "trv": trv}
            if known and old is not None and trv is not None and ext is not None and abs(new - old) > 1e-6
            else None
        )
        await self.sync.request(
            "offset",
            tr("Offset {t}", t=fmt_temp(new)),
            lambda: self.hass.services.async_call(
                "number",
                "set_value",
                {ATTR_ENTITY_ID: entity, "value": new},
                blocking=True,
            ),
            lambda: values_match(
                (self.hass.states.get(entity) or State(entity, "unknown")).state,
                new,
                OFFSET_MATCH_TOLERANCE,
            ),
            why=tr("Raumfühler {room}, Thermostat misst {trv}", room=fmt_temp(ctl(self, self._ext_value)), trv=fmt_temp(self.trv_temperature)),
        )

    # ================================================================ Meldungen
    def _notification_id(self) -> str:
        return f"{DOMAIN}_{self.entry.entry_id}_sync"

    @callback
    def _on_sync_failed(self, job: SyncJob) -> None:
        hub = self.hub
        if hub and job.sent == 0:
            # Nichts ging je raus (Gerät beim Start nicht erreichbar): kein Gerätefehler und
            # nichts, was jemanden nachts wecken darf (Issue #37).
            if hub.has_targets(KIND_HEALTH):
                hub.notify(
                    KIND_HEALTH,
                    tr("⚠️ {room}: Thermostat war nicht erreichbar", room=self.name),
                    tr("{what} konnte nicht gesendet werden – das Gerät hat nicht geantwortet.", what=job.description),
                    speak=False,
                )
        elif hub and hub.has_targets(KIND_TRV_FAILURE):
            hub.notify(
                KIND_TRV_FAILURE,
                tr("⚠️ {room}: Thermostat reagiert nicht", room=self.name),
                tr("{what} wurde nach {n} Versuchen nicht bestätigt.", what=job.description, n=job.attempts),
                speak=False,
            )
        notify_bell = hub.opt("notify_on_failure") if hub else self.config[CONF_NOTIFY]
        if not notify_bell:
            return
        persistent_notification.async_create(
            self.hass,
            tr(
                "{what} wurde nach {n} Versuchen nicht vom Thermostat bestätigt. Raumklima versucht es weiter, zuerst nach {m} min, dann in wachsenden Abständen bis 30 min.",
                what=job.description, n=job.attempts, m=SLOW_RETRY_INTERVAL // 60,
            ),
            title=tr("Raumklima {room}: Thermostat reagiert nicht", room=self.name),
            notification_id=self._notification_id(),
        )

    @callback
    def _on_sync_recovered(self) -> None:
        persistent_notification.async_dismiss(self.hass, self._notification_id())
