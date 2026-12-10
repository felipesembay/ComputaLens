"""Foreground session lifecycle; no daemon, remote control or PID-file signaling."""

import fcntl
import os
import signal
import subprocess
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .config import Configuration
from .errors import NeuroPilotError
from .paths import reject_symlinks, validate_root
from .recorder import (
    StopResult, VideoRecorder, check_monitor, inspect_video, monitor_geometry,
    preflight, recording_command, validate_capture_config,
)
from .resources import (
    RESOURCES_FILE, GpuPlan, MonitoringDeps, ResourceMonitor, StorageGuard, check_free_space, prepare_gpu,
)
from .storage import SessionStorage


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


@contextmanager
def termination_requests() -> Iterator[None]:
    """Treat SIGTERM like Ctrl+C in the foreground owner, restoring the handler."""
    if threading.current_thread() is not threading.main_thread():
        yield
        return

    def interrupt(signum: int, frame: Any) -> None:
        raise KeyboardInterrupt

    previous = signal.signal(signal.SIGTERM, interrupt)
    try:
        yield
    finally:
        signal.signal(signal.SIGTERM, previous)


class SignalDeferral:
    """Main thread only: SIGINT/SIGTERM set a flag instead of interrupting critical persistence.

    Used around state writes (pending B) and from the first stop attempt until the final
    manifest is persisted (pending A), so a repeated Ctrl+C cannot leave ``stopping`` behind.
    """

    def __init__(self) -> None:
        self.pending = False
        self.received = 0
        self._previous: dict[int, Any] | None = None
        self._depth = 0

    def _handler(self, signum: int, frame: Any) -> None:
        self.pending = True
        self.received += 1

    def enter(self) -> None:
        if self._depth == 0 and threading.current_thread() is threading.main_thread():
            self._previous = {number: signal.signal(number, self._handler) for number in (signal.SIGINT, signal.SIGTERM)}
        self._depth += 1

    def exit(self) -> None:
        if self._depth == 0:
            return
        self._depth -= 1
        if self._depth == 0:
            self._restore()

    def release(self) -> None:
        self._depth = 0
        self._restore()

    def _restore(self) -> None:
        if self._previous is not None:
            for number, handler in self._previous.items():
                signal.signal(number, handler)
            self._previous = None

    def take(self) -> bool:
        value, self.pending = self.pending, False
        return value

    def __enter__(self) -> "SignalDeferral":
        self.enter()
        return self

    def __exit__(self, *exc: Any) -> None:
        self.exit()


@contextmanager
def recording_lock(root: Path) -> Iterator[None]:
    """Kernel advisory lock: at most one recorder per authorized storage root."""
    validate_root(root)
    root.mkdir(parents=True, exist_ok=True)
    path = root / ".recording.lock"
    reject_symlinks(path)
    descriptor = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise NeuroPilotError("Já existe uma gravação ativa nesta raiz de sessões.") from exc
        yield
    finally:
        os.close(descriptor)  # Closing releases the lock; never unlink a live lockfile.


class SessionManager:
    """Without ``monitoring`` the I2 contract (manifest v2) is kept; the CLI always passes I3 monitoring."""

    def __init__(self, config: Configuration, *, recorder: VideoRecorder | None = None,
                 monitoring: MonitoringDeps | None = None) -> None:
        self.config = config
        self.storage = SessionStorage(config.sessions_root)
        self.recorder = recorder or VideoRecorder()
        self.monitoring = monitoring
        self.guard: StorageGuard | None = None
        self.monitor: ResourceMonitor | None = None
        self.deferred_signal = False

    def _start_monitoring(self, data: dict[str, Any], video: Path, gpu_plan: GpuPlan | None,
                          recording_started_at: float) -> None:
        """Guard first (protective, must start); resource telemetry is best effort."""
        assert self.monitoring is not None
        monitoring = data["monitoring"]
        values = self.config.to_dict()
        self.guard = StorageGuard(video.parent, values["storage"]["reserve_bytes"],
                                  self.recorder.request_graceful_stop, self.monitoring)
        self.guard.start()
        monitoring["storage_guard"]["status"] = self.guard.status
        monitor = ResourceMonitor(
            session_dir=video.parent, session_id=data["session_id"],
            ffmpeg_pid=getattr(self.recorder.process, "pid", None), video_path=video,
            interval=values["resources"]["sample_interval_seconds"], deps=self.monitoring,
            gpu_plan=gpu_plan or GpuPlan(None, unavailable_reason="disabled"))
        try:
            monitor.start(recording_started_at=recording_started_at)
            self.monitor = monitor
            monitoring["resources"]["status"] = "running"
        except Exception as exc:  # noqa: BLE001 - telemetry never fails the recording.
            monitoring["resources"]["status"] = "failed"
            monitoring["resources"]["error"] = f"{type(exc).__name__}: {exc}"[:240]
        if (video.parent / RESOURCES_FILE).is_file():
            data["artifacts"]["resources"] = RESOURCES_FILE

    def _stop_monitoring(self, data: dict[str, Any]) -> None:
        monitoring = data["monitoring"]
        if self.guard is not None:
            self.guard.stop()
            monitoring["storage_guard"] = self.guard.snapshot()
        if self.monitor is not None:
            summary = self.monitor.stop()
            monitoring["resources"] = summary

    def _capture(self, data: dict[str, Any], command: list[str], video: Path, deferral: SignalDeferral,
                 gpu_plan: GpuPlan | None) -> tuple[str, StopResult | None, BaseException | None]:
        reason = "duration"
        result: StopResult | None = None
        error: BaseException | None = None
        record = data["recording"]
        record["started_at"] = utc_now()
        started = time.monotonic()
        try:
            try:
                self.recorder.start(command)
            finally:
                if self.recorder.process is not None:  # Spawned child may have created the video.
                    data["artifacts"]["video"] = video.name
            if self.monitoring is not None:
                self._start_monitoring(data, video, gpu_plan, started)
            data["state"] = "recording"
            with deferral:
                self.storage.write_manifest(data)
            if deferral.take():
                reason = "user"  # Pending B: Ctrl+C during the state write is a user stop, not an error.
            else:
                try:
                    self.recorder.wait(float(self.config.to_dict()["video"]["duration_seconds"]) + 10)
                except KeyboardInterrupt:
                    reason = "user"
                except subprocess.TimeoutExpired:
                    reason = "watchdog"
            data["state"] = "stopping"
            with deferral:
                self.storage.write_manifest(data)
            deferral.take()  # Already stopping: a repeated request changes nothing.
        except (Exception, KeyboardInterrupt) as exc:
            error = exc
            reason = "user" if isinstance(exc, KeyboardInterrupt) else "error"
        finally:
            deferral.enter()  # Pending A: from the first stop attempt until the final write.
            if self.recorder.process is not None:
                try:
                    result = self.recorder.stop()  # Exactly one bounded stop attempt, even after persistence failure.
                except (Exception, KeyboardInterrupt) as exc:
                    if error is not None:
                        error.add_note(f"Falha adicional de encerramento: {exc!r}")
                    else:
                        error = exc
                    record["forced"] = True
            if self.monitoring is not None:
                self._stop_monitoring(data)
            record["ended_at"] = utc_now()
            record["elapsed_seconds"] = max(0.0, time.monotonic() - started)
        return reason, result, error

    def record(self) -> dict[str, Any]:
        with termination_requests():
            return self._record()

    def _record(self) -> dict[str, Any]:
        validate_capture_config(self.config)
        tools = preflight()
        check_monitor(self.config, monitor_geometry(self.config.to_dict()["display"]))
        gpu_plan = prepare_gpu(self.monitoring) if self.monitoring is not None else None
        with recording_lock(self.storage.root):
            for entry in self.storage.catalog():
                if entry.get("state") in ("recording", "stopping"):
                    raise NeuroPilotError("Há sessão ativa/incompleta no catálogo; recuperação explícita é reservada a sub-incremento futuro.")
                if entry.get("state") == "interrupted":
                    previous = self.storage.read(entry["session_id"])["recording"]
                    if previous["forced"] and previous["returncode"] is None:
                        raise NeuroPilotError("Encerramento anterior não confirmado; verifique processos antes de nova gravação.")
            free = None
            if self.monitoring is not None:  # D5: refuse before any session exists.
                free = check_free_space(self.storage.root, self.config.to_dict()["storage"]["min_free_bytes"],
                                        self.monitoring)
            data = self.storage.create(self.config, recording=True, schema_version=3 if self.monitoring else 2)
            if free is not None:
                data["monitoring"]["preflight_free_bytes"] = free
            data["versions"].update(ffmpeg=tools["ffmpeg_version"], ffprobe=tools["ffprobe_version"])
            directory = self.storage.root / data["session_id"]
            video = directory / "recording.mkv"
            diagnostic = directory / "ffmpeg.log"
            data["artifacts"] = {"diagnostic": diagnostic.name}
            command = recording_command(self.config, tools["ffmpeg"], video)
            deferral = SignalDeferral()
            try:
                reason, result, error = self._capture(data, command, video, deferral, gpu_plan)
                self._finalize(data, tools, video, diagnostic, reason, result, error)
                self.storage.write_manifest(data)
            finally:
                deferral.release()
                self.deferred_signal = deferral.received > 0
            return data

    def _finalize(self, data: dict[str, Any], tools: dict[str, str], video: Path, diagnostic: Path,
                  reason: str, result: StopResult | None, error: BaseException | None) -> None:
        record = data["recording"]
        trigger = data["monitoring"]["storage_guard"]["trigger"] if data["schema_version"] == 3 else None
        if trigger is not None and reason in ("duration", "user"):
            reason = trigger  # The protective request came first; FFmpeg exited because of it.
        record["stop_reason"] = reason
        if result is not None:
            record["returncode"] = result.returncode
            record["forced"] = result.forced
            record["shutdown_seconds"] = result.elapsed_seconds
        if data["schema_version"] == 3:
            requested, observed = self.recorder.stop_requested_at, self.recorder.exit_observed_at
            record["stop_requested"] = requested is not None
            # Pending C: time from the first stop request to the observed exit; null if none was needed.
            record["shutdown_seconds"] = (max(0.0, observed - requested)
                                          if requested is not None and observed is not None else None)
        try:
            with diagnostic.open("xb") as stream:
                payload = self.recorder.diagnostic().encode("utf-8")[-64 * 1024:]
                stream.write(payload.decode("utf-8", errors="ignore").encode("utf-8"))
            if error is not None:
                raise NeuroPilotError(f"Falha de gravação: {type(error).__name__}: {str(error) or 'operação interrompida'}") from error
            if result is None or result.forced or reason == "watchdog":
                raise NeuroPilotError("Gravação interrompida por watchdog ou encerramento forçado.")
            allowed_codes = (0,) if reason == "duration" else (0, 255)
            if result.returncode not in allowed_codes:
                raise NeuroPilotError(f"FFmpeg encerrou com código {result.returncode}; consulte o diagnóstico local.")
            record["inspection"] = inspect_video(video, tools["ffprobe"], self.config)
            data["state"] = "completed"
        except (Exception, KeyboardInterrupt) as exc:
            data["state"] = "interrupted" if record["forced"] or reason == "watchdog" else "failed"
            record["error"] = str(exc) or type(exc).__name__
            if reason not in ("user", "watchdog", "storage", "guard_unavailable"):
                record["stop_reason"] = "error"
        finally:
            self.recorder.close()
        if data["schema_version"] == 3:
            budget = data["monitoring"]["budget"]
            try:
                budget["final_video_bytes"] = video.stat().st_size if "video" in data["artifacts"] else None
            except OSError:
                budget["final_video_bytes"] = None
            final = budget["final_video_bytes"]
            budget["exceeded"] = None if final is None else final > budget["video_budget_bytes"]
