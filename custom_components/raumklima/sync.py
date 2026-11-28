"""Senden -> Prüfen -> Wiederholen.

Jeder Befehl ans TRV hat einen Schlüssel (z. B. "mode", "setpoint",
"offset"). Ein neuer Befehl mit gleichem Schlüssel ersetzt den alten, es
wird also immer nur der neueste Soll-Zustand verfolgt. Ohne HA-Abhängigkeit,
damit testbar; Zeitsteuerung wird von außen hereingereicht.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
import contextlib
from dataclasses import dataclass, field
import logging
import time
from typing import Any

from .logic import retry_delay

SLOW_RETRY_CAP = 1800.0  # s – Obergrenze für die Geduld mit langsamen Geräten
# Gerät antwortet dauerhaft nicht (z. B. Zigbee NWK_NO_ROUTE, Router ohne Strom): Pausen im
# langsamen Takt wachsen 5 → 10 → 20 → 30 min, statt das Funknetz alle 5 min zu belasten.
QUIET_BACKOFF_CAP = 1800.0  # s

_LOGGER = logging.getLogger(__name__)

Scheduler = Callable[[float, Callable[[], Any]], Callable[[], None]]


@dataclass
class SyncJob:
    """Ein ausstehender Befehl."""

    key: str
    description: str
    send: Callable[[], Awaitable[None]]
    check: Callable[[], bool]
    why: str | None = None
    attempts: int = 0  # nur echte Sendeversuche (Gerät war erreichbar)
    sent: int = 0  # davon erfolgreich abgesetzt
    waits: int = 0  # Runden ohne Sendung, weil das Gerät nicht erreichbar war
    quiet: bool = False  # angelegt, während das Gerät als stumm galt – gleich im langsamen Takt
    cancel: Callable[[], None] | None = field(default=None, repr=False)


class SyncManager:
    """Verwaltet ausstehende Befehle und deren Bestätigung."""

    def __init__(
        self,
        *,
        schedule: Scheduler,
        run_task: Callable[[Awaitable[Any]], Any],
        is_target_available: Callable[[], bool],
        verify_delay: float = 20,
        device_interval: Callable[[], float | None] | None = None,
        max_retries: int = 5,
        slow_interval: float = 300,
        on_change: Callable[[], None] | None = None,
        on_failed: Callable[[SyncJob], None] | None = None,
        on_recovered: Callable[[], None] | None = None,
        on_event: Callable[[str, SyncJob], None] | None = None,
        on_send: Callable[[int], None] | None = None,
        clock: Callable[[], float] | None = None,
    ) -> None:
        self._schedule = schedule
        self._run_task = run_task
        self.on_send = on_send
        self._available = is_target_available
        self.verify_delay = verify_delay
        # Wie oft das Gerät von sich aus meldet (FRITZ!DECT: alle 15 min).
        # Danach richtet sich die Geduld, sonst gilt ein langsames Gerät als stumm (Issue #16).
        self._device_interval = device_interval or (lambda: None)
        self.max_retries = max_retries
        self.slow_interval = slow_interval
        self._on_change = on_change or (lambda: None)
        self._on_failed = on_failed or (lambda job: None)
        self._on_recovered = on_recovered or (lambda: None)
        self._on_event = on_event or (lambda event, job: None)
        self.jobs: dict[str, SyncJob] = {}
        self.failed_notified = False
        # Stumm: ein Auftrag kam nach allen Versuchen nicht an, und seitdem wurde nichts bestätigt.
        # Neue Aufträge starten dann nicht wieder die schnelle Kette (20, 40, 60 … s).
        self.unresponsive = False
        self._clock = clock or time.monotonic
        self._seen_retry_at: float | None = None

    # ------------------------------------------------------------ Status
    @property
    def state(self) -> str:
        """ok / pending / failed."""
        if not self.jobs:
            return "ok"
        if any(job.attempts > self.max_retries for job in self.jobs.values()):
            return "failed"
        return "pending"

    @property
    def max_attempt(self) -> int:
        """Höchste Versuchsnummer aller offenen Befehle."""
        return max((job.attempts for job in self.jobs.values()), default=0)

    def is_pending(self, key: str) -> bool:
        """Läuft für diesen Schlüssel noch ein Befehl?"""
        return key in self.jobs

    # ------------------------------------------------------------ Aktionen
    async def request(
        self,
        key: str,
        description: str,
        send: Callable[[], Awaitable[None]],
        check: Callable[[], bool],
        why: str | None = None,
    ) -> None:
        """Neuen Soll-Zustand anfordern (ersetzt älteren mit gleichem key).

        Derselbe Soll-Zustand noch einmal (gleiche Beschreibung, z. B. „Sollwert 20,0 °C“) ersetzt
        den laufenden Auftrag **nicht**: Sonst begann der Regeltakt alle paar Minuten wieder bei
        Versuch 1, der Auftrag galt nie als gescheitert und das Gerät bekam endlos denselben Befehl
        (Flur mit Livisi: 95 Sendungen in zwei Tagen, Status blieb „pending“). So läuft die normale
        Wiederholkette weiter, nach ``max_retries`` gilt der Auftrag als gescheitert und es wird nur
        noch im langsamen Takt nachgefragt.
        """
        existing = self.jobs.get(key)
        if existing is not None and existing.description == description:
            existing.send = send
            existing.check = check
            existing.why = why
            if check():
                self._done(existing)
            return
        self._drop(key)
        if check():
            # Steht schon so – nichts zu tun
            self._changed()
            return
        job = SyncJob(key=key, description=description, send=send, check=check, why=why)
        if self.unresponsive:
            # Einmal sofort senden (vielleicht ist das Gerät wieder da), dann gleich im langsamen
            # Takt nachsehen – nicht erneut fünf schnelle Versuche ins Leere.
            job.quiet = True
            job.attempts = self.max_retries
        self.jobs[key] = job
        self._event("send", job)
        await self._attempt(job)

    def cancel(self, key: str) -> None:
        """Einen Befehl verwerfen (z. B. Sollwert, wenn TRV aus sein soll)."""
        if key in self.jobs:
            self._drop(key)
            if not self.jobs and self.failed_notified:
                self.failed_notified = False
                self._on_recovered()
            self._changed()

    def cancel_all(self) -> None:
        """Alle Jobs abbrechen (beim Entladen)."""
        for key in list(self.jobs):
            self._drop(key)

    async def retry_all_now(self) -> None:
        """Nach Wiederverbindung: alles Ausstehende sofort erneut senden."""
        self.unresponsive = False
        for job in list(self.jobs.values()):
            if job.check():
                self._done(job)
                continue
            if job.cancel:
                job.cancel()
                job.cancel = None
            await self._attempt(job)

    async def device_seen(self) -> None:
        """Das Gerät hat sich von selbst gemeldet – gilt es als stumm, gleich einmal nachsenden.

        So wartet ein wieder erreichbares Thermostat (Router wieder eingesteckt) nicht bis zu 30 min
        auf den nächsten langsamen Versuch. Höchstens einmal je langsamem Takt, damit ein Gerät, das
        meldet, aber Befehle nicht annimmt, nicht wieder bei jeder Meldung einen Befehl bekommt.
        """
        if not self.unresponsive or not self.jobs:
            return
        now = self._clock()
        if self._seen_retry_at is not None and now - self._seen_retry_at < self.slow_interval:
            return
        self._seen_retry_at = now
        for job in list(self.jobs.values()):
            if job.check():
                self._done(job)
                continue
            if job.cancel:
                job.cancel()
                job.cancel = None
            await self._attempt(job)

    def check_all(self) -> None:
        """Bestätigungen sofort prüfen (z. B. bei TRV-Zustandsänderung)."""
        for job in list(self.jobs.values()):
            if job.check():
                self._done(job)

    def _base_delay(self) -> float:
        """Wartezeit je Versuch – mindestens so lang, wie das Gerät zum Melden braucht."""
        interval = self._device_interval() or 0
        if interval <= self.verify_delay * 2:
            return self.verify_delay
        return min(interval * 1.5, SLOW_RETRY_CAP)

    # ------------------------------------------------------------ intern
    async def _attempt(self, job: SyncJob) -> None:
        # „Gerät nicht erreichbar" ist kein Fehlversuch: sonst ist das Versuchsbudget aufgebraucht,
        # ohne dass ein einziger Befehl rausging (Issue #37 – TRVs sind beim Start kurz unknown).
        if not self._available():
            job.waits += 1
            _LOGGER.debug("%s: Gerät nicht erreichbar, warte (%s)", job.description, job.waits)
            if job.waits > self.max_retries * 5:
                if job.waits == self.max_retries * 5 + 1:
                    self._fail(job)  # nur einmal melden, nicht bei jeder langsamen Runde
                # Kette nicht abreißen lassen: ein gleicher neuer Auftrag ersetzt diesen nicht mehr,
                # also selbst im langsamen Takt weiter nachsehen, ob das Gerät wieder da ist.
                job.cancel = self._schedule(self.slow_interval, lambda: self._verify(job))
                self._changed()
                return
            delay = retry_delay(job.attempts or 1, self._base_delay(), self.max_retries, self.slow_interval)
            job.cancel = self._schedule(delay, lambda: self._verify(job))
            self._changed()
            return
        job.attempts += 1
        if self.on_send is not None:
            with contextlib.suppress(Exception):  # Zählen darf das Senden nie stören
                self.on_send(job.attempts)
        try:
            await job.send()
            job.sent += 1
            _LOGGER.debug("Sende %s (Versuch %s)", job.description, job.attempts)
        except Exception as err:  # noqa: BLE001 – Gerät/Netz kann alles werfen
            _LOGGER.warning(
                "Senden von %s fehlgeschlagen (Versuch %s): %s",
                job.description,
                job.attempts,
                err,
            )
        delay = retry_delay(
            job.attempts, self._base_delay(), self.max_retries, self.slow_interval
        )
        if job.attempts > self.max_retries:
            delay = self._quiet_delay(job.attempts - self.max_retries)
        job.cancel = self._schedule(delay, lambda: self._verify(job))
        self._changed()

    def _quiet_delay(self, n: int) -> float:
        """Langsamer Takt mit wachsender Pause: 5, 10, 20, 30, 30 … min (bei 5 min Grundtakt)."""
        return min(self.slow_interval * (2 ** max(0, n - 1)), max(QUIET_BACKOFF_CAP, self.slow_interval))

    def _verify(self, job: SyncJob) -> None:
        job.cancel = None
        if self.jobs.get(job.key) is not job:
            return  # inzwischen ersetzt
        if job.check():
            self._done(job)
            return
        if job.attempts == self.max_retries and not job.quiet:
            self._fail(job)
        self._run_task(self._attempt(job))

    def _fail(self, job: SyncJob, what: str | None = None) -> None:
        """Auftrag endgültig gescheitert – Warnung schreiben und einmal melden."""
        _LOGGER.warning(
            "%s nach %s Versuchen nicht bestätigt", what or job.description, job.attempts
        )
        self.unresponsive = True
        self._event("failed", job)
        if not self.failed_notified:
            self.failed_notified = True
            self._on_failed(job)

    def _done(self, job: SyncJob) -> None:
        self._drop(job.key)
        if job.sent:
            # Nur eine echte Bestätigung beweist, dass Befehle wieder ankommen.
            self.unresponsive = False
            self._seen_retry_at = None
        _LOGGER.debug("%s bestätigt", job.description)
        if job.attempts > 1:
            self._event("confirmed", job)
        if not self.jobs and self.failed_notified:
            self.failed_notified = False
            self._on_recovered()
        self._changed()

    def _drop(self, key: str) -> None:
        job = self.jobs.pop(key, None)
        if job and job.cancel:
            job.cancel()
            job.cancel = None

    def _changed(self) -> None:
        self._on_change()

    def _event(self, event: str, job: SyncJob) -> None:
        try:
            self._on_event(event, job)
        except Exception:
            _LOGGER.exception("Protokoll für %s fehlgeschlagen", job.description)
