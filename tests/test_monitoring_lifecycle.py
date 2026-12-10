"""I3 lifecycle: monitored recording (manifest v3), storage guard, pendings A/B/C and CLI.

Synthetic only: fake FFmpeg process, fake psutil, fake disk; no screen, GPU, sensors or network.
"""

import json
import signal
import subprocess
import sys
import threading
import types
from copy import deepcopy
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from neuropilot_local.cli import main
from neuropilot_local.config import Configuration, validate_config
from neuropilot_local.errors import NeuroPilotError, ValidationError
from neuropilot_local.manifest import validate_manifest
from neuropilot_local.recorder import VideoRecorder
from neuropilot_local.resources import RESOURCES_FILE, MonitoringDeps
from neuropilot_local.session import SessionManager
from neuropilot_local.storage import SessionStorage

GIB = 1024**3


@pytest.fixture(autouse=True)
def forbid_real_sensors(monkeypatch: pytest.MonkeyPatch) -> None:
    psutil_module = types.ModuleType("psutil")

    def forbidden(*args: Any, **kwargs: Any) -> None:
        raise AssertionError("tests must not read real process/host sensors")

    for name in ("cpu_percent", "cpu_count", "virtual_memory", "Process"):
        setattr(psutil_module, name, forbidden)
    monkeypatch.setitem(sys.modules, "psutil", psutil_module)

    mss_exception = types.ModuleType("mss.exception")

    class ScreenShotError(Exception):
        pass

    mss_exception.ScreenShotError = ScreenShotError  # type: ignore[attr-defined]
    mss_module = types.ModuleType("mss")

    def forbidden_x11(*args: Any, **kwargs: Any) -> None:
        raise AssertionError("tests must not query a real X11 display")

    mss_module.mss = forbidden_x11  # type: ignore[attr-defined]
    mss_module.exception = mss_exception  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "mss", mss_module)
    monkeypatch.setitem(sys.modules, "mss.exception", mss_exception)
    monkeypatch.setattr("shutil.disk_usage", forbidden)
    monkeypatch.setattr("shutil.which", lambda name: pytest.fail(f"unexpected PATH lookup: {name}"))


class FakeProcess:
    """Same contract as the I2 fake, plus a pid for the process-tree collector."""
    pid = 4242

    def __init__(self, outcomes: list[Any] | None = None) -> None:
        self.outcomes = list(outcomes if outcomes is not None else [0])
        self.returncode: int | None = None
        self.stderr = BytesIO(b"synthetic diagnostic")
        self.signals: list[int] = []

    def poll(self) -> int | None:
        return self.returncode

    def wait(self, timeout: float) -> int:
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, BaseException):
            raise outcome
        self.returncode = outcome
        return outcome

    def send_signal(self, value: int) -> None:
        self.signals.append(value)


class BlockingProcess(FakeProcess):
    """Runs until it receives SIGINT, then exits like FFmpeg (255)."""

    def __init__(self) -> None:
        super().__init__([])
        self._interrupted = threading.Event()

    def wait(self, timeout: float) -> int:
        if self.returncode is not None:
            return self.returncode
        if not self._interrupted.wait(timeout):
            raise subprocess.TimeoutExpired("synthetic ffmpeg", timeout)
        self.returncode = 255
        return 255

    def send_signal(self, value: int) -> None:
        self.signals.append(value)
        if value == signal.SIGINT:
            self._interrupted.set()


def make_recorder(process: FakeProcess, payload: bytes = b"synthetic bytes; not a real video") -> VideoRecorder:
    def factory(command: list[str], **kwargs: Any) -> FakeProcess:
        Path(command[-1]).write_bytes(payload)
        return process
    return VideoRecorder(process_factory=factory)


class FakePsutil:
    class NoSuchProcess(Exception):
        pass

    class ZombieProcess(NoSuchProcess):
        pass

    class AccessDenied(Exception):
        pass

    def cpu_count(self, logical: bool = True) -> int:
        return 8

    def cpu_percent(self, interval: Any = None) -> float:
        return 12.5

    def virtual_memory(self) -> Any:
        return SimpleNamespace(total=32 * GIB, available=20 * GIB, percent=37.5)

    def Process(self, pid: int) -> Any:  # noqa: N802
        return SimpleNamespace(pid=pid, cpu_percent=lambda interval=None: 3.0,
                               memory_info=lambda: SimpleNamespace(rss=1000),
                               children=lambda recursive=False: [], parents=lambda: [])


class Disk:
    """Free-space script: values are consumed in order, the last one repeats."""

    def __init__(self, values: list[Any]) -> None:
        self.values = list(values)
        self.calls = 0
        self.lock = threading.Lock()

    def __call__(self, path: Any) -> Any:
        with self.lock:
            self.calls += 1
            value = self.values.pop(0) if len(self.values) > 1 else self.values[0]
        if isinstance(value, BaseException):
            raise value
        return SimpleNamespace(free=value, total=500 * GIB)


def deps(disk: Any = None, **kwargs: Any) -> MonitoringDeps:
    values = {"psutil_module": FakePsutil(), "disk_usage": disk or Disk([100 * GIB]), "gpu_enabled": False,
              "guard_poll_seconds": 0.005, "guard_grace_seconds": 0.05}
    values.update(kwargs)
    return MonitoringDeps(**values)


@pytest.fixture
def short_config(config_data: dict[str, Any], tmp_path: Path) -> Configuration:
    config_data["video"]["duration_seconds"] = 2  # Bounds any wait if a fake misbehaves.
    config_data["resources"]["sample_interval_seconds"] = 0.01
    return validate_config(config_data, base_dir=tmp_path)


@pytest.fixture
def fake_environment(monkeypatch: pytest.MonkeyPatch, short_config: Configuration) -> None:
    tools = {"ffmpeg": "/synthetic/ffmpeg", "ffprobe": "/synthetic/ffprobe",
             "ffmpeg_version": "ffmpeg version synthetic", "ffprobe_version": "ffprobe version synthetic"}
    geometry = short_config.to_dict()["monitor"]
    monkeypatch.setattr("neuropilot_local.session.preflight", lambda: tools)
    monkeypatch.setattr("neuropilot_local.session.monitor_geometry", lambda display: [geometry])
    monkeypatch.setattr("neuropilot_local.session.inspect_video", lambda *args: {
        "codec": "h264", "width": 1920, "height": 1080, "duration_seconds": 2.0, "decode_checked": False,
    })


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines()]


# ----------------------------------------------------------------------------- monitored recording

def test_monitored_recording_is_v3_with_resources_and_guard(short_config: Configuration, fake_environment: None) -> None:
    process = FakeProcess()
    manager = SessionManager(short_config, recorder=make_recorder(process), monitoring=deps())
    result = manager.record()
    record, monitoring = result["recording"], result["monitoring"]
    assert result["schema_version"] == 3 and result["state"] == "completed"
    assert record["stop_reason"] == "duration" and record["experimental_evaluation"] == "not_evaluated"
    assert record["stop_requested"] is False and record["shutdown_seconds"] is None  # Pending C.
    assert result["artifacts"] == {"diagnostic": "ffmpeg.log", "video": "recording.mkv", "resources": RESOURCES_FILE}
    assert monitoring["preflight_free_bytes"] == 100 * GIB
    assert monitoring["resources"]["status"] == "complete" and monitoring["resources"]["error"] is None
    guard = monitoring["storage_guard"]
    assert guard["status"] == "stopped" and guard["trigger"] is None and guard["degraded"] is False
    assert guard["reserve_bytes"] == 5 * GIB and guard["min_free_bytes_observed"] == 100 * GIB
    size = len(b"synthetic bytes; not a real video")
    assert monitoring["budget"] == {"video_budget_bytes": 4 * GIB, "final_video_bytes": size, "exceeded": False}
    assert manager.storage.read(result["session_id"]) == result
    records = read_jsonl(short_config.sessions_root / result["session_id"] / RESOURCES_FILE)
    assert records[0]["kind"] == "header" and records[0]["ffmpeg_pid"] == FakeProcess.pid
    assert records[-1]["kind"] == "summary" and records[-2]["trigger"] == "final"
    final = records[-2]
    assert final["metrics"]["cpu.global.percent_total"] == 12.5 and final["metrics"]["disk.free_bytes"] == 100 * GIB
    assert final["unavailable"]["gpu"] == "disabled"


@pytest.mark.parametrize("disk,message", [
    (Disk([13 * GIB - 1]), "insuficiente"),
    (Disk([OSError("synthetic statvfs failure")]), "indisponível"),
])
def test_preflight_space_refuses_without_session(short_config: Configuration, fake_environment: None,
                                                 disk: Disk, message: str) -> None:
    process = FakeProcess()
    manager = SessionManager(short_config, recorder=make_recorder(process), monitoring=deps(disk))
    with pytest.raises(NeuroPilotError, match=message):
        manager.record()
    assert manager.recorder.process is None and manager.storage.catalog() == []


def test_low_space_triggers_controlled_storage_stop(short_config: Configuration, fake_environment: None) -> None:
    process = BlockingProcess()
    disk = Disk([100 * GIB, 100 * GIB, 6 * GIB, 4 * GIB])  # preflight, first guard check, then below 5 GiB.
    manager = SessionManager(short_config, recorder=make_recorder(process), monitoring=deps(disk))
    result = manager.record()
    record, guard = result["recording"], result["monitoring"]["storage_guard"]
    assert result["state"] == "completed" and record["stop_reason"] == "storage"
    assert guard["trigger"] == "storage" and guard["min_free_bytes_observed"] == 4 * GIB
    assert process.signals == [signal.SIGINT]  # One graceful request, no escalation.
    assert record["returncode"] == 255 and record["forced"] is False
    assert record["stop_requested"] is True and record["shutdown_seconds"] is not None
    assert record["experimental_evaluation"] == "not_evaluated"  # Integrity ≠ criteria (D4).


def test_persistently_unavailable_guard_stops_recording(short_config: Configuration, fake_environment: None) -> None:
    process = BlockingProcess()
    disk = Disk([100 * GIB, OSError("synthetic statvfs failure")])
    manager = SessionManager(short_config, recorder=make_recorder(process), monitoring=deps(disk))
    result = manager.record()
    guard = result["monitoring"]["storage_guard"]
    assert result["recording"]["stop_reason"] == "guard_unavailable" and guard["trigger"] == "guard_unavailable"
    assert guard["degraded"] is True and guard["failed_checks"] >= 1 and "statvfs" in guard["last_error"]
    assert guard["longest_gap_seconds"] >= 0.05
    assert process.signals == [signal.SIGINT]


def test_transient_guard_failure_is_recorded_as_degraded(short_config: Configuration, fake_environment: None) -> None:
    disk = Disk([100 * GIB, OSError("glitch"), 100 * GIB])  # preflight, failed first guard check, recovery.
    manager = SessionManager(short_config, recorder=make_recorder(FakeProcess([0])), monitoring=deps(disk))
    result = manager.record()
    guard = result["monitoring"]["storage_guard"]
    assert result["state"] == "completed" and guard["trigger"] is None
    assert guard["degraded"] is True and guard["failed_checks"] >= 1


def test_budget_excess_is_explicit_without_stopping(config_data: dict[str, Any], tmp_path: Path,
                                                   monkeypatch: pytest.MonkeyPatch) -> None:
    config_data["video"]["duration_seconds"] = 2
    config_data["storage"]["video_budget_bytes"] = 8
    config = validate_config(config_data, base_dir=tmp_path)
    tools = {"ffmpeg": "/synthetic/ffmpeg", "ffprobe": "/synthetic/ffprobe",
             "ffmpeg_version": "ffmpeg version synthetic", "ffprobe_version": "ffprobe version synthetic"}
    monkeypatch.setattr("neuropilot_local.session.preflight", lambda: tools)
    monkeypatch.setattr("neuropilot_local.session.monitor_geometry", lambda display: [config.to_dict()["monitor"]])
    monkeypatch.setattr("neuropilot_local.session.inspect_video", lambda *args: {
        "codec": "h264", "width": 1920, "height": 1080, "duration_seconds": 2.0, "decode_checked": False})
    result = SessionManager(config, recorder=make_recorder(FakeProcess()), monitoring=deps()).record()
    assert result["state"] == "completed"
    assert result["monitoring"]["budget"]["exceeded"] is True
    assert result["monitoring"]["budget"]["final_video_bytes"] > 8


def test_monitor_start_failure_never_fails_recording(short_config: Configuration, fake_environment: None,
                                                     monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(*args: Any, **kwargs: Any) -> None:
        raise OSError("synthetic resources.jsonl failure")

    monkeypatch.setattr("neuropilot_local.resources.JsonlWriter.__init__", refuse)
    result = SessionManager(short_config, recorder=make_recorder(FakeProcess()), monitoring=deps()).record()
    resources = result["monitoring"]["resources"]
    assert result["state"] == "completed" and resources["status"] == "failed"
    assert "synthetic resources.jsonl failure" in resources["error"] and "resources" not in result["artifacts"]
    assert result["monitoring"]["storage_guard"]["status"] == "stopped"


def test_failed_spawn_starts_no_monitoring(short_config: Configuration, fake_environment: None) -> None:
    def factory(*args: Any, **kwargs: Any) -> Any:
        raise OSError("synthetic spawn failure")

    manager = SessionManager(short_config, recorder=VideoRecorder(process_factory=factory), monitoring=deps())
    result = manager.record()
    assert result["state"] == "failed" and result["schema_version"] == 3
    assert result["monitoring"]["resources"]["status"] == "not_started"
    assert result["monitoring"]["storage_guard"]["status"] == "pending"
    assert not (short_config.sessions_root / result["session_id"] / RESOURCES_FILE).exists()


def test_user_stop_measures_shutdown_from_request(short_config: Configuration, fake_environment: None) -> None:
    process = FakeProcess([KeyboardInterrupt(), 255])
    result = SessionManager(short_config, recorder=make_recorder(process), monitoring=deps()).record()
    record = result["recording"]
    assert result["state"] == "completed" and record["stop_reason"] == "user"
    assert record["stop_requested"] is True and record["shutdown_seconds"] is not None
    assert result["monitoring"]["resources"]["status"] == "complete"


def test_monitored_unconfirmed_kill_still_blocks_next_recording(short_config: Configuration,
                                                                 fake_environment: None) -> None:
    timeout = subprocess.TimeoutExpired("synthetic", 1)
    process = FakeProcess([KeyboardInterrupt(), timeout, timeout, timeout])
    result = SessionManager(short_config, recorder=make_recorder(process), monitoring=deps()).record()
    assert result["state"] == "interrupted" and result["recording"]["returncode"] is None
    assert result["recording"]["stop_requested"] is True and result["recording"]["shutdown_seconds"] is None
    with pytest.raises(NeuroPilotError, match="Encerramento anterior não confirmado"):
        SessionManager(short_config, recorder=make_recorder(FakeProcess()), monitoring=deps()).record()


# ----------------------------------------------------------------------------- v3 contract and compatibility

def completed_v3(config: Configuration) -> dict[str, Any]:
    return SessionManager(config, recorder=make_recorder(FakeProcess()), monitoring=deps()).record()


@pytest.mark.parametrize("change", [
    "storage_without_trigger", "trigger_without_reason", "requested_without_shutdown", "shutdown_without_request",
    "evaluated", "budget_inconsistent", "reserve_mismatch", "coverage_range", "status_value", "missing_monitoring",
    "unknown_monitoring_key", "negative_preflight",
])
def test_v3_validation_rejects_false_success(short_config: Configuration, fake_environment: None, change: str) -> None:
    data = completed_v3(short_config)
    record, monitoring = data["recording"], data["monitoring"]
    if change == "storage_without_trigger":
        record["stop_reason"] = "storage"
    elif change == "trigger_without_reason":
        monitoring["storage_guard"]["trigger"] = "storage"
    elif change == "requested_without_shutdown":
        record["stop_requested"] = True
    elif change == "shutdown_without_request":
        record["shutdown_seconds"] = 0.1
    elif change == "evaluated":
        record["experimental_evaluation"] = "passed"
    elif change == "budget_inconsistent":
        monitoring["budget"]["exceeded"] = True
    elif change == "reserve_mismatch":
        monitoring["storage_guard"]["reserve_bytes"] += 1
    elif change == "coverage_range":
        monitoring["resources"]["coverage"] = 1.5
    elif change == "status_value":
        monitoring["resources"]["status"] = "fine"
    elif change == "missing_monitoring":
        del data["monitoring"]
    elif change == "unknown_monitoring_key":
        monitoring["extra"] = 1
    else:
        monitoring["preflight_free_bytes"] = -1
    with pytest.raises(ValidationError):
        validate_manifest(data)


def test_v2_documents_reject_v3_only_fields(short_config: Configuration, fake_environment: None) -> None:
    legacy = SessionManager(short_config, recorder=make_recorder(FakeProcess())).record()
    assert legacy["schema_version"] == 2 and "monitoring" not in legacy
    for mutate in ("storage_reason", "monitoring_key", "v3_recording_key"):
        changed = deepcopy(legacy)
        if mutate == "storage_reason":
            changed["recording"]["stop_reason"] = "storage"
        elif mutate == "monitoring_key":
            changed["monitoring"] = {}
        else:
            changed["recording"]["stop_requested"] = False
        with pytest.raises(ValidationError):
            validate_manifest(changed)


def test_catalog_keeps_v1_v2_v3_side_by_side_without_migration(short_config: Configuration,
                                                                fake_environment: None) -> None:
    storage = SessionStorage(short_config.sessions_root)
    v1 = storage.create(short_config)
    v2 = SessionManager(short_config, recorder=make_recorder(FakeProcess())).record()
    v1_bytes = (short_config.sessions_root / v1["session_id"] / "manifest.json").read_bytes()
    v2_bytes = (short_config.sessions_root / v2["session_id"] / "manifest.json").read_bytes()
    v3 = completed_v3(short_config)
    catalog = storage.catalog()
    assert len(catalog) == 3 and all(entry["status"] == "valid" for entry in catalog)
    assert {storage.read(item["session_id"])["schema_version"] for item in (v1, v2, v3)} == {1, 2, 3}
    assert (short_config.sessions_root / v1["session_id"] / "manifest.json").read_bytes() == v1_bytes
    assert (short_config.sessions_root / v2["session_id"] / "manifest.json").read_bytes() == v2_bytes


def test_v3_transitions_and_final_immutability(short_config: Configuration, fake_environment: None) -> None:
    storage = SessionStorage(short_config.sessions_root)
    created = storage.create(short_config, recording=True, schema_version=3)
    jump = deepcopy(created)
    jump["state"] = "stopping"
    jump["recording"]["started_at"] = jump["created_at"]
    jump["monitoring"]["preflight_free_bytes"] = 100 * GIB  # Otherwise valid: only the jump is wrong.
    with pytest.raises(ValidationError, match="transição"):
        storage.write_manifest(jump)
    done = completed_v3(short_config)
    changed = deepcopy(done)
    changed["monitoring"]["resources"]["samples"] += 1
    changed["monitoring"]["resources"]["written_samples"] += 1
    changed["monitoring"]["resources"]["attempted_samples"] += 1
    with pytest.raises(ValidationError, match="imutável"):
        storage.write_manifest(changed)


# ----------------------------------------------------------------------------- pendings A and B

def raise_sigint() -> None:
    signal.raise_signal(signal.SIGINT)  # In-process signal, as a real Ctrl+C would deliver.


@pytest.mark.parametrize("monitored", [False, True], ids=["v2", "v3"])
def test_pending_a_signal_during_final_write_is_deferred(short_config: Configuration, fake_environment: None,
                                                         monkeypatch: pytest.MonkeyPatch, monitored: bool) -> None:
    manager = SessionManager(short_config, recorder=make_recorder(FakeProcess()),
                             monitoring=deps() if monitored else None)
    original = manager.storage.write_manifest

    def writer(data: dict[str, Any]) -> None:
        if data["state"] == "completed":
            raise_sigint()
        original(data)

    monkeypatch.setattr(manager.storage, "write_manifest", writer)
    result = manager.record()
    assert result["state"] == "completed" and manager.deferred_signal is True
    assert manager.storage.read(result["session_id"])["state"] == "completed"  # Never stuck in stopping.
    assert signal.getsignal(signal.SIGINT) is signal.default_int_handler


def test_pending_a_signal_during_inspection_does_not_abort(short_config: Configuration, fake_environment: None,
                                                           monkeypatch: pytest.MonkeyPatch) -> None:
    def inspector(*args: Any) -> dict[str, Any]:
        raise_sigint()
        return {"codec": "h264", "width": 1920, "height": 1080, "duration_seconds": 2.0, "decode_checked": False}

    monkeypatch.setattr("neuropilot_local.session.inspect_video", inspector)
    manager = SessionManager(short_config, recorder=make_recorder(FakeProcess()))
    result = manager.record()
    assert result["state"] == "completed" and manager.deferred_signal is True


@pytest.mark.parametrize("monitored", [False, True], ids=["v2", "v3"])
def test_pending_b_signal_during_recording_write_is_user_stop(short_config: Configuration, fake_environment: None,
                                                              monkeypatch: pytest.MonkeyPatch, monitored: bool) -> None:
    process = FakeProcess([255])
    manager = SessionManager(short_config, recorder=make_recorder(process), monitoring=deps() if monitored else None)
    original = manager.storage.write_manifest

    def writer(data: dict[str, Any]) -> None:
        if data["state"] == "recording":
            raise_sigint()
        original(data)

    monkeypatch.setattr(manager.storage, "write_manifest", writer)
    result = manager.record()
    assert result["recording"]["stop_reason"] == "user" and result["state"] == "completed"
    assert result["recording"]["error"] is None and process.signals == [signal.SIGINT]
    assert manager.storage.read(result["session_id"]) == result


def test_keyboard_interrupt_outside_wait_is_classified_as_user(short_config: Configuration, fake_environment: None,
                                                              monkeypatch: pytest.MonkeyPatch) -> None:
    manager = SessionManager(short_config, recorder=make_recorder(FakeProcess([0])), monitoring=deps())
    monkeypatch.setattr(manager, "_start_monitoring", lambda *args: (_ for _ in ()).throw(KeyboardInterrupt()))
    result = manager.record()
    assert result["recording"]["stop_reason"] == "user" and result["state"] == "failed"
    assert "KeyboardInterrupt" in result["recording"]["error"]


# ----------------------------------------------------------------------------- recorder protective stop

def test_graceful_request_is_single_and_respects_stop() -> None:
    process = BlockingProcess()
    recorder = VideoRecorder(process_factory=lambda *args, **kwargs: process)
    recorder.start(["synthetic"])
    assert recorder.request_graceful_stop() is True
    assert recorder.request_graceful_stop() is False
    assert recorder.stop_requested_at is not None
    assert process.wait(1) == 255
    result = recorder.stop()
    assert process.signals == [signal.SIGINT] and result.signaled is False and result.forced is False
    assert recorder.exit_observed_at is not None
    assert recorder.request_graceful_stop() is False
    recorder.close()


def test_graceful_request_ignored_before_start_and_after_exit() -> None:
    recorder = VideoRecorder(process_factory=lambda *args, **kwargs: FakeProcess([0]))
    assert recorder.request_graceful_stop() is False
    recorder.start(["synthetic"])
    recorder.wait(1)
    assert recorder.request_graceful_stop() is False and recorder.stop_requested_at is None
    recorder.close()


# ----------------------------------------------------------------------------- CLI

def write_config(config_data: dict[str, Any], tmp_path: Path) -> Path:
    path = tmp_path / "config.json"
    path.write_text(json.dumps(config_data))
    return path


@pytest.mark.parametrize("state,reason,guard,code", [
    ("completed", "duration", {"degraded": False}, 0),
    ("completed", "storage", {"degraded": False}, 3),
    ("completed", "guard_unavailable", {"degraded": True}, 3),
    ("completed", "duration", {"degraded": True}, 0),
    ("failed", "error", {"degraded": False}, 1),
])
def test_cli_exit_codes_distinguish_protective_stops(config_data: dict[str, Any], tmp_path: Path,
                                                     monkeypatch: pytest.MonkeyPatch,
                                                     capsys: pytest.CaptureFixture[str],
                                                     state: str, reason: str, guard: dict[str, Any], code: int) -> None:
    def record(manager: SessionManager) -> dict[str, Any]:
        assert isinstance(manager.monitoring, MonitoringDeps)  # CLI always records with I3 monitoring.
        return {"state": state, "session_id": "synthetic-id", "recording": {"stop_reason": reason},
                "monitoring": {"storage_guard": guard}}

    monkeypatch.setattr(SessionManager, "record", record)
    monkeypatch.delenv("DISPLAY", raising=False)
    assert main(["record", "--config", str(write_config(config_data, tmp_path)), "--confirm-capture"]) == code
    err = capsys.readouterr().err
    if code == 3:
        assert "proteção de armazenamento" in err and "critérios experimentais" in err
    if guard["degraded"]:
        assert "degradada" in err


def test_cli_reports_deferred_signal(config_data: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                     capsys: pytest.CaptureFixture[str]) -> None:
    def record(manager: SessionManager) -> dict[str, Any]:
        manager.deferred_signal = True
        return {"state": "completed", "session_id": "synthetic-id"}

    monkeypatch.setattr(SessionManager, "record", record)
    monkeypatch.delenv("DISPLAY", raising=False)
    assert main(["record", "--config", str(write_config(config_data, tmp_path)), "--confirm-capture"]) == 0
    assert "adiado" in capsys.readouterr().err


def test_cli_cancel_message_no_longer_claims_finalization(config_data: dict[str, Any], tmp_path: Path,
                                                          monkeypatch: pytest.MonkeyPatch,
                                                          capsys: pytest.CaptureFixture[str]) -> None:
    def record(manager: SessionManager) -> dict[str, Any]:
        raise KeyboardInterrupt

    monkeypatch.setattr(SessionManager, "record", record)
    monkeypatch.delenv("DISPLAY", raising=False)
    assert main(["record", "--config", str(write_config(config_data, tmp_path)), "--confirm-capture"]) == 130
    err = capsys.readouterr().err
    assert "durante finalização" not in err and "confira o catálogo" in err


# --- I3.1: regressões da auditoria docs/I3_REVIEW_FIXES.md (I3-01 a I3-08) ---

@pytest.mark.parametrize("outcomes,expected_state", [
    ([0], "failed"),
    ([subprocess.TimeoutExpired("s", 1), subprocess.TimeoutExpired("s", 1), subprocess.TimeoutExpired("s", 1)],
     "interrupted"),
], ids=["normal_stop", "unconfirmed_kill"])
def test_i3_01_guard_thread_start_failure_still_finalizes_session(
        short_config: Configuration, fake_environment: None, monkeypatch: pytest.MonkeyPatch,
        outcomes: list[Any], expected_state: str) -> None:
    original_start = threading.Thread.start

    def fail_guard(self: threading.Thread) -> None:
        if self.name == "storage-guard":
            raise RuntimeError("synthetic guard thread start failure")
        original_start(self)

    monkeypatch.setattr("neuropilot_local.resources.threading.Thread.start", fail_guard)
    process = FakeProcess(outcomes)
    manager = SessionManager(short_config, recorder=make_recorder(process), monitoring=deps())
    result = manager.record()
    assert result["state"] == expected_state and process.stderr.closed
    assert (short_config.sessions_root / result["session_id"] / "ffmpeg.log").is_file()
    assert manager.storage.read(result["session_id"]) == result
    if expected_state == "interrupted":
        with pytest.raises(NeuroPilotError, match="Encerramento anterior não confirmado"):
            SessionManager(short_config, recorder=make_recorder(FakeProcess()), monitoring=deps()).record()


@pytest.mark.parametrize("mutation", [
    "written_gt_attempted", "samples_mismatch", "temporal_mismatch", "temporal_with_zero_expected",
    "valid_gt_written", "availability_with_zero_written", "effective_with_zero_expected", "metric_keys_mismatch",
])
def test_i3_03_manifest_v3_validates_telemetry_quality_invariants(
        short_config: Configuration, fake_environment: None, mutation: str) -> None:
    data = completed_v3(short_config)
    res = data["monitoring"]["resources"]
    res.update({
        "samples": 2, "expected_samples": 2, "attempted_samples": 2, "written_samples": 2,
        "coverage": 1.0, "temporal_coverage": 1.0,
        "valid_samples_by_metric": {"disk.free_bytes": 2},
        "availability_by_metric": {"disk.free_bytes": 1.0},
        "effective_coverage_by_metric": {"disk.free_bytes": 1.0},
    })
    if mutation == "written_gt_attempted":
        res["attempted_samples"] = 1
    elif mutation == "samples_mismatch":
        res["samples"] = 1
    elif mutation == "temporal_mismatch":
        res["temporal_coverage"] = 0.5
    elif mutation == "temporal_with_zero_expected":
        res["expected_samples"] = 0
        res["coverage"] = 0.0
        res["temporal_coverage"] = 0.0
        res["effective_coverage_by_metric"] = {"disk.free_bytes": None}
    elif mutation == "valid_gt_written":
        res["valid_samples_by_metric"]["disk.free_bytes"] = 3
    elif mutation == "availability_with_zero_written":
        res["samples"] = 0
        res["written_samples"] = 0
        res["coverage"] = 0.0
        res["temporal_coverage"] = 0.0
        res["valid_samples_by_metric"]["disk.free_bytes"] = 0
        res["availability_by_metric"]["disk.free_bytes"] = 0.0
        res["effective_coverage_by_metric"]["disk.free_bytes"] = 0.0
    elif mutation == "effective_with_zero_expected":
        res["expected_samples"] = 0
        res["coverage"] = None
        res["temporal_coverage"] = None
        res["effective_coverage_by_metric"]["disk.free_bytes"] = 0.0
    else:
        res["availability_by_metric"]["other"] = 1.0
    with pytest.raises(ValidationError):
        validate_manifest(data)


def test_i3_05_finalize_uses_frozen_guard_snapshot_not_live_attribute(
        short_config: Configuration, fake_environment: None, monkeypatch: pytest.MonkeyPatch) -> None:
    manager = SessionManager(short_config, recorder=make_recorder(FakeProcess([0])), monitoring=deps())
    original_stop = manager._stop_monitoring

    def stop_then_mutate_live_trigger(data: dict[str, Any]) -> None:
        original_stop(data)
        assert manager.guard is not None
        # Simulates a late unresponsive guard waking up after snapshot() was frozen.
        manager.guard.trigger = "storage"

    monkeypatch.setattr(manager, "_stop_monitoring", stop_then_mutate_live_trigger)
    result = manager.record()
    assert result["state"] == "completed" and result["recording"]["stop_reason"] == "duration"
    assert result["monitoring"]["storage_guard"]["trigger"] is None


@pytest.mark.parametrize("reason", ["storage", "guard_unavailable"])
def test_i3_06_cli_protective_stop_preserves_not_evaluated_wording(
        config_data: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], reason: str) -> None:
    def record(manager: SessionManager) -> dict[str, Any]:
        return {"state": "completed", "session_id": "synthetic-id", "recording": {"stop_reason": reason},
                "monitoring": {"storage_guard": {"degraded": reason == "guard_unavailable"}}}

    monkeypatch.setattr(SessionManager, "record", record)
    monkeypatch.delenv("DISPLAY", raising=False)
    assert main(["record", "--config", str(write_config(config_data, tmp_path)), "--confirm-capture"]) == 3
    err = capsys.readouterr().err
    assert "proteção de armazenamento" in err and "não avaliados" in err and "não atendidos" not in err


def test_i3_07_synthetic_barriers_block_mss_and_which_loudly() -> None:
    import shutil
    from neuropilot_local.recorder import monitor_geometry

    with pytest.raises(AssertionError, match="X11"):
        monitor_geometry(":99")
    with pytest.raises(pytest.fail.Exception, match="PATH"):
        shutil.which("nvidia-smi")


@pytest.mark.parametrize("int_flag,budget_bytes", [(0, 4 * GIB), (1, 1)])
def test_i3_08_budget_exceeded_rejects_non_bool_integers(
        config_data: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
        int_flag: int, budget_bytes: int) -> None:
    config_data["video"]["duration_seconds"] = 2
    config_data["resources"]["sample_interval_seconds"] = 0.01
    config_data["storage"]["video_budget_bytes"] = budget_bytes
    config = validate_config(config_data, base_dir=tmp_path)
    tools = {"ffmpeg": "/synthetic/ffmpeg", "ffprobe": "/synthetic/ffprobe",
             "ffmpeg_version": "ffmpeg version synthetic", "ffprobe_version": "ffprobe version synthetic"}
    monkeypatch.setattr("neuropilot_local.session.preflight", lambda: tools)
    monkeypatch.setattr("neuropilot_local.session.monitor_geometry", lambda display: [config.to_dict()["monitor"]])
    monkeypatch.setattr("neuropilot_local.session.inspect_video", lambda *args: {
        "codec": "h264", "width": 1920, "height": 1080, "duration_seconds": 2.0, "decode_checked": False})
    data = completed_v3(config)
    data["monitoring"]["budget"]["exceeded"] = int_flag
    with pytest.raises(ValidationError):
        validate_manifest(data)
