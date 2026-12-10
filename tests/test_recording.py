"""I2 contracts and subprocess failures; no screen, GPU or real FFmpeg."""

import json
import signal
import subprocess
from copy import deepcopy
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from neuropilot_local.cli import main
from neuropilot_local.config import Configuration, validate_config
from neuropilot_local.errors import NeuroPilotError, ValidationError
from neuropilot_local.manifest import new_manifest, validate_manifest
from neuropilot_local.recorder import (
    LOG_LIMIT, VideoRecorder, check_monitor, inspect_video, preflight,
    recording_command, validate_capture_config,
)
from neuropilot_local.session import SessionManager, recording_lock, termination_requests
from neuropilot_local.storage import SessionStorage


class FakeProcess:
    def __init__(self, outcomes: list[Any] | None = None, diagnostic: bytes = b"synthetic diagnostic") -> None:
        self.outcomes = list(outcomes if outcomes is not None else [0])
        self.returncode: int | None = None
        self.stderr = BytesIO(diagnostic)
        self.signals: list[int] = []
        self.timeouts: list[float] = []

    def poll(self) -> int | None:
        return self.returncode

    def wait(self, timeout: float) -> int:
        self.timeouts.append(timeout)
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, BaseException):
            raise outcome
        self.returncode = outcome
        return outcome

    def send_signal(self, value: int) -> None:
        self.signals.append(value)


def timeout() -> subprocess.TimeoutExpired:
    return subprocess.TimeoutExpired("synthetic ffmpeg", 1)


@pytest.fixture
def fake_environment(config: Configuration, monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    tools = {"ffmpeg": "/synthetic/ffmpeg", "ffprobe": "/synthetic/ffprobe",
             "ffmpeg_version": "ffmpeg version synthetic", "ffprobe_version": "ffprobe version synthetic"}
    geometry = config.to_dict()["monitor"]
    monkeypatch.setattr("neuropilot_local.session.preflight", lambda: tools)
    monkeypatch.setattr("neuropilot_local.session.monitor_geometry", lambda display: [geometry])
    monkeypatch.setattr("neuropilot_local.session.inspect_video", lambda *args: {
        "codec": "h264", "width": 1920, "height": 1080, "duration_seconds": 30, "decode_checked": False,
    })
    return tools


def make_recorder(process: FakeProcess) -> VideoRecorder:
    def factory(command: list[str], **kwargs: Any) -> FakeProcess:
        assert kwargs["start_new_session"] is True
        assert kwargs["stdin"] == subprocess.DEVNULL
        assert "shell" not in kwargs
        assert command[-2] == "matroska"
        Path(command[-1]).write_bytes(b"synthetic bytes; not a real video")
        return process
    return VideoRecorder(process_factory=factory)


def test_recording_command_uses_resolved_region_and_safe_arguments(config: Configuration) -> None:
    command = recording_command(config, "/synthetic/ffmpeg", Path("/synthetic/recording.mkv"))
    assert command[command.index("-i") + 1] == ":99+1920,0"
    assert command[command.index("-video_size") + 1] == "1920x1080"
    assert command[command.index("-framerate") + 1] == "60"
    assert command[command.index("-c:v") + 1] == "h264_nvenc"
    assert command[command.index("-preset") + 1] == "p4"
    assert command[command.index("-cq") + 1] == "23"
    assert "-n" in command and "-an" in command and "-nostdin" in command


@pytest.mark.parametrize("field,value", [("display", "-bad"), ("display", "host:0"), ("display", ":0 bad"),
                                         ("fps", 10**400), ("duration_seconds", 86401), ("left", -1)])
def test_capture_specific_bounds(config_data: dict[str, Any], tmp_path: Path, field: str, value: Any) -> None:
    if field == "display":
        config_data[field] = value
    elif field == "left":
        config_data["monitor"][field] = value
    else:
        config_data["video"][field] = value
    config = validate_config(config_data, base_dir=tmp_path)
    with pytest.raises(ValidationError):
        validate_capture_config(config)


def test_changed_monitor_rejected(config: Configuration) -> None:
    with pytest.raises(ValidationError):
        check_monitor(config, [])
    with pytest.raises(ValidationError):
        check_monitor(config, [{"left": 0, "top": 0, "width": 1920, "height": 1080}])


def test_preflight_requires_tools_and_nvenc(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("neuropilot_local.recorder.shutil.which", lambda name: f"/synthetic/{name}")
    calls: list[list[str]] = []

    def runner(command: list[str], **kwargs: Any) -> Any:
        calls.append(command)
        assert kwargs["timeout"] == 5 and kwargs["check"] is True
        name = Path(command[0]).name
        output = " V....D h264_nvenc synthetic\n" if "-encoders" in command else f"{name} version synthetic\n"
        return SimpleNamespace(stdout=output, stderr="")

    assert preflight(run=runner)["ffprobe_version"] == "ffprobe version synthetic"
    assert len(calls) == 3
    def no_encoder(command: list[str], **kwargs: Any) -> Any:
        return SimpleNamespace(stdout=" V..... libx264 synthetic\n", stderr="") if "-encoders" in command else runner(command, **kwargs)

    with pytest.raises(NeuroPilotError, match="h264_nvenc"):
        preflight(run=no_encoder)
    monkeypatch.setattr("neuropilot_local.recorder.shutil.which", lambda name: None)
    with pytest.raises(NeuroPilotError, match="não encontrado"):
        preflight(run=runner)


@pytest.mark.parametrize("problem", [FileNotFoundError("missing tool"), timeout(), subprocess.CalledProcessError(1, "tool")])
def test_preflight_tool_failure_is_controlled(monkeypatch: pytest.MonkeyPatch, problem: Exception) -> None:
    monkeypatch.setattr("neuropilot_local.recorder.shutil.which", lambda name: "/synthetic/" + name)

    def runner(*args: Any, **kwargs: Any) -> None:
        raise problem

    with pytest.raises(NeuroPilotError):
        preflight(run=runner)


def test_successful_recording_and_backward_compatible_catalog(config: Configuration, fake_environment: Any) -> None:
    process = FakeProcess()
    manager = SessionManager(config, recorder=make_recorder(process))
    old = manager.storage.create(config)
    result = manager.record()
    assert result["schema_version"] == 2 and result["state"] == "completed"
    assert result["recording"]["stop_reason"] == "duration"
    assert result["recording"]["inspection"]["decode_checked"] is False
    assert result["versions"]["ffmpeg"] == "ffmpeg version synthetic"
    assert process.returncode == 0 and process.signals == [] and process.stderr.closed
    assert manager.storage.read(old["session_id"]) == old
    assert {entry["state"] for entry in manager.storage.catalog()} == {"created", "completed"}
    assert manager.storage.read(result["session_id"]) == result


@pytest.mark.parametrize("outcomes,state,reason,signals", [
    ([KeyboardInterrupt(), 255], "completed", "user", [signal.SIGINT]),
    ([timeout(), 0], "interrupted", "watchdog", [signal.SIGINT]),
    ([KeyboardInterrupt(), timeout(), 0], "interrupted", "user", [signal.SIGINT, signal.SIGTERM]),
    ([KeyboardInterrupt(), timeout(), timeout(), -9], "interrupted", "user", [signal.SIGINT, signal.SIGTERM, signal.SIGKILL]),
    ([7], "failed", "error", []),
])
def test_lifecycle_stop_and_exit_failures(config: Configuration, fake_environment: Any, outcomes: list[Any],
                                        state: str, reason: str, signals: list[int]) -> None:
    process = FakeProcess(outcomes)
    result = SessionManager(config, recorder=make_recorder(process)).record()
    assert result["state"] == state
    assert result["recording"]["stop_reason"] == reason
    assert process.signals == signals and process.stderr.closed
    assert process.returncode is not None
    if state != "completed":
        assert result["recording"]["error"] and result["recording"]["inspection"] is None


def test_stop_is_idempotent_and_wait_budget_bounded() -> None:
    process = FakeProcess([timeout(), timeout(), -9])
    recorder = VideoRecorder(process_factory=lambda *args, **kwargs: process)
    recorder.start(["synthetic"])
    first = recorder.stop()
    assert recorder.stop() is first
    assert first.forced and sum(process.timeouts) == 9.5
    assert process.signals == [signal.SIGINT, signal.SIGTERM, signal.SIGKILL]
    recorder.close()


def test_unconfirmed_kill_not_retried(config: Configuration, fake_environment: Any) -> None:
    process = FakeProcess([KeyboardInterrupt(), timeout(), timeout(), timeout()])
    result = SessionManager(config, recorder=make_recorder(process)).record()
    assert result["state"] == "interrupted" and result["recording"]["forced"]
    assert process.signals == [signal.SIGINT, signal.SIGTERM, signal.SIGKILL]
    assert len(process.timeouts) == 4
    assert "SIGKILL" in result["recording"]["error"]
    with pytest.raises(NeuroPilotError, match="Encerramento anterior não confirmado"):
        SessionManager(config).record()


def test_failed_spawn_still_persists_failed_record(config: Configuration, fake_environment: Any) -> None:
    def factory(*args: Any, **kwargs: Any) -> Any:
        raise OSError("synthetic spawn failure")

    manager = SessionManager(config, recorder=VideoRecorder(process_factory=factory))
    result = manager.record()
    assert result["state"] == "failed"
    assert "synthetic spawn failure" in result["recording"]["error"]
    assert manager.storage.read(result["session_id"]) == result


def test_manifest_write_failure_stops_child(config: Configuration, fake_environment: Any,
                                          monkeypatch: pytest.MonkeyPatch) -> None:
    process = FakeProcess()
    manager = SessionManager(config, recorder=make_recorder(process))
    original = manager.storage.write_manifest

    def writer(data: dict[str, Any]) -> None:
        if data["state"] == "recording":
            raise OSError("synthetic state write failure")
        original(data)

    monkeypatch.setattr(manager.storage, "write_manifest", writer)
    result = manager.record()
    assert result["state"] == "failed" and process.returncode == 0
    assert process.signals == [signal.SIGINT]


def test_final_write_failure_never_leaves_child(config: Configuration, fake_environment: Any,
                                               monkeypatch: pytest.MonkeyPatch) -> None:
    process = FakeProcess()
    manager = SessionManager(config, recorder=make_recorder(process))
    original = manager.storage.write_manifest

    def writer(data: dict[str, Any]) -> None:
        if data["state"] == "completed":
            raise OSError("synthetic final write failure")
        original(data)

    monkeypatch.setattr(manager.storage, "write_manifest", writer)
    with pytest.raises(OSError, match="final write"):
        manager.record()
    assert process.returncode == 0 and process.stderr.closed
    assert manager.storage.catalog()[0]["state"] == "stopping"


def test_recording_lock_prevents_second_recorder(config: Configuration, fake_environment: Any) -> None:
    manager = SessionManager(config)
    with recording_lock(config.sessions_root):
        with pytest.raises(NeuroPilotError, match="Já existe"):
            manager.record()
    assert manager.storage.catalog() == []
    with recording_lock(config.sessions_root):
        pass


def test_previous_active_session_requires_explicit_recovery(config: Configuration, fake_environment: Any) -> None:
    manager = SessionManager(config)
    active = manager.storage.create(config, recording=True)
    active["state"] = "recording"
    active["recording"]["started_at"] = active["created_at"]
    manager.storage.write_manifest(active)
    with pytest.raises(NeuroPilotError, match="recuperação"):
        manager.record()
    assert manager.storage.read(active["session_id"]) == active


def test_diagnostic_tail_is_bounded() -> None:
    process = FakeProcess(diagnostic=b"x" * (LOG_LIMIT + 4096) + b"tail")
    recorder = VideoRecorder(process_factory=lambda *args, **kwargs: process)
    recorder.start(["synthetic"])
    process.wait(1)
    recorder.stop()
    output = recorder.diagnostic()
    assert len(output) == LOG_LIMIT and output.endswith("tail")
    recorder.close()


def probe_payload() -> dict[str, Any]:
    return {"streams": [{"codec_type": "video", "codec_name": "h264", "width": 1920, "height": 1080}],
            "format": {"duration": "30.0"}}


@pytest.mark.parametrize("problem", ["none", "codec", "dimensions", "duration", "audio_only", "stderr", "malformed", "timeout", "stream_shape", "root_shape"])
def test_basic_inspection(config: Configuration, tmp_path: Path, problem: str) -> None:
    path = tmp_path / "synthetic.mkv"
    path.write_bytes(b"synthetic")
    payload = probe_payload()
    if problem == "codec":
        payload["streams"][0]["codec_name"] = "vp9"
    elif problem == "dimensions":
        payload["streams"][0]["width"] = 1280
    elif problem == "duration":
        payload["format"]["duration"] = "nan"
    elif problem == "audio_only":
        payload["streams"][0]["codec_type"] = "audio"
    elif problem == "stream_shape":
        payload["streams"] = ["invalid stream"]

    def runner(command: list[str], **kwargs: Any) -> Any:
        assert "file" in command and kwargs["timeout"] == 10
        if problem == "timeout":
            raise timeout()
        return SimpleNamespace(stdout="{" if problem == "malformed" else "[]" if problem == "root_shape" else json.dumps(payload),
                               stderr="synthetic error" if problem == "stderr" else "")

    if problem == "none":
        assert inspect_video(path, "/synthetic/ffprobe", config, run=runner)["decode_checked"] is False
    else:
        with pytest.raises(NeuroPilotError):
            inspect_video(path, "/synthetic/ffprobe", config, run=runner)


def test_inspection_failure_marks_session_failed(config: Configuration, fake_environment: Any,
                                                monkeypatch: pytest.MonkeyPatch) -> None:
    def inspector(*args: Any) -> None:
        raise NeuroPilotError("synthetic truncated video")

    monkeypatch.setattr("neuropilot_local.session.inspect_video", inspector)
    process = FakeProcess()
    result = SessionManager(config, recorder=make_recorder(process)).record()
    assert result["state"] == "failed" and process.returncode == 0
    assert "truncated" in result["recording"]["error"]


@pytest.mark.parametrize("change", ["forced", "inspection", "returncode", "elapsed", "missing_end"])
def test_completed_manifest_rejects_false_success(config: Configuration, fake_environment: Any, change: str) -> None:
    result = SessionManager(config, recorder=make_recorder(FakeProcess())).record()
    record = result["recording"]
    if change == "forced":
        record["forced"] = True
    elif change == "inspection":
        record["inspection"] = None
    elif change == "returncode":
        record["returncode"] = 1
    elif change == "elapsed":
        record["elapsed_seconds"] = float("inf")
    else:
        record["ended_at"] = None
    with pytest.raises(ValidationError):
        validate_manifest(result)


def test_schema_migration_and_invalid_transition_rejected(config: Configuration) -> None:
    storage = SessionStorage(config.sessions_root)
    v1 = storage.create(config)
    converted = new_manifest(config, recording=True)
    converted["session_id"] = v1["session_id"]
    with pytest.raises(ValidationError, match="migração"):
        storage.write_manifest(converted)
    v2 = storage.create(config, recording=True)
    invalid = deepcopy(v2)
    invalid.update(state="stopping")
    invalid["recording"]["started_at"] = invalid["created_at"]
    with pytest.raises(ValidationError, match="transição"):
        storage.write_manifest(invalid)
    assert storage.read(v2["session_id"]) == v2


def test_cli_requires_capture_confirmation(tmp_path: Path) -> None:
    with pytest.raises(SystemExit) as caught:
        main(["record", "--config", str(tmp_path / "unused.json")])
    assert caught.value.code == 2


@pytest.mark.parametrize("state,code", [("completed", 0), ("failed", 1)])
def test_cli_record_duration_and_exit_code(config_data: dict[str, Any], tmp_path: Path,
                                          monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
                                          state: str, code: int) -> None:
    path = tmp_path / "config.json"
    path.write_text(json.dumps(config_data))

    def record(manager: SessionManager) -> dict[str, Any]:
        assert manager.config.to_dict()["video"]["duration_seconds"] == 30
        return {"state": state, "session_id": "synthetic-id"}

    monkeypatch.setattr(SessionManager, "record", record)
    assert main(["record", "--config", str(path), "--duration", "30", "--confirm-capture"]) == code
    assert json.loads(capsys.readouterr().out)["state"] == state


def test_thread_start_failure_still_stops_spawned_child(config: Configuration, fake_environment: Any,
                                                       monkeypatch: pytest.MonkeyPatch) -> None:
    def fail_start(*args: Any, **kwargs: Any) -> None:
        raise RuntimeError("synthetic thread start failure")

    monkeypatch.setattr("neuropilot_local.recorder.threading.Thread.start", fail_start)
    process = FakeProcess()
    result = SessionManager(config, recorder=make_recorder(process)).record()
    assert result["state"] == "failed" and "thread start failure" in result["recording"]["error"]
    assert process.returncode == 0 and process.signals == [signal.SIGINT] and process.stderr.closed


@pytest.mark.parametrize("failure", ["tools", "monitor"])
def test_preflight_failure_creates_no_session(config: Configuration, fake_environment: Any,
                                             monkeypatch: pytest.MonkeyPatch, failure: str) -> None:
    if failure == "tools":
        def unavailable() -> None:
            raise NeuroPilotError("synthetic missing executable")
        monkeypatch.setattr("neuropilot_local.session.preflight", unavailable)
    else:
        monkeypatch.setattr("neuropilot_local.session.monitor_geometry", lambda display: [])
    manager = SessionManager(config)
    with pytest.raises(NeuroPilotError):
        manager.record()
    assert manager.recorder.process is None and not config.sessions_root.exists()


def test_lock_symlink_is_rejected(config: Configuration, tmp_path: Path) -> None:
    config.sessions_root.mkdir()
    sentinel = tmp_path / "sentinel"
    sentinel.write_bytes(b"synthetic")
    (config.sessions_root / ".recording.lock").symlink_to(sentinel)
    with pytest.raises(ValidationError):
        with recording_lock(config.sessions_root):
            pytest.fail("symlink lock must never be acquired")
    assert sentinel.read_bytes() == b"synthetic"


def test_completed_record_is_immutable(config: Configuration, fake_environment: Any) -> None:
    manager = SessionManager(config, recorder=make_recorder(FakeProcess()))
    result = manager.record()
    changed = deepcopy(result)
    changed["recording"]["inspection"]["duration_seconds"] += 1
    with pytest.raises(ValidationError, match="imutável"):
        manager.storage.write_manifest(changed)
    assert manager.storage.read(result["session_id"]) == result


def test_non_utf8_diagnostic_stays_bounded_and_keeps_tail(config: Configuration, fake_environment: Any) -> None:
    process = FakeProcess([1], diagnostic=b"\xff" * LOG_LIMIT + b"last failure")
    result = SessionManager(config, recorder=make_recorder(process)).record()
    path = config.sessions_root / result["session_id"] / "ffmpeg.log"
    payload = path.read_bytes()
    assert len(payload) <= LOG_LIMIT and payload.decode("utf-8").endswith("last failure")


def test_sigterm_request_restores_handler_without_sending_real_signal() -> None:
    previous = signal.getsignal(signal.SIGTERM)
    with termination_requests():
        handler = signal.getsignal(signal.SIGTERM)
        assert callable(handler)
        with pytest.raises(KeyboardInterrupt):
            handler(signal.SIGTERM, None)
    assert signal.getsignal(signal.SIGTERM) == previous


def test_absent_or_empty_video_rejected_without_probe(config: Configuration, tmp_path: Path) -> None:
    path = tmp_path / "absent.mkv"
    with pytest.raises(NeuroPilotError, match="ausente ou vazio"):
        inspect_video(path, "/unused/ffprobe", config)
    path.touch()
    with pytest.raises(NeuroPilotError, match="ausente ou vazio"):
        inspect_video(path, "/unused/ffprobe", config)


# --- I2.1: regressões da auditoria docs/I2_REVIEW_FIXES.md (I2-01 a I2-06) ---

import sys  # noqa: E402
import threading  # noqa: E402
import types  # noqa: E402


@pytest.fixture(autouse=True)
def forbid_real_x11_queries(monkeypatch: pytest.MonkeyPatch) -> None:
    """The socket barrier does not cover Xlib via ctypes: block the real MSS module here."""
    module = types.ModuleType("mss")

    def forbidden(*args: Any, **kwargs: Any) -> None:
        raise AssertionError("tests must not query a real X11 display")

    module.mss = forbidden  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "mss", module)


def fail_recording_write(manager: SessionManager, monkeypatch: pytest.MonkeyPatch) -> None:
    original = manager.storage.write_manifest

    def writer(data: dict[str, Any]) -> None:
        if data["state"] == "recording":
            raise OSError("synthetic post-spawn write failure")
        original(data)

    monkeypatch.setattr(manager.storage, "write_manifest", writer)


def fail_thread_start(manager: SessionManager, monkeypatch: pytest.MonkeyPatch) -> None:
    def fail_start(*args: Any, **kwargs: Any) -> None:
        raise RuntimeError("synthetic post-spawn thread failure")

    monkeypatch.setattr("neuropilot_local.recorder.threading.Thread.start", fail_start)


@pytest.mark.parametrize("inject", [fail_recording_write, fail_thread_start], ids=["write", "thread"])
@pytest.mark.parametrize("stop_outcomes,confirmed", [
    ([timeout(), 0], True),
    ([timeout(), timeout(), timeout()], False),
], ids=["escalated", "unconfirmed_kill"])
def test_i2_01_post_spawn_failure_with_forced_stop_persists_interrupted(
        config: Configuration, fake_environment: Any, monkeypatch: pytest.MonkeyPatch,
        inject: Any, stop_outcomes: list[Any], confirmed: bool) -> None:
    process = FakeProcess(stop_outcomes)
    manager = SessionManager(config, recorder=make_recorder(process))
    inject(manager, monkeypatch)
    result = manager.record()
    assert result["state"] == "interrupted" and result["recording"]["forced"] is True
    assert result["recording"]["stop_reason"] == "error" and result["recording"]["error"]
    assert manager.storage.read(result["session_id"]) == result
    assert process.signals[:2] == [signal.SIGINT, signal.SIGTERM]
    if confirmed:
        assert result["recording"]["returncode"] == 0
    else:
        assert result["recording"]["returncode"] is None
        # Synthetic fakes stay active; the barrier must trigger before any spawn.
        with pytest.raises(NeuroPilotError, match="Encerramento anterior não confirmado"):
            SessionManager(config, recorder=make_recorder(FakeProcess())).record()


def test_i2_02_drain_waits_for_diagnostic_lock() -> None:
    process = FakeProcess(diagnostic=b"synthetic stderr chunk")
    recorder = VideoRecorder(process_factory=lambda *args, **kwargs: process)
    with recorder._lock:
        recorder.start(["synthetic"])
        assert recorder._reader is not None
        recorder._reader.join(timeout=0.2)
        assert recorder._reader.is_alive() and len(recorder._diagnostic) == 0
    recorder._reader.join(timeout=2)
    assert not recorder._reader.is_alive()
    assert recorder.diagnostic() == "synthetic stderr chunk"
    process.wait(1)
    recorder.stop()
    recorder.close()


def test_i2_02_diagnostic_snapshot_waits_for_lock() -> None:
    process = FakeProcess(diagnostic=b"synthetic snapshot")
    recorder = VideoRecorder(process_factory=lambda *args, **kwargs: process)
    recorder.start(["synthetic"])
    assert recorder._reader is not None
    recorder._reader.join(timeout=2)
    snapshots: list[str] = []
    with recorder._lock:
        reader = threading.Thread(target=lambda: snapshots.append(recorder.diagnostic()))
        reader.start()
        reader.join(timeout=0.2)
        assert reader.is_alive() and snapshots == []
    reader.join(timeout=2)
    assert snapshots == ["synthetic snapshot"]
    process.wait(1)
    recorder.stop()
    recorder.close()


@pytest.mark.parametrize("configured,active,diverges", [
    (":0", ":0", False), (":0", ":0.0", False), (":1.0", ":1", False), (":0", None, False),
    (":0", ":1", True), (":0.1", ":0", True), (":0", "localhost:10.0", True), (":0", "", True),
])
def test_i2_03_display_divergence_normalizes_screen_zero(configured: str, active: str | None,
                                                         diverges: bool) -> None:
    from neuropilot_local.recorder import display_divergence

    message = display_divergence(configured, active)
    if diverges:
        assert message is not None and configured in message and repr(active) in message
    else:
        assert message is None


def fake_mss(monkeypatch: pytest.MonkeyPatch, seen: list[str]) -> None:
    """Synthetic MSS modules: no X11 connection, no pixels."""
    exception_module = types.ModuleType("mss.exception")

    class ScreenShotError(Exception):
        pass

    exception_module.ScreenShotError = ScreenShotError  # type: ignore[attr-defined]
    module = types.ModuleType("mss")

    def connect(display: str) -> None:
        seen.append(display)
        raise ScreenShotError("synthetic XOpenDisplay failure")

    module.mss = connect  # type: ignore[attr-defined]
    module.exception = exception_module  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "mss", module)
    monkeypatch.setitem(sys.modules, "mss.exception", exception_module)


@pytest.mark.parametrize("active", [":1", ":0.0", None])
def test_i2_03_monitor_failure_names_configured_display(monkeypatch: pytest.MonkeyPatch,
                                                        active: str | None) -> None:
    from neuropilot_local.recorder import monitor_geometry

    seen: list[str] = []
    fake_mss(monkeypatch, seen)
    if active is None:
        monkeypatch.delenv("DISPLAY", raising=False)
    else:
        monkeypatch.setenv("DISPLAY", active)
    with pytest.raises(NeuroPilotError) as caught:
        monitor_geometry(":0")
    message = str(caught.value)
    assert seen == [":0"]  # Never silently retried on $DISPLAY.
    assert "':0'" in message or " :0" in message
    if active == ":1":
        assert "DISPLAY=':1'" in message
    else:
        assert "DISPLAY=" not in message


@pytest.mark.parametrize("active,warned", [(":1", True), (":99.0", False), (None, False)])
def test_i2_03_cli_warns_on_display_divergence_without_switching(
        config_data: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], active: str | None, warned: bool) -> None:
    path = tmp_path / "config.json"
    path.write_text(json.dumps(config_data))
    if active is None:
        monkeypatch.delenv("DISPLAY", raising=False)
    else:
        monkeypatch.setenv("DISPLAY", active)
    used: list[str] = []

    def record(manager: SessionManager) -> dict[str, Any]:
        used.append(manager.config.to_dict()["display"])
        return {"state": "completed", "session_id": "synthetic-id"}

    monkeypatch.setattr(SessionManager, "record", record)
    assert main(["record", "--config", str(path), "--confirm-capture"]) == 0
    stderr = capsys.readouterr().err
    assert used == [":99"]
    assert ("DISPLAY=':1'" in stderr) is warned
    if warned:
        assert stderr.index("DISPLAY=") < stderr.index("Gravação autorizada")


def test_i2_05_unconfirmed_kill_is_memorized() -> None:
    process = FakeProcess([timeout(), timeout(), timeout()])
    recorder = VideoRecorder(process_factory=lambda *args, **kwargs: process)
    recorder.start(["synthetic"])
    with pytest.raises(NeuroPilotError, match="SIGKILL") as first:
        recorder.stop()
    with pytest.raises(NeuroPilotError, match="SIGKILL") as second:
        recorder.stop()
    assert second.value is first.value
    assert process.signals == [signal.SIGINT, signal.SIGTERM, signal.SIGKILL]
    assert len(process.timeouts) == 3
    recorder.close()


@pytest.mark.parametrize("duration", ["0", "-5", "nan", "86401"])
def test_i2_06_cli_rejects_invalid_duration_before_authorization_message(
        config_data: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], duration: str) -> None:
    path = tmp_path / "config.json"
    path.write_text(json.dumps(config_data))

    def record(manager: SessionManager) -> dict[str, Any]:
        pytest.fail("invalid duration must not reach SessionManager.record")

    monkeypatch.setattr(SessionManager, "record", record)
    assert main(["record", "--config", str(path), "--duration", duration, "--confirm-capture"]) == 1
    captured = capsys.readouterr()
    assert captured.out == "" and "Gravação autorizada" not in captured.err
    assert not config_data["sessions_root"] or not Path(config_data["sessions_root"]).exists()


@pytest.mark.parametrize("outcome,code", [("interrupt", 130), ("interrupted", 1)])
def test_i2_06_cli_exit_codes_for_cancel_and_interrupted(
        config_data: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], outcome: str, code: int) -> None:
    path = tmp_path / "config.json"
    path.write_text(json.dumps(config_data))

    def record(manager: SessionManager) -> dict[str, Any]:
        if outcome == "interrupt":
            raise KeyboardInterrupt
        return {"state": "interrupted", "session_id": "synthetic-id"}

    monkeypatch.setattr(SessionManager, "record", record)
    assert main(["record", "--config", str(path), "--confirm-capture"]) == code
    captured = capsys.readouterr()
    if outcome == "interrupt":
        assert captured.out == "" and "confira o catálogo" in captured.err
    else:
        assert json.loads(captured.out)["state"] == "interrupted" and "interrupted" in captured.err


@pytest.mark.parametrize("failure", ["active_session", "final_write"])
def test_i2_06_recording_lock_released_after_exception(config: Configuration, fake_environment: Any,
                                                       monkeypatch: pytest.MonkeyPatch, failure: str) -> None:
    manager = SessionManager(config, recorder=make_recorder(FakeProcess()))
    if failure == "active_session":
        active = manager.storage.create(config, recording=True)
        active["state"] = "recording"
        active["recording"]["started_at"] = active["created_at"]
        manager.storage.write_manifest(active)
        expected: type[BaseException] = NeuroPilotError
    else:
        original = manager.storage.write_manifest

        def writer(data: dict[str, Any]) -> None:
            if data["state"] == "completed":
                raise OSError("synthetic final write failure")
            original(data)

        monkeypatch.setattr(manager.storage, "write_manifest", writer)
        expected = OSError
    with pytest.raises(expected):
        manager.record()
    with recording_lock(config.sessions_root):
        pass  # Acquirable again: the kernel lock was released by the exception path.


def test_i2_06_failed_spawn_does_not_reference_missing_video(config: Configuration,
                                                             fake_environment: Any) -> None:
    def factory(*args: Any, **kwargs: Any) -> Any:
        raise OSError("synthetic spawn failure")

    manager = SessionManager(config, recorder=VideoRecorder(process_factory=factory))
    result = manager.record()
    assert result["state"] == "failed"
    assert "video" not in result["artifacts"] and result["artifacts"]["diagnostic"] == "ffmpeg.log"
    assert not (config.sessions_root / result["session_id"] / "recording.mkv").exists()


def test_i2_06_spawned_child_keeps_video_reference(config: Configuration, fake_environment: Any,
                                                   monkeypatch: pytest.MonkeyPatch) -> None:
    process = FakeProcess()
    manager = SessionManager(config, recorder=make_recorder(process))
    fail_thread_start(manager, monkeypatch)
    result = manager.record()
    assert result["state"] == "failed" and result["artifacts"]["video"] == "recording.mkv"
