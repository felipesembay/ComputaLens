"""I4a.1: regressions for the independent audit of the Quality Analyzer (I4A-01 to I4A-08).

Synthetic only: scripted FFmpeg/FFprobe outputs, arbitrary bytes in tmp_path and sessions recorded with fake
processes. No real tool, screen, GPU, sensor, private recording or network.
"""

import ast
import hashlib
import json
import os
import resource
import subprocess
import sys
import types
from pathlib import Path
from typing import Any

import pytest

from neuropilot_local.cli import main
from neuropilot_local.config import Configuration
from neuropilot_local.errors import NeuroPilotError, ValidationError
import neuropilot_local.quality as quality
from neuropilot_local.quality import QUALITY_FILE, Expectations, QualityDeps, analyze_session, analyze_video, sha256_file
from neuropilot_local.session import recording_lock

from test_quality import (  # noqa: F401 - fixtures are registered by import.
    FULL, Tools, framemd5, metadata, packets, qdeps, record, recorder_fakes, session_config, uniform_pts,
)

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def forbid_real_tools_and_sensors(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every barrier fails loudly: PATH lookups, real subprocesses, X11 and process/host sensors."""
    def forbidden(*args: Any, **kwargs: Any) -> None:
        raise AssertionError("tests must not touch real tools, displays or sensors")

    monkeypatch.setattr("shutil.which", forbidden)
    monkeypatch.setattr("shutil.disk_usage", forbidden)
    monkeypatch.setattr("subprocess.run", forbidden)
    mss_module = types.ModuleType("mss")
    mss_exception = types.ModuleType("mss.exception")

    class _FakeScreenShotError(Exception):
        pass

    mss_module.mss = forbidden  # type: ignore[attr-defined]
    mss_exception.ScreenShotError = _FakeScreenShotError  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "mss", mss_module)
    monkeypatch.setitem(sys.modules, "mss.exception", mss_exception)
    psutil_module = types.ModuleType("psutil")
    for name in ("cpu_percent", "cpu_count", "virtual_memory", "Process"):
        setattr(psutil_module, name, forbidden)
    monkeypatch.setitem(sys.modules, "psutil", psutil_module)


@pytest.fixture
def video(tmp_path: Path) -> Path:
    path = tmp_path / "clip.mkv"
    path.write_bytes(b"synthetic container bytes " * 64)
    return path


def statuses(report: dict[str, Any]) -> dict[str, str]:
    return {name: check["status"] for name, check in report["analysis"]["checks"].items()}


def stream_metadata(**overrides: Any) -> bytes:
    data = json.loads(metadata())
    for key, value in overrides.items():
        if value is None:
            data["streams"][0].pop(key, None)
        else:
            data["streams"][0][key] = value
    return json.dumps(data).encode()


def format_metadata(**overrides: Any) -> bytes:
    data = json.loads(metadata())
    data["format"].update(overrides)
    return json.dumps(data).encode()


# ----------------------------------------------------------------------------- I4A-01 missing metadata

def test_i4a_01_metadata_tool_that_cannot_run_is_inconclusive_not_failed(video: Path) -> None:
    report = analyze_video(video, FULL, deps=qdeps(Tools(meta=OSError("exec format error"))))
    assert report["analysis"]["container"]["readable"] is None
    assert statuses(report)["integrity"] == "inconclusive"


def test_i4a_01_uninterpretable_probe_output_is_inconclusive(video: Path) -> None:
    report = analyze_video(video, FULL, deps=qdeps(Tools(meta=b"{truncated json")))
    assert report["analysis"]["container"]["readable"] is None
    assert statuses(report)["integrity"] == "inconclusive"


def test_i4a_01_missing_codec_metadata_is_inconclusive(video: Path) -> None:
    report = analyze_video(video, FULL, deps=qdeps(Tools(meta=stream_metadata(codec_name=None))))
    item = report["analysis"]["checks"]["conformance"]["items"]["codec"]
    assert item["status"] == "inconclusive" and item["observed"] is None


@pytest.mark.parametrize("height", [None, "1080", True])
def test_i4a_01_partial_resolution_metadata_is_inconclusive(video: Path, height: Any) -> None:
    report = analyze_video(video, FULL, deps=qdeps(Tools(meta=stream_metadata(height=height))))
    assert report["analysis"]["checks"]["conformance"]["items"]["resolution"]["status"] == "inconclusive"


@pytest.mark.parametrize("tools", [
    lambda: Tools(),
    lambda: Tools(probe_rc=1, meta=b""),
    lambda: Tools(meta=b"{bad"),
    lambda: Tools(meta=subprocess.TimeoutExpired("ffprobe", 1)),
])
def test_i4a_01_container_section_has_a_stable_shape(video: Path, tools: Any) -> None:
    container = analyze_video(video, FULL, deps=qdeps(tools()))["analysis"]["container"]
    assert set(container) == {"readable", "unavailable_reason", "messages", "format_name", "duration_seconds",
                              "duration_source", "start_seconds", "stream_count", "video_stream_count"}


# ----------------------------------------------------------------------------- I4A-02 completeness of generic files

def test_i4a_02_estimated_duration_cannot_prove_completeness(video: Path) -> None:
    pts = uniform_pts(60)
    tools = Tools(meta=format_metadata(format_name="mpegts", duration="1.000000"), decode=framemd5(pts, end=1000),
                  pkts=packets(pts))
    report = analyze_video(video, FULL, deps=qdeps(tools))
    completeness = report["analysis"]["checks"]["completeness"]
    assert completeness["status"] == "inconclusive"
    assert report["analysis"]["container"]["duration_source"] == "estimated"
    assert any("estimada" in reason for reason in completeness["reasons"])


@pytest.mark.parametrize("format_name", ["matroska,webm", "mov,mp4,m4a,3gp,3g2,mj2"])
def test_i4a_02_header_declared_duration_still_detects_truncation(video: Path, format_name: str) -> None:
    pts = uniform_pts(60)
    tools = Tools(meta=format_metadata(format_name=format_name), decode=framemd5(pts), pkts=packets(pts))
    report = analyze_video(video, FULL, deps=qdeps(tools))
    assert report["analysis"]["container"]["duration_source"] == "header"
    assert statuses(report)["completeness"] == "failed"


def test_i4a_02_presentation_beyond_declared_duration_is_inconclusive(video: Path) -> None:
    tools = Tools(meta=format_metadata(duration="1.000000"))
    completeness = analyze_video(video, FULL, deps=qdeps(tools))["analysis"]["checks"]["completeness"]
    assert completeness["status"] == "inconclusive"
    assert any("excede" in reason for reason in completeness["reasons"])


def test_i4a_02_container_start_offset_is_reported(video: Path) -> None:
    container = analyze_video(video, FULL, deps=qdeps(Tools(meta=format_metadata(start_time="1.433333"))))[
        "analysis"]["container"]
    assert container["start_seconds"] == 1.433333


# ----------------------------------------------------------------------------- I4A-03 limits and diagnostics

def test_i4a_03_default_runner_is_the_resource_limited_runner() -> None:
    assert QualityDeps().runner() is getattr(quality, "limited_run", None)


def test_i4a_03_every_tool_call_receives_explicit_limits(video: Path) -> None:
    tools = Tools()
    analyze_video(video, FULL, deps=qdeps(tools, memory_bytes=2 * 1024**3, output_bytes=64 * 1024**2))
    for _, kwargs in tools.calls:
        assert kwargs["timeout"] > 0
        assert kwargs["memory_bytes"] == 2 * 1024**3 and kwargs["output_bytes"] == 64 * 1024**2
        assert kwargs["stderr_bytes"] > 0


def test_i4a_03_limited_run_isolates_stdin_environment_and_output(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: dict[str, Any] = {}

    def fake_run(command: list[str], **kwargs: Any) -> subprocess.CompletedProcess:
        seen.update(kwargs)
        kwargs["stdout"].write(b"out")
        kwargs["stderr"].write(b"x" * 100)
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setenv("FFREPORT", "file=report.log")
    monkeypatch.setenv("AV_LOG_FORCE_COLOR", "1")
    monkeypatch.setattr("neuropilot_local.quality.subprocess.run", fake_run)
    result = quality.limited_run(["/synthetic/ffmpeg"], timeout=5.0, memory_bytes=1024**3, output_bytes=1024**2,
                         stderr_bytes=10)
    assert seen["stdin"] is subprocess.DEVNULL and seen["timeout"] == 5.0 and seen.get("shell") is not True
    assert "FFREPORT" not in seen["env"] and "AV_LOG_FORCE_COLOR" not in seen["env"]
    assert callable(seen["preexec_fn"]) and seen["close_fds"] is True
    assert result.stdout == b"out" and result.stderr == b"x" * 10 and result.stderr_truncated is True


def test_i4a_03_child_limits_cover_memory_output_and_core(monkeypatch: pytest.MonkeyPatch) -> None:
    applied: dict[int, tuple[int, int]] = {}
    seen: dict[str, Any] = {}

    def fake_run(command: list[str], **kwargs: Any) -> subprocess.CompletedProcess:
        seen.update(kwargs)
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr("neuropilot_local.quality.subprocess.run", fake_run)
    quality.limited_run(["/synthetic/ffmpeg"], timeout=5.0, memory_bytes=3 * 1024**3, output_bytes=7 * 1024**2,
                stderr_bytes=10)
    monkeypatch.setattr("neuropilot_local.quality.resource.setrlimit", lambda kind, value: applied.update({kind: value}))
    seen["preexec_fn"]()  # Executed here only against the patched setrlimit: the test process is never limited.
    assert applied[resource.RLIMIT_AS] == (3 * 1024**3, 3 * 1024**3)
    assert applied[resource.RLIMIT_FSIZE] == (7 * 1024**2, 7 * 1024**2)
    assert applied[resource.RLIMIT_CORE] == (0, 0)


def test_i4a_03_limited_run_preserves_partial_diagnostics_on_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_run(command: list[str], **kwargs: Any) -> subprocess.CompletedProcess:
        kwargs["stderr"].write(b"[h264 @ 0x1] partial\n")
        raise subprocess.TimeoutExpired(command, kwargs["timeout"])

    monkeypatch.setattr("neuropilot_local.quality.subprocess.run", fake_run)
    with pytest.raises(subprocess.TimeoutExpired) as caught:
        quality.limited_run(["/synthetic/ffmpeg"], timeout=1.0, memory_bytes=1024**3, output_bytes=1024**2,
                    stderr_bytes=1024)
    assert caught.value.stderr == b"[h264 @ 0x1] partial\n"


def test_i4a_03_execution_records_limits_and_phase_diagnostics(video: Path) -> None:
    tools = Tools(decode=subprocess.TimeoutExpired("ffmpeg", 1, stderr=b"[h264 @ 0x9] stalled\n"))
    report = analyze_video(video, FULL, deps=qdeps(tools))
    execution = report["execution"]
    assert {"probe_timeout_seconds", "decode_timeout_seconds", "memory_bytes", "output_bytes",
            "stderr_bytes"} <= set(execution["limits"])
    phases = {phase["phase"]: phase for phase in execution["phases"]}
    assert set(phases) == {"metadata", "packets", "decode"}
    assert phases["decode"]["status"] == "timeout" and "elapsed_seconds" in phases["decode"]
    assert phases["decode"]["partial_messages"]["sample"] == ["[h264 @ 0x?] stalled"]
    assert "stalled" not in json.dumps(report["analysis"])  # Variable diagnostics stay out of the digest.


def test_i4a_03_truncated_stderr_is_flagged(video: Path) -> None:
    class Truncating(Tools):
        def __call__(self, command: list[str], **kwargs: Any) -> subprocess.CompletedProcess:
            result = super().__call__(command, **kwargs)
            if Tools.kind(command) == "decode":
                result.stderr_truncated = True  # type: ignore[attr-defined]
            return result

    report = analyze_video(video, FULL, deps=qdeps(Truncating(decode_err=b"[h264 @ 0x1] e\n")))
    assert report["analysis"]["decode"]["messages"]["truncated"] is True


# ----------------------------------------------------------------------------- I4A-04 external tool failures

def test_i4a_04_decoder_that_cannot_run_is_inconclusive(video: Path) -> None:
    report = analyze_video(video, FULL, deps=qdeps(Tools(decode=OSError("cannot execute"))))
    assert report["analysis"]["decode"]["status"] == "tool_error"
    assert statuses(report)["integrity"] == "inconclusive"


def test_i4a_04_decoder_killed_by_signal_is_inconclusive(video: Path) -> None:
    report = analyze_video(video, FULL, deps=qdeps(Tools(decode_rc=-9, decode=b"")))
    assert report["analysis"]["decode"]["status"] == "killed"
    assert statuses(report)["integrity"] == "inconclusive"


def test_i4a_04_decoder_out_of_memory_is_inconclusive(video: Path) -> None:
    tools = Tools(decode_rc=1, decode=b"", decode_err=b"[out#0 @ 0x1] Cannot allocate memory\n")
    report = analyze_video(video, FULL, deps=qdeps(tools))
    assert report["analysis"]["decode"]["status"] == "resource_limit"
    assert statuses(report)["integrity"] == "inconclusive"


@pytest.mark.parametrize(("rc", "stderr"), [
    (127, b"/usr/bin/ffmpeg: error while loading shared libraries: libx.so: failed to map segment\n"),
    (126, b"permission denied\n"),
    (1, b"/usr/bin/ffmpeg: error while loading shared libraries: libx.so: cannot open shared object file\n"),
])
def test_i4a_04_tool_that_cannot_start_is_not_a_file_verdict(video: Path, rc: int, stderr: bytes) -> None:
    report = analyze_video(video, FULL, deps=qdeps(Tools(decode_rc=rc, decode=b"", decode_err=stderr)))
    assert report["analysis"]["decode"]["status"] in ("tool_error", "resource_limit")
    assert statuses(report)["integrity"] == "inconclusive"


def test_i4a_04_unexpected_runner_errors_never_crash_or_pass(video: Path) -> None:
    report = analyze_video(video, FULL, deps=qdeps(Tools(decode=subprocess.SubprocessError("boom"))))
    assert report["analysis"]["decode"]["status"] == "tool_error"
    assert statuses(report)["integrity"] == "inconclusive"


@pytest.mark.parametrize("stdout", [None, "ffprobe version 6.1.1-synthetic\n", 42])
def test_i4a_04_version_probe_tolerates_odd_runner_results(video: Path, stdout: Any) -> None:
    def runner(command: list[str], **kwargs: Any) -> subprocess.CompletedProcess:
        return subprocess.CompletedProcess(command, 0, stdout, b"")

    deps = QualityDeps(run=runner, which=lambda name: f"/synthetic/bin/{name}")
    with pytest.raises(NeuroPilotError):
        analyze_video(video, FULL, deps=deps)


def test_i4a_04_text_output_from_runner_is_accepted(video: Path) -> None:
    class Text(Tools):
        def __call__(self, command: list[str], **kwargs: Any) -> subprocess.CompletedProcess:
            result = super().__call__(command, **kwargs)
            return subprocess.CompletedProcess(command, result.returncode, result.stdout.decode(),
                                               result.stderr.decode())

    assert statuses(analyze_video(video, FULL, deps=qdeps(Text())))["integrity"] == "passed"


def test_i4a_04_tool_failure_on_reanalysis_preserves_valid_report(session_config: Configuration,
                                                                 recorder_fakes: None) -> None:
    result = record(session_config)
    root, sid = session_config.sessions_root, result["session_id"]
    analyze_session(root, sid, deps=qdeps(Tools()))
    target = session_config.sessions_root / sid / QUALITY_FILE
    before = target.read_bytes()
    with pytest.raises(NeuroPilotError, match="preservad"):
        analyze_session(root, sid, replace=True, deps=qdeps(Tools(decode=subprocess.TimeoutExpired("ffmpeg", 1))))
    assert target.read_bytes() == before


def test_i4a_04_tool_failure_may_replace_an_unreadable_report(session_config: Configuration,
                                                             recorder_fakes: None) -> None:
    result = record(session_config)
    target = session_config.sessions_root / result["session_id"] / QUALITY_FILE
    target.write_text("{not json")
    report = analyze_session(session_config.sessions_root, result["session_id"], replace=True,
                             deps=qdeps(Tools(decode=subprocess.TimeoutExpired("ffmpeg", 1))))
    assert statuses(report)["integrity"] == "inconclusive"
    assert json.loads(target.read_text()) == report


# ----------------------------------------------------------------------------- I4A-05 files, links, exceptions

def test_i4a_05_symlinked_lock_is_a_security_error_not_concurrency(session_config: Configuration,
                                                                   recorder_fakes: None, tmp_path: Path) -> None:
    result = record(session_config)
    lock = session_config.sessions_root / ".recording.lock"
    lock.unlink()
    lock.symlink_to(tmp_path / "elsewhere.lock")
    tools = Tools()
    with pytest.raises(ValidationError, match="link"):
        analyze_session(session_config.sessions_root, result["session_id"], deps=qdeps(tools))
    assert tools.calls == []


def test_i4a_05_busy_root_keeps_concurrency_message(session_config: Configuration, recorder_fakes: None) -> None:
    result = record(session_config)
    with recording_lock(session_config.sessions_root):
        with pytest.raises(NeuroPilotError, match="ocupada") as caught:
            analyze_session(session_config.sessions_root, result["session_id"], deps=qdeps(Tools()))
    assert not isinstance(caught.value, ValidationError)


def test_i4a_05_source_swapped_for_symlink_to_same_inode_is_detected(video: Path) -> None:
    moved = video.with_name("moved.mkv")

    def swap() -> None:
        video.rename(moved)
        video.symlink_to(moved)

    with pytest.raises(NeuroPilotError, match="origem"):
        analyze_video(video, FULL, deps=qdeps(Tools(on_decode=swap)))


def test_i4a_05_sha256_never_follows_symlinks(video: Path) -> None:
    link = video.with_name("link.mkv")
    link.symlink_to(video)
    with pytest.raises(NeuroPilotError):
        sha256_file(link)


@pytest.mark.skipif(os.geteuid() == 0, reason="root ignores file permissions")
def test_i4a_05_unreadable_source_is_a_clear_error(video: Path) -> None:
    video.chmod(0)
    try:
        with pytest.raises(NeuroPilotError, match="leitura"):
            analyze_video(video, FULL, deps=qdeps(Tools()))
    finally:
        video.chmod(0o600)


def test_i4a_05_oversized_previous_report_is_not_read(session_config: Configuration, recorder_fakes: None,
                                                      monkeypatch: pytest.MonkeyPatch) -> None:
    result = record(session_config)
    root, sid = session_config.sessions_root, result["session_id"]
    analyze_session(root, sid, deps=qdeps(Tools()))
    monkeypatch.setattr("neuropilot_local.quality.PREVIOUS_REPORT_LIMIT", 16)
    monkeypatch.setattr("neuropilot_local.quality.read_json", lambda path: pytest.fail("oversized report read"))
    report = analyze_session(root, sid, replace=True, deps=qdeps(Tools()))
    assert report["reproducibility"]["status"] == "inconclusive"


# ----------------------------------------------------------------------------- I4A-06 parameter validation

@pytest.mark.parametrize("kwargs", [
    {"width": "1920"}, {"width": True}, {"width": 0}, {"height": -1}, {"fps": 0}, {"fps": 59.94},
    {"fps": False}, {"duration_seconds": float("nan")}, {"duration_seconds": float("inf")},
    {"duration_seconds": 0}, {"duration_tolerance_seconds": float("nan")}, {"duration_tolerance_seconds": -1},
    {"codec": ""}, {"codec": 264}, {"duration_not_applicable": ""}, {"duration_not_applicable": 1},
])
def test_i4a_06_invalid_expectations_are_rejected(kwargs: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        Expectations(**kwargs)


@pytest.mark.parametrize("kwargs", [
    {"threads": 0}, {"threads": True}, {"threads": 2.0}, {"probe_timeout": 0}, {"probe_timeout": float("nan")},
    {"decode_timeout_base": -1}, {"decode_timeout_factor": -0.5}, {"decode_timeout_factor": float("inf")},
    {"chunk_bytes": 0}, {"chunk_bytes": -1}, {"memory_bytes": 1024}, {"output_bytes": 0},
    {"stderr_bytes": 0},
])
def test_i4a_06_invalid_dependencies_are_rejected(kwargs: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        QualityDeps(**kwargs)


@pytest.mark.parametrize("chunk", [0, -1])
def test_i4a_06_sha256_rejects_invalid_chunk_sizes(video: Path, chunk: int) -> None:
    with pytest.raises(ValidationError):
        sha256_file(video, chunk_bytes=chunk)


@pytest.mark.parametrize("context", [{"x": float("nan")}, {"x": object()}, ["not", "a", "dict"]])
def test_i4a_06_invalid_context_is_rejected_before_any_tool(video: Path, context: Any) -> None:
    tools = Tools()
    with pytest.raises(ValidationError):
        analyze_video(video, FULL, deps=qdeps(tools), context=context)
    assert tools.calls == []


def test_i4a_06_string_paths_are_accepted_and_empty_rejected(video: Path) -> None:
    assert statuses(analyze_video(str(video), FULL, deps=qdeps(Tools())))["integrity"] == "passed"
    with pytest.raises(ValidationError):
        analyze_video("", FULL, deps=qdeps(Tools()))


# ----------------------------------------------------------------------------- I4A-07 messages and documentation

def test_i4a_07_documentation_states_the_effective_defaults() -> None:
    deps = QualityDeps()
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    architecture = (ROOT / "docs" / "ARCHITECTURE.md").read_text(encoding="utf-8")
    for text in (readme, architecture):
        assert f"{int(deps.probe_timeout)} s" in text
        assert f"{int(deps.decode_timeout_base)} s + {int(deps.decode_timeout_factor)} × duração" in text
        assert f"{deps.memory_bytes // 1024**3} GiB" in text and f"{deps.output_bytes // 1024**2} MiB" in text
        assert "0,1 s" in text  # Completeness tolerance without a nominal rate.


@pytest.mark.parametrize("trigger", ["missing", "directory", "v1", "busy"])
def test_i4a_07_error_messages_share_one_style(trigger: str, tmp_path: Path, session_config: Configuration,
                                               recorder_fakes: None) -> None:
    from neuropilot_local.storage import SessionStorage
    with pytest.raises(NeuroPilotError) as caught:
        if trigger == "missing":
            analyze_video(tmp_path / "nope.mkv", FULL, deps=qdeps(Tools()))
        elif trigger == "directory":
            analyze_video(tmp_path, FULL, deps=qdeps(Tools()))
        elif trigger == "v1":
            created = SessionStorage(session_config.sessions_root).create(session_config)
            analyze_session(session_config.sessions_root, created["session_id"], deps=qdeps(Tools()))
        else:
            result = record(session_config)
            with recording_lock(session_config.sessions_root):
                analyze_session(session_config.sessions_root, result["session_id"], deps=qdeps(Tools()))
    message = str(caught.value)
    assert message[0].isupper() and message.endswith(".")


def test_i4a_07_cli_help_documents_analyze_exit_codes(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        main(["analyze", "--help"])
    out = capsys.readouterr().out
    assert "0" in out and "1" in out and "quality.json" in out and "veredito" in out


# ----------------------------------------------------------------------------- I4A-08 regression hygiene

def test_i4a_08_synthetic_script_never_counts_fixed_true_conditions() -> None:
    tree = ast.parse((ROOT / "scripts" / "i4a_synthetic_validation.py").read_text(encoding="utf-8"))
    fixed = [node.lineno for node in ast.walk(tree)
             if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "check"
             and len(node.args) >= 2 and isinstance(node.args[1], ast.Constant)]
    assert fixed == []
    names = {node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)}
    assert "info" in names  # Informational records are kept apart from effective checks.


def test_i4a_08_original_quality_barrier_forbids_psutil_access() -> None:
    import test_quality
    tree = ast.parse(Path(test_quality.__file__).read_text(encoding="utf-8"))
    fixture = next(node for node in ast.walk(tree)
                   if isinstance(node, ast.FunctionDef) and node.name == "forbid_real_tools_and_sensors")
    source = ast.unparse(fixture)
    assert "cpu_percent" in source and "virtual_memory" in source and "Process" in source


def test_i4a_08_hashes_are_independent_of_chunk_size(video: Path) -> None:
    expected = hashlib.sha256(video.read_bytes()).hexdigest()
    assert {sha256_file(video, chunk_bytes=size) for size in (1, 7, 4096)} == {expected}


# ----------------------------------------------------------------------------- I4a.1 residual regressions

class _PacketTools(Tools):
    """Subclass with independent returncode for the packets probe (without altering Tools)."""

    def __init__(self, *, packets_rc: int = 0, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self.packets_rc = packets_rc

    def __call__(self, command: list[str], **kwargs: Any) -> subprocess.CompletedProcess:
        if Tools.kind(command) == "packets":
            self.calls.append((list(command), kwargs))
            if isinstance(self.pkts, BaseException):
                raise self.pkts
            return subprocess.CompletedProcess(command, self.packets_rc, self.pkts, self.packets_err)
        return super().__call__(command, **kwargs)


def test_i4a_02_residual_late_first_pts_fails_completeness(video: Path) -> None:
    # Container declares 10 s, but presented frames cover only [5.0 s .. 10.0 s].
    pts = [5000 + value for value in uniform_pts(300)]
    tools = Tools(meta=format_metadata(duration="10.000000"), decode=framemd5(pts, end=10000), pkts=packets(pts))
    completeness = analyze_video(video, FULL, deps=qdeps(tools))["analysis"]["checks"]["completeness"]
    assert completeness["status"] == "failed"
    assert completeness["shortfall_seconds"] == pytest.approx(5.0, abs=0.02)


def test_i4a_02_residual_nonzero_pts_offset_covering_full_duration_passes_with_note(video: Path) -> None:
    # Container declares 2 s, frames cover [100.0 s .. 102.0 s] (full 2 s with non-zero PTS offset).
    pts = [100000 + value for value in uniform_pts(120)]
    tools = Tools(meta=format_metadata(duration="2.000000"), decode=framemd5(pts, end=102000), pkts=packets(pts))
    completeness = analyze_video(video, FULL, deps=qdeps(tools))["analysis"]["checks"]["completeness"]
    assert completeness["status"] == "passed"
    assert completeness["shortfall_seconds"] == pytest.approx(0.0, abs=0.02)
    assert any("primeiro PTS" in note for note in completeness["notes"])


def test_i4a_03_residual_absurd_container_duration_capped_by_decode_timeout_max(video: Path) -> None:
    tools = Tools(meta=format_metadata(duration="999999999.0"))
    report = analyze_video(video, Expectations(), deps=qdeps(tools))
    decode_kwargs = next(kwargs for command, kwargs in tools.calls if Tools.kind(command) == "decode")
    assert decode_kwargs["timeout"] == QualityDeps().decode_timeout_max
    assert decode_kwargs["timeout"] <= 3600.0
    assert report["execution"]["limits"]["decode_timeout_max_seconds"] == QualityDeps().decode_timeout_max


def test_i4a_03_residual_huge_factor_still_capped_by_decode_timeout_max(video: Path) -> None:
    tools = Tools(meta=format_metadata(duration="600.0"))
    deps = qdeps(tools, decode_timeout_base=60.0, decode_timeout_factor=100.0, decode_timeout_max=300.0)
    analyze_video(video, Expectations(), deps=deps)
    decode_kwargs = next(kwargs for command, kwargs in tools.calls if Tools.kind(command) == "decode")
    assert decode_kwargs["timeout"] == 300.0


@pytest.mark.parametrize("kwargs", [
    {"decode_timeout_max": 0},
    {"decode_timeout_max": -10},
    {"decode_timeout_max": float("nan")},
    {"decode_timeout_max": float("inf")},
    {"decode_timeout_base": 200.0, "decode_timeout_max": 100.0},
])
def test_i4a_03_residual_invalid_decode_timeout_max_rejected(kwargs: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        QualityDeps(**kwargs)


def test_i4a_03_residual_limited_run_skips_killed_stdout_and_caps_stdout(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_killed(command: list[str], **kwargs: Any) -> subprocess.CompletedProcess:
        kwargs["stdout"].write(b"a" * 2048)
        kwargs["stderr"].write(b"sigxfsz")
        return subprocess.CompletedProcess(command, -25)

    monkeypatch.setattr("neuropilot_local.quality.subprocess.run", fake_killed)
    result = quality.limited_run(["/synthetic/ffmpeg"], timeout=5.0, memory_bytes=1024**3, output_bytes=1024,
                                 stderr_bytes=1024)
    assert result.returncode == -25
    assert result.stdout == b""
    assert result.stderr == b"sigxfsz"

    def fake_oversized(command: list[str], **kwargs: Any) -> subprocess.CompletedProcess:
        kwargs["stdout"].write(b"b" * 2048)
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr("neuropilot_local.quality.subprocess.run", fake_oversized)
    capped = quality.limited_run(["/synthetic/ffmpeg"], timeout=5.0, memory_bytes=1024**3, output_bytes=1024,
                                 stderr_bytes=1024)
    assert len(capped.stdout) == 1024


def test_i4a_04_residual_packet_probe_silent_error_fails_integrity(video: Path) -> None:
    tools = _PacketTools(packets_rc=1, pkts=b"", packets_err=b"")
    report = analyze_video(video, FULL, deps=qdeps(tools))
    assert report["analysis"]["packets"]["available"] is False
    assert statuses(report)["integrity"] == "failed"


def test_i4a_04_residual_packet_probe_error_with_stderr_fails_integrity(video: Path) -> None:
    tools = _PacketTools(packets_rc=1, pkts=b"", packets_err=b"[matroska @ 0x1] corrupt packet\n")
    report = analyze_video(video, FULL, deps=qdeps(tools))
    assert statuses(report)["integrity"] == "failed"
    assert any("pacotes" in reason for reason in report["analysis"]["checks"]["integrity"]["reasons"])


@pytest.mark.parametrize("pkts_case", [
    subprocess.TimeoutExpired("ffprobe", 1),
    OSError("exec error"),
    b"{bad json",
])
def test_i4a_04_residual_packet_tool_failure_is_inconclusive_not_passed(video: Path, pkts_case: Any) -> None:
    tools = _PacketTools(pkts=pkts_case)
    report = analyze_video(video, FULL, deps=qdeps(tools))
    assert report["analysis"]["packets"]["available"] is False
    assert statuses(report)["integrity"] == "inconclusive"


def test_i4a_04_residual_packet_tool_failure_preserves_valid_previous_report(
        session_config: Configuration, recorder_fakes: None) -> None:
    result = record(session_config)
    root, sid = session_config.sessions_root, result["session_id"]
    analyze_session(root, sid, deps=qdeps(Tools()))
    target = session_config.sessions_root / sid / QUALITY_FILE
    before = target.read_bytes()
    with pytest.raises(NeuroPilotError, match="preservad"):
        analyze_session(root, sid, replace=True, deps=qdeps(_PacketTools(pkts=subprocess.TimeoutExpired("ffprobe", 1))))
    assert target.read_bytes() == before


def test_i4a_04_residual_no_video_stream_skips_packet_probe(video: Path) -> None:
    tools = Tools(meta=metadata(video=False))
    report = analyze_video(video, FULL, deps=qdeps(tools))
    assert "packets" not in tools.kinds()
    assert statuses(report)["integrity"] == "failed"


def test_i4a_05_residual_concurrent_source_deletion_raises_neuropilot_error(video: Path) -> None:
    tools = Tools(on_decode=lambda: video.unlink())
    with pytest.raises(NeuroPilotError, match="origem"):
        analyze_video(video, FULL, deps=qdeps(tools))


def test_i4a_05_residual_target_swapped_to_symlink_during_analysis_is_refused(
        session_config: Configuration, recorder_fakes: None, tmp_path: Path) -> None:
    result = record(session_config)
    root, sid = session_config.sessions_root, result["session_id"]
    target = session_config.sessions_root / sid / QUALITY_FILE
    outside = tmp_path / "outside.json"
    outside.write_text('{"keep": true}')

    def swap_target() -> None:
        target.symlink_to(outside)

    with pytest.raises(ValidationError, match="link"):
        analyze_session(root, sid, replace=True, deps=qdeps(Tools(on_decode=swap_target)))
    assert outside.read_text() == '{"keep": true}'


def test_i4a_05_residual_non_regular_existing_target_refused_with_replace(
        session_config: Configuration, recorder_fakes: None) -> None:
    result = record(session_config)
    root, sid = session_config.sessions_root, result["session_id"]
    (session_config.sessions_root / sid / QUALITY_FILE).mkdir()
    with pytest.raises(NeuroPilotError, match="regular"):
        analyze_session(root, sid, replace=True, deps=qdeps(Tools()))


def test_i4a_06_residual_normalize_messages_hides_relative_dotdot_absolute_path(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    sub = tmp_path / "sub"
    sub.mkdir()
    clip = tmp_path / "clip.mkv"
    clip.write_bytes(b"data")
    monkeypatch.chdir(sub)
    rel = Path("../clip.mkv")
    source_passed = str(rel.absolute())  # Contains '/sub/../clip.mkv', distinct from os.path.abspath.
    stderr = f"{source_passed}: Invalid data\nfile:{source_passed}: err\n".encode()
    normalized = quality.normalize_messages(stderr, rel)
    dumped = json.dumps(normalized)
    assert str(tmp_path) not in dumped
    assert "clip.mkv: Invalid data" in normalized["sample"]


def test_i4a_06_residual_compare_previous_different_expectations_or_context_is_inconclusive(video: Path) -> None:
    first = analyze_video(video, FULL, deps=qdeps(Tools()), context={"run": 1})
    diff_exp = analyze_video(video, Expectations(codec="hevc", width=1920, height=1080, fps=60, duration_seconds=2.0),
                             deps=qdeps(Tools()), context={"run": 1})
    res_exp = quality.compare_previous(diff_exp, first)
    assert res_exp["status"] == "inconclusive" and res_exp["source_changed"] is False
    diff_ctx = analyze_video(video, FULL, deps=qdeps(Tools()), context={"run": 2})
    res_ctx = quality.compare_previous(diff_ctx, first)
    assert res_ctx["status"] == "inconclusive" and res_ctx["source_changed"] is False


def test_i4a_07_residual_cli_analyze_keyboard_interrupt_has_analyze_message(
        session_config: Configuration, recorder_fakes: None, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    result = record(session_config)

    def interrupt(*args: Any, **kwargs: Any) -> Any:
        raise KeyboardInterrupt()

    monkeypatch.setattr("neuropilot_local.cli.analyze_session", interrupt)
    code = main(["analyze", "--root", str(session_config.sessions_root), result["session_id"]])
    err = capsys.readouterr().err.lower()
    assert code == 130
    assert "análise" in err and "captura" not in err and "created" not in err


def test_i4a_07_residual_requirements_doc_consistent_with_i4a_status() -> None:
    text = (ROOT / "docs" / "REQUIREMENTS.md").read_text(encoding="utf-8")
    assert "I4 permanece não autorizado" not in text
    assert "I4 (próximo incremento previsto) e seguintes permanecem não autorizados" not in text


def test_i4a_08_residual_active_session_and_missing_video_artifact_refused(
        session_config: Configuration, recorder_fakes: None) -> None:
    from neuropilot_local.storage import SessionStorage
    storage = SessionStorage(session_config.sessions_root)
    active = storage.create(session_config, recording=True, schema_version=3)
    with pytest.raises(NeuroPilotError, match="encerrada"):
        analyze_session(session_config.sessions_root, active["session_id"], deps=qdeps(Tools()))
    # Mark session failed without video artifact.
    active["state"] = "failed"
    active["recording"]["ended_at"] = "2026-12-10T10:00:00Z"
    active["recording"]["stop_reason"] = "error"
    active["recording"]["error"] = "spawn failed"
    storage.write_manifest(active)
    with pytest.raises(NeuroPilotError, match="sem artefato de vídeo"):
        analyze_session(session_config.sessions_root, active["session_id"], deps=qdeps(Tools()))


@pytest.mark.parametrize("bad_runner", [
    lambda cmd, **k: subprocess.CompletedProcess(cmd, 1, b"ffprobe version 6.1.1\n", b""),
    lambda cmd, **k: (_ for _ in ()).throw(subprocess.TimeoutExpired(cmd, 10)),
    lambda cmd, **k: subprocess.CompletedProcess(cmd, 0, b"unexpected header\n", b""),
])
def test_i4a_08_residual_discover_tools_rejects_bad_version_or_timeout(bad_runner: Any) -> None:
    deps = QualityDeps(run=bad_runner, which=lambda name: f"/synthetic/bin/{name}")
    with pytest.raises(NeuroPilotError):
        quality.discover_tools(deps)


def test_i4a_08_residual_cli_analyze_error_paths(
        session_config: Configuration, recorder_fakes: None, monkeypatch: pytest.MonkeyPatch) -> None:
    from neuropilot_local.storage import SessionStorage
    monkeypatch.setattr("neuropilot_local.cli.QualityDeps", lambda: qdeps(Tools()))
    root = str(session_config.sessions_root)
    assert main(["analyze", "--root", "", "00000000-0000-4000-8000-000000000000"]) == 1
    assert main(["analyze", "--root", root, "00000000-0000-4000-8000-000000000000"]) == 1
    v1 = SessionStorage(session_config.sessions_root).create(session_config)
    assert main(["analyze", "--root", root, v1["session_id"]]) == 1
    rec = record(session_config)
    with recording_lock(session_config.sessions_root):
        assert main(["analyze", "--root", root, rec["session_id"]]) == 1


def test_i4a_08_residual_barriers_block_mss_exception_and_disk_usage() -> None:
    import shutil
    from mss.exception import ScreenShotError
    assert issubclass(ScreenShotError, Exception)
    with pytest.raises(AssertionError):
        shutil.disk_usage("/")
    import test_quality
    tree = ast.parse(Path(test_quality.__file__).read_text(encoding="utf-8"))
    fixture = next(node for node in ast.walk(tree)
                   if isinstance(node, ast.FunctionDef) and node.name == "forbid_real_tools_and_sensors")
    source = ast.unparse(fixture)
    assert "mss.exception" in source and "disk_usage" in source
