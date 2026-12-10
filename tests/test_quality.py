"""I4a: offline technical integrity analysis of video files (Quality Analyzer).

Synthetic only: FFmpeg/FFprobe outputs are scripted text, the "videos" are arbitrary bytes in tmp_path and
completed sessions come from the recorder with fake processes. No real tool, screen, GPU, sensor or network.
"""

import hashlib
import json
import os
import subprocess
import sys
import types
from fractions import Fraction
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Callable

import pytest

from neuropilot_local.cli import main
from neuropilot_local.config import Configuration, validate_config
from neuropilot_local.errors import NeuroPilotError
from neuropilot_local.quality import (
    QUALITY_FILE, Expectations, QualityDeps, analysis_digest, analyze_session, analyze_video, compare_previous,
    describe, normalize_messages, parse_framemd5, parse_packets, percentile, sha256_file,
)
from neuropilot_local.recorder import VideoRecorder
from neuropilot_local.resources import MonitoringDeps
from neuropilot_local.session import SessionManager, recording_lock
from neuropilot_local.storage import SessionStorage

GIB = 1024**3


@pytest.fixture(autouse=True)
def forbid_real_tools_and_sensors(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every tool call must go through an injected runner; PATH, X11 and sensors are never touched."""
    monkeypatch.setattr("shutil.which", lambda name: pytest.fail(f"unexpected PATH lookup: {name}"))
    monkeypatch.setattr("shutil.disk_usage", lambda path: (_ for _ in ()).throw(AssertionError("unexpected disk_usage")))
    monkeypatch.setattr("subprocess.run", lambda *a, **k: pytest.fail("unexpected real subprocess.run"))
    mss_module = types.ModuleType("mss")
    mss_exception = types.ModuleType("mss.exception")

    class _FakeScreenShotError(Exception):
        pass

    def forbidden_x11(*args: Any, **kwargs: Any) -> None:
        raise AssertionError("tests must not query a real X11 display")

    mss_module.mss = forbidden_x11  # type: ignore[attr-defined]
    mss_exception.ScreenShotError = _FakeScreenShotError  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "mss", mss_module)
    monkeypatch.setitem(sys.modules, "mss.exception", mss_exception)
    psutil_module = types.ModuleType("psutil")
    def forbidden_sensor(*args: Any, **kwargs: Any) -> None:
        raise AssertionError("tests must not read real process/host sensors")

    for name in ("cpu_percent", "cpu_count", "virtual_memory", "Process"):
        setattr(psutil_module, name, forbidden_sensor)  # Any sensor access fails loudly (I4A-08).
    monkeypatch.setitem(sys.modules, "psutil", psutil_module)


# ----------------------------------------------------------------------------- scripted tool outputs

def uniform_pts(count: int, fps: int = 60) -> list[int]:
    return [round(Fraction(1000 * index, fps)) for index in range(count)]


def framemd5(pts: list[int], *, end: int | None = None, hashes: list[str] | None = None, tb: str = "1/1000") -> bytes:
    header = ("#format: frame checksums\n#version: 2\n#hash: MD5\n#software: Lavf-synthetic\n"
              f"#tb 0: {tb}\n#media_type 0: video\n#codec_id 0: rawvideo\n#dimensions 0: 1920x1080\n"
              "#sar 0: 1/1\n#stream#, dts,        pts, duration,     size, hash\n")
    lines = []
    for index, value in enumerate(pts):
        following = pts[index + 1] if index + 1 < len(pts) else (end if end is not None else value + 17)
        digest = hashes[index] if hashes is not None else hashlib.md5(str(index).encode()).hexdigest()
        lines.append(f"0, {value:10d}, {value:10d}, {following - value:8d},  6220800, {digest}\n")
    return (header + "".join(lines)).encode()


def metadata(*, codec: str = "h264", width: int = 1920, height: int = 1080, duration: str | None = "2.000000",
             rate: str = "60/1", video: bool = True) -> bytes:
    streams = []
    if video:
        streams.append({"index": 0, "codec_type": "video", "codec_name": codec, "width": width, "height": height,
                        "pix_fmt": "yuv420p", "time_base": "1/1000", "r_frame_rate": rate, "avg_frame_rate": rate})
    else:
        streams.append({"index": 0, "codec_type": "audio", "codec_name": "aac"})
    fmt: dict[str, Any] = {"format_name": "matroska,webm", "nb_streams": 1}
    if duration is not None:
        fmt["duration"] = duration
    return json.dumps({"streams": streams, "format": fmt}).encode()


def packets(pts: list[int], *, dts_missing: bool = True) -> bytes:
    items = []
    for index, value in enumerate(pts):
        item: dict[str, Any] = {"pts": value, "duration": 16, "size": "1000", "flags": "K__" if index == 0 else "___"}
        if not dts_missing:
            item["dts"] = value
        items.append(item)
    return json.dumps({"packets": items}).encode()


class Tools:
    """Scripted FFmpeg/FFprobe: dispatch on the documented command contract, record every call."""

    def __init__(self, *, meta: Any = None, pkts: Any = None, decode: Any = None, decode_err: bytes = b"",
                 decode_rc: int = 0, probe_rc: int = 0, probe_err: bytes = b"", packets_err: bytes = b"",
                 on_decode: Callable[[], None] | None = None) -> None:
        pts = uniform_pts(120)
        self.meta = metadata() if meta is None else meta
        self.pkts = packets(pts) if pkts is None else pkts
        self.decode = framemd5(pts, end=2000) if decode is None else decode
        self.decode_err, self.decode_rc = decode_err, decode_rc
        self.probe_rc, self.probe_err, self.packets_err = probe_rc, probe_err, packets_err
        self.on_decode = on_decode
        self.calls: list[tuple[list[str], dict[str, Any]]] = []

    def kinds(self) -> list[str]:
        return [self.kind(command) for command, _ in self.calls]

    @staticmethod
    def kind(command: list[str]) -> str:
        if command[1:] == ["-version"]:
            return "version"
        if "-show_format" in command:
            return "metadata"
        if "packet=pts,dts,duration,size,flags" in command:
            return "packets"
        if "framemd5" in command:
            return "decode"
        return "unknown"

    def __call__(self, command: list[str], **kwargs: Any) -> subprocess.CompletedProcess:
        self.calls.append((list(command), kwargs))
        kind = self.kind(command)
        name = Path(command[0]).name
        if kind == "version":
            return subprocess.CompletedProcess(command, 0, f"{name} version 6.1.1-synthetic\n".encode(), b"")
        outputs = {"metadata": (self.probe_rc, self.meta, self.probe_err),
                   "packets": (self.probe_rc, self.pkts, self.packets_err),
                   "decode": (self.decode_rc, self.decode, self.decode_err)}
        rc, out, err = outputs[kind]
        if isinstance(out, BaseException):
            raise out
        if kind == "decode" and self.on_decode is not None:
            self.on_decode()
        return subprocess.CompletedProcess(command, rc, out, err)


def qdeps(tools: Tools, **kwargs: Any) -> QualityDeps:
    return QualityDeps(run=tools, which=lambda name: f"/synthetic/bin/{name}", **kwargs)


FULL = Expectations(codec="h264", width=1920, height=1080, fps=60, duration_seconds=2.0)


@pytest.fixture
def video(tmp_path: Path) -> Path:
    path = tmp_path / "clip.mkv"
    path.write_bytes(b"synthetic container bytes " * 64)
    return path


# ----------------------------------------------------------------------------- pure functions

def test_percentile_uses_documented_linear_interpolation() -> None:
    values = [Fraction(v) for v in (1, 2, 3, 4)]
    assert percentile(values, Fraction(1, 2)) == Fraction(5, 2)
    assert percentile(values, Fraction(0)) == 1 and percentile(values, Fraction(1)) == 4
    assert percentile(values, Fraction(95, 100)) == Fraction(1, 1) * Fraction(385, 100)
    assert percentile([Fraction(7)], Fraction(99, 100)) == 7


def test_describe_reports_null_for_empty_samples_never_zero() -> None:
    assert describe([]) is None
    stats = describe([Fraction(10), Fraction(20), Fraction(30), Fraction(40)])
    assert stats == {"n": 4, "min": 10.0, "p5": 11.5, "p50": 25.0, "p95": 38.5, "p99": 39.7, "max": 40.0,
                     "mean": 25.0, "stdev": 11.18034}


def test_parse_framemd5_reads_time_base_and_presentation_frames() -> None:
    tb, frames = parse_framemd5(framemd5([0, 17, 33], end=50).decode())
    assert tb == Fraction(1, 1000)
    assert [(f.pts, f.duration) for f in frames] == [(0, 17), (17, 16), (33, 17)]
    assert frames[0].digest == hashlib.md5(b"0").hexdigest()


@pytest.mark.parametrize("text", [
    "#tb 0: 1/1000\n0, 1, 2\n",                       # Truncated line.
    "#tb 0: 1/1000\n0, a, b, c, d, e\n",              # Non-integer timestamps.
    "0, 0, 0, 16, 10, abc\n",                         # Frames without a time base.
    "#tb 0: 0/1000\n0, 0, 0, 16, 10, abc\n",          # Invalid time base.
])
def test_parse_framemd5_rejects_unparseable_output(text: str) -> None:
    with pytest.raises(ValueError):
        parse_framemd5(text)


def test_parse_packets_keeps_missing_dts_as_none() -> None:
    parsed = parse_packets(packets([0, 50, 17]).decode())
    assert [(p.pts, p.dts, p.key) for p in parsed] == [(0, None, True), (50, None, False), (17, None, False)]
    with pytest.raises(ValueError):
        parse_packets('{"packets": "no"}')


def test_normalize_messages_hides_paths_and_volatile_addresses(tmp_path: Path) -> None:
    secret = tmp_path / "private dir" / "clip.mkv"
    stderr = (f"[h264 @ 0x5abe11606f40] error while decoding MB 11 8\n"
              f"[h264 @ 0x777711606f40] error while decoding MB 11 8\n"
              f"{secret}: Invalid data found when processing input\n"
              f"file:{secret}: x\n\n" + "z" * 500 + "\n").encode()
    result = normalize_messages(stderr, secret)
    assert result["count"] == 5
    joined = json.dumps(result)
    assert str(tmp_path) not in joined and "0x5abe" not in joined and "0x7777" not in joined
    assert "[h264 @ 0x?] error while decoding MB 11 8" in result["sample"]
    assert "clip.mkv: Invalid data found when processing input" in result["sample"]
    assert result["sample"] == sorted(set(result["sample"]))
    assert all(len(line) <= 240 for line in result["sample"])
    many = "".join(f"[h264 @ 0x1] error {i}\n" for i in range(50)).encode()
    assert len(normalize_messages(many, secret)["sample"]) == 20


def test_digest_is_canonical_and_content_sensitive() -> None:
    first = analysis_digest({"b": 1, "a": [1, 2]})
    assert first == analysis_digest({"a": [1, 2], "b": 1}) and first.startswith("sha256:")
    assert first != analysis_digest({"a": [1, 2], "b": 2})


def test_sha256_file_streams_in_chunks(tmp_path: Path) -> None:
    path = tmp_path / "big.bin"
    payload = os.urandom(10_000)
    path.write_bytes(payload)
    assert sha256_file(path, chunk_bytes=999) == hashlib.sha256(payload).hexdigest()


# ----------------------------------------------------------------------------- analyze_video: verdicts

def test_clean_video_passes_each_check_independently(video: Path) -> None:
    tools = Tools()
    report = analyze_video(video, FULL, deps=qdeps(tools))
    analysis = report["analysis"]
    checks = analysis["checks"]
    assert {name: check["status"] for name, check in checks.items()} == {
        "integrity": "passed", "completeness": "passed", "conformance": "passed"}
    assert all(check["reasons"] for check in checks.values())
    assert analysis["source"]["sha256"] == hashlib.sha256(video.read_bytes()).hexdigest()
    assert analysis["source"]["name"] == "clip.mkv"
    assert "não prova integridade" in analysis["source"]["sha256_role"]
    assert analysis["decode"]["frames"] == 120 and analysis["decode"]["status"] == "completed"
    assert analysis["presentation"]["pts_backwards"] == 0 and analysis["presentation"]["pts_repeated"] == 0
    assert analysis["presentation"]["end_seconds"] == 2.0
    assert analysis["temporal"]["intervals_over_100ms"] == 0
    assert analysis["temporal"]["nominal_slots_without_frame"] == 0
    assert analysis["temporal"]["mean_presentation_rate_fps"] == pytest.approx(60.0, abs=0.02)
    assert report["analysis_digest"] == analysis_digest(analysis)
    assert report["schema_version"] == 1 and report["kind"] == "neuropilot.video_quality"
    assert str(video.parent) not in json.dumps(report)  # No absolute paths in the report.


def test_report_separates_deterministic_analysis_from_execution_metadata(video: Path) -> None:
    report = analyze_video(video, FULL, deps=qdeps(Tools()))
    assert set(report) == {"schema_version", "kind", "analysis", "analysis_digest", "reproducibility", "execution"}
    assert {"started_at", "finished_at", "elapsed_seconds", "analyzer_version"} <= set(report["execution"])
    assert "started_at" not in json.dumps(report["analysis"])


def test_repeated_analysis_is_deterministic(video: Path) -> None:
    first = analyze_video(video, FULL, deps=qdeps(Tools(decode_err=b"[h264 @ 0x1] warn\n")))
    second = analyze_video(video, FULL, deps=qdeps(Tools(decode_err=b"[h264 @ 0x2] warn\n")))
    assert first["analysis"] == second["analysis"]
    assert first["analysis_digest"] == second["analysis_digest"]


def test_empty_file_fails_without_running_media_tools(tmp_path: Path) -> None:
    empty = tmp_path / "empty.mkv"
    empty.write_bytes(b"")
    tools = Tools()
    analysis = analyze_video(empty, FULL, deps=qdeps(tools))["analysis"]
    assert analysis["checks"]["integrity"]["status"] == "failed"
    assert any("vazio" in reason for reason in analysis["checks"]["integrity"]["reasons"])
    assert analysis["checks"]["completeness"]["status"] == "failed"
    assert analysis["checks"]["conformance"]["status"] == "inconclusive"
    assert analysis["source"]["sha256"] == hashlib.sha256(b"").hexdigest()
    assert set(tools.kinds()) == {"version"}
    assert analysis["decode"]["status"] == "not_run" and analysis["decode"]["frames"] is None


def test_unreadable_container_fails_integrity_and_skips_decode(video: Path) -> None:
    tools = Tools(probe_rc=1, meta=b"", probe_err=f"{video}: Invalid data found when processing input\n".encode())
    analysis = analyze_video(video, FULL, deps=qdeps(tools))["analysis"]
    assert analysis["checks"]["integrity"]["status"] == "failed"
    assert analysis["container"]["readable"] is False
    assert analysis["checks"]["completeness"]["status"] == "inconclusive"
    assert "decode" not in tools.kinds()
    assert str(video.parent) not in json.dumps(analysis)


def test_corrupted_stream_fails_integrity_even_with_exit_zero_and_all_frames(video: Path) -> None:
    errors = b"[h264 @ 0x652c18bc2100] cabac decode of qscale diff failed at 11 8\n" * 3
    analysis = analyze_video(video, FULL, deps=qdeps(Tools(decode_err=errors)))["analysis"]
    assert analysis["decode"]["returncode"] == 0 and analysis["decode"]["frames"] == 120
    assert analysis["decode"]["messages"]["count"] == 3
    assert analysis["checks"]["integrity"]["status"] == "failed"
    assert analysis["checks"]["completeness"]["status"] == "passed"  # Distinct concept from integrity.


def test_truncated_file_fails_integrity_and_completeness(video: Path) -> None:
    pts = uniform_pts(60)
    tools = Tools(decode=framemd5(pts), pkts=packets(pts),
                  decode_err=b"[matroska,webm @ 0x5abe] File ended prematurely\n")
    analysis = analyze_video(video, FULL, deps=qdeps(tools))["analysis"]
    assert analysis["checks"]["integrity"]["status"] == "failed"
    completeness = analysis["checks"]["completeness"]
    assert completeness["status"] == "failed"
    assert analysis["presentation"]["end_seconds"] == pytest.approx(1.0, abs=0.02)
    assert any("antes da duração declarada" in reason for reason in completeness["reasons"])


def test_nonzero_decoder_exit_fails_integrity(video: Path) -> None:
    analysis = analyze_video(video, FULL, deps=qdeps(Tools(decode_rc=183)))["analysis"]
    assert analysis["decode"]["status"] == "failed" and analysis["decode"]["returncode"] == 183
    assert analysis["checks"]["integrity"]["status"] == "failed"


def test_decode_timeout_is_inconclusive_never_passed(video: Path) -> None:
    tools = Tools(decode=subprocess.TimeoutExpired("ffmpeg", 1))
    analysis = analyze_video(video, FULL, deps=qdeps(tools))["analysis"]
    assert analysis["decode"]["status"] == "timeout" and analysis["decode"]["frames"] is None
    assert analysis["checks"]["integrity"]["status"] == "inconclusive"
    assert analysis["checks"]["completeness"]["status"] == "inconclusive"
    assert analysis["temporal"]["intervals_ms"] is None


def test_probe_timeout_is_inconclusive(video: Path) -> None:
    analysis = analyze_video(video, FULL, deps=qdeps(Tools(meta=subprocess.TimeoutExpired("ffprobe", 1))))["analysis"]
    assert analysis["checks"]["integrity"]["status"] == "inconclusive"
    assert analysis["container"]["readable"] is None


def test_unparseable_decoder_output_is_inconclusive(video: Path) -> None:
    analysis = analyze_video(video, FULL, deps=qdeps(Tools(decode=b"#tb 0: 1/1000\ngarbage\n")))["analysis"]
    assert analysis["decode"]["status"] == "unparseable"
    assert analysis["checks"]["integrity"]["status"] == "inconclusive"


def test_file_without_video_stream_fails_integrity(video: Path) -> None:
    analysis = analyze_video(video, FULL, deps=qdeps(Tools(meta=metadata(video=False))))["analysis"]
    assert analysis["checks"]["integrity"]["status"] == "failed"
    assert analysis["video_stream"] is None


def test_zero_decoded_frames_fails_integrity(video: Path) -> None:
    analysis = analyze_video(video, FULL, deps=qdeps(Tools(decode=framemd5([]))))["analysis"]
    assert analysis["decode"]["frames"] == 0
    assert analysis["checks"]["integrity"]["status"] == "failed"


def test_probe_messages_fail_integrity(video: Path) -> None:
    analysis = analyze_video(video, FULL, deps=qdeps(Tools(probe_err=b"[matroska @ 0x1] bad cluster\n")))["analysis"]
    assert analysis["checks"]["integrity"]["status"] == "failed"
    assert analysis["container"]["messages"]["count"] == 1


# ----------------------------------------------------------------------------- presentation vs decode order

def test_presentation_order_violations_fail_integrity(video: Path) -> None:
    pts = uniform_pts(120)
    pts[10], pts[11] = pts[11], pts[10]     # One step backwards.
    pts[50] = pts[49]                        # One repeated timestamp.
    analysis = analyze_video(video, FULL, deps=qdeps(Tools(decode=framemd5(pts, end=2000))))["analysis"]
    assert analysis["presentation"]["pts_backwards"] == 1
    assert analysis["presentation"]["pts_repeated"] == 1
    assert analysis["checks"]["integrity"]["status"] == "failed"


def test_packet_decode_order_and_missing_dts_are_informational(video: Path) -> None:
    pts = uniform_pts(120)
    reordered = pts[:]
    reordered[1], reordered[2] = reordered[2], reordered[1]   # B-frames: file order differs from presentation.
    analysis = analyze_video(video, FULL, deps=qdeps(Tools(pkts=packets(reordered + [2000]))))["analysis"]
    pk = analysis["packets"]
    assert pk["count"] == 121 and pk["dts_missing"] == 121 and pk["keyframes"] == 1
    assert pk["pts_out_of_file_order"] >= 1
    assert "ordem de decodificação" in pk["order_note"]
    assert analysis["decode"]["frames"] == 120     # Packets and frames are reported, never equated.
    assert analysis["checks"]["integrity"]["status"] == "passed"
    assert analysis["checks"]["completeness"]["status"] == "passed"
    assert any("pacotes" in note for note in analysis["checks"]["completeness"]["notes"])


def test_packet_listing_failure_is_reported_without_zero_substitution(video: Path) -> None:
    analysis = analyze_video(video, FULL, deps=qdeps(Tools(pkts=b"not json")))["analysis"]
    assert analysis["packets"]["available"] is False and analysis["packets"]["count"] is None
    assert analysis["packets"]["reason"]


# ----------------------------------------------------------------------------- temporal distribution

def test_timestamp_gap_is_described_without_claiming_dropped_frames(video: Path) -> None:
    pts = uniform_pts(120)
    gapped = pts[:60] + [p + 133 for p in pts[60:]]  # One 150 ms interval.
    analysis = analyze_video(video, FULL, deps=qdeps(Tools(decode=framemd5(gapped, end=2133),
                                                          meta=metadata(duration="2.133000"))))["analysis"]
    temporal = analysis["temporal"]
    assert temporal["intervals_over_100ms"] == 1
    assert temporal["nominal_slots_without_frame"] == 8
    assert temporal["histogram"]["ge_2_5T"] == 1
    assert temporal["intervals_ms"]["max"] == 150.0
    assert "não classifica" in temporal["interpretation"]
    text = json.dumps(analysis).lower()
    assert "dropped" not in text and "duplicated" not in text
    assert analysis["checks"]["integrity"]["status"] == "passed"


def test_identical_consecutive_frames_are_counted_not_called_duplicates(video: Path) -> None:
    hashes = [hashlib.md5(str(i // 2).encode()).hexdigest() for i in range(120)]
    analysis = analyze_video(video, FULL, deps=qdeps(Tools(decode=framemd5(uniform_pts(120), end=2000,
                                                                         hashes=hashes))))["analysis"]
    presentation = analysis["presentation"]
    assert presentation["identical_consecutive_frames"] == 60
    assert "cena estática" in presentation["identical_note"]


def test_unknown_nominal_rate_yields_null_histogram_with_reason(video: Path) -> None:
    tools = Tools(meta=metadata(rate="0/0"))
    analysis = analyze_video(video, Expectations(), deps=qdeps(tools))["analysis"]
    temporal = analysis["temporal"]
    assert temporal["nominal_fps"] is None and temporal["histogram"] is None
    assert temporal["nominal_slots_without_frame"] is None and temporal["unavailable_reason"]
    assert temporal["intervals_ms"]["n"] == 119   # Measured values stay available.


def test_nominal_rate_falls_back_to_stream_metadata_with_source(video: Path) -> None:
    analysis = analyze_video(video, Expectations(), deps=qdeps(Tools()))["analysis"]
    assert analysis["temporal"]["nominal_fps"] == 60.0
    assert "r_frame_rate" in analysis["temporal"]["nominal_fps_source"]


def test_single_frame_has_null_interval_statistics(video: Path) -> None:
    tools = Tools(decode=framemd5([0], end=17), meta=metadata(duration="0.017000"))
    analysis = analyze_video(video, Expectations(), deps=qdeps(tools))["analysis"]
    assert analysis["temporal"]["intervals_ms"] is None
    assert analysis["temporal"]["mean_presentation_rate_fps"] is None


def test_frame_count_deviation_is_descriptive_only(video: Path) -> None:
    pts = uniform_pts(118)
    analysis = analyze_video(video, FULL, deps=qdeps(Tools(decode=framemd5(pts, end=2000))))["analysis"]
    deviation = analysis["temporal"]["frames_vs_container_duration"]
    assert deviation["expected_at_nominal"] == 120.0 and deviation["difference"] == -2.0
    assert deviation["deviation_percent"] == pytest.approx(-1.666667)
    assert "criteria" not in analysis and "ca_03" not in json.dumps(analysis).lower()


# ----------------------------------------------------------------------------- conformance

def test_conformance_mismatch_fails_with_itemized_reasons(video: Path) -> None:
    tools = Tools(meta=metadata(codec="hevc", width=1280, height=720))
    conformance = analyze_video(video, FULL, deps=qdeps(tools))["analysis"]["checks"]["conformance"]
    assert conformance["status"] == "failed"
    assert conformance["items"]["codec"]["status"] == "failed"
    assert conformance["items"]["resolution"]["status"] == "failed"
    assert conformance["items"]["duration"]["status"] == "passed"


@pytest.mark.parametrize(("declared", "status"), [("2.900000", "passed"), ("3.100000", "failed"),
                                                   ("0.900000", "failed")])
def test_duration_conformance_uses_explicit_tolerance(video: Path, declared: str, status: str) -> None:
    expected = Expectations(codec="h264", width=1920, height=1080, fps=60, duration_seconds=2.0)
    tools = Tools(meta=metadata(duration=declared))
    item = analyze_video(video, expected, deps=qdeps(tools))["analysis"]["checks"]["conformance"]["items"]["duration"]
    assert item["status"] == status and item["tolerance_seconds"] == 1.0


def test_duration_not_applicable_after_early_stop_is_inconclusive(video: Path) -> None:
    expected = Expectations(codec="h264", width=1920, height=1080, fps=60, duration_seconds=600.0,
                            duration_not_applicable="parada antecipada (user)")
    conformance = analyze_video(video, expected, deps=qdeps(Tools()))["analysis"]["checks"]["conformance"]
    assert conformance["items"]["duration"]["status"] == "inconclusive"
    assert "parada antecipada" in conformance["items"]["duration"]["reason"]
    assert conformance["status"] == "inconclusive"


def test_missing_expectations_are_inconclusive_not_passed(video: Path) -> None:
    conformance = analyze_video(video, Expectations(), deps=qdeps(Tools()))["analysis"]["checks"]["conformance"]
    assert conformance["status"] == "inconclusive"
    assert {item["status"] for item in conformance["items"].values()} == {"inconclusive"}


def test_missing_container_duration_is_inconclusive(video: Path) -> None:
    analysis = analyze_video(video, FULL, deps=qdeps(Tools(meta=metadata(duration=None))))["analysis"]
    assert analysis["container"]["duration_seconds"] is None
    assert analysis["checks"]["completeness"]["status"] == "inconclusive"
    assert analysis["checks"]["conformance"]["items"]["duration"]["status"] == "inconclusive"


# ----------------------------------------------------------------------------- source preservation and commands

def test_source_change_during_analysis_aborts_without_report(video: Path) -> None:
    tools = Tools(on_decode=lambda: video.write_bytes(b"changed underneath"))
    with pytest.raises(NeuroPilotError, match="origem"):
        analyze_video(video, FULL, deps=qdeps(tools))


@pytest.mark.parametrize("kind", ["missing", "directory", "symlink"])
def test_source_must_be_a_regular_file(tmp_path: Path, video: Path, kind: str) -> None:
    target = {"missing": tmp_path / "nope.mkv", "directory": tmp_path}.get(kind)
    if kind == "symlink":
        target = tmp_path / "link.mkv"
        target.symlink_to(video)
    with pytest.raises(NeuroPilotError):
        analyze_video(target, FULL, deps=qdeps(Tools()))


def test_missing_tools_are_reported_without_installation(video: Path) -> None:
    deps = QualityDeps(run=Tools(), which=lambda name: None)
    with pytest.raises(NeuroPilotError, match="não encontrado"):
        analyze_video(video, FULL, deps=deps)


def test_tool_commands_are_read_only_bounded_and_deterministic(video: Path) -> None:
    tools = Tools()
    before = video.read_bytes()
    analyze_video(video, FULL, deps=qdeps(tools))
    assert video.read_bytes() == before
    for command, kwargs in tools.calls:
        assert isinstance(command, list) and kwargs.get("timeout", 0) > 0 and kwargs.get("shell") in (None, False)
        if Tools.kind(command) != "version":
            assert "-protocol_whitelist" in command and command[command.index("-protocol_whitelist") + 1] == "file"
            assert str(video.resolve()) in command or str(video) in command
    decode = next(command for command, _ in tools.calls if Tools.kind(command) == "decode")
    for flag in ("-nostdin", "-threads", "-fps_mode", "-enc_time_base:v"):
        assert flag in decode
    assert decode[decode.index("-threads") + 1] == "1"
    assert decode[decode.index("-fps_mode") + 1] == "passthrough"
    assert decode[decode.index("-enc_time_base:v") + 1] == "demux"
    assert decode[-1] == "-" and decode.index("-i") < decode.index("-f")


def test_decode_timeout_scales_with_declared_duration(video: Path) -> None:
    tools = Tools(meta=metadata(duration="600.000000"))
    analyze_video(video, Expectations(), deps=qdeps(tools, decode_timeout_base=10.0, decode_timeout_factor=2.0))
    decode_kwargs = next(kwargs for command, kwargs in tools.calls if Tools.kind(command) == "decode")
    assert decode_kwargs["timeout"] == 1210.0


# ----------------------------------------------------------------------------- reproducibility

def _report(video: Path, **tools_kwargs: Any) -> dict[str, Any]:
    return analyze_video(video, FULL, deps=qdeps(Tools(**tools_kwargs)))


def test_reproducibility_without_previous_analysis_is_inconclusive(video: Path) -> None:
    report = _report(video)
    assert report["reproducibility"]["status"] == "inconclusive"
    assert compare_previous(report, None)["status"] == "inconclusive"


def test_reproducibility_passes_for_identical_repeat(video: Path) -> None:
    previous, current = _report(video), _report(video)
    result = compare_previous(current, previous)
    assert result["status"] == "passed" and result["previous_digest"] == previous["analysis_digest"]


def test_reproducibility_fails_when_same_source_and_tools_differ_in_result(video: Path) -> None:
    previous = _report(video)
    current = _report(video, decode_err=b"[h264 @ 0x1] new error\n")
    assert compare_previous(current, previous)["status"] == "failed"


def test_reproducibility_flags_changed_source_or_tools_as_inconclusive(video: Path) -> None:
    previous = _report(video)
    video.write_bytes(b"other content")
    changed = _report(video)
    result = compare_previous(changed, previous)
    assert result["status"] == "inconclusive" and result["source_changed"] is True
    other_tools = json.loads(json.dumps(changed))
    other_tools["analysis"]["tools"]["ffmpeg"] = "ffmpeg version 7"
    other_tools["analysis_digest"] = analysis_digest(other_tools["analysis"])
    assert compare_previous(changed, other_tools)["status"] == "inconclusive"


@pytest.mark.parametrize("mutate", [
    lambda r: r.update(analysis_digest="sha256:" + "0" * 64),   # Inconsistent with its own analysis.
    lambda r: r.update(schema_version=99),
    lambda r: r.pop("analysis"),
])
def test_untrustworthy_previous_report_is_inconclusive(video: Path, mutate: Callable[[dict], Any]) -> None:
    previous, current = _report(video), _report(video)
    mutate(previous)
    assert compare_previous(current, previous)["status"] == "inconclusive"


# ----------------------------------------------------------------------------- sessions (manifest v1/v2/v3) and CLI

class FakeProcess:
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


def make_recorder(process: FakeProcess) -> VideoRecorder:
    def factory(command: list[str], **kwargs: Any) -> FakeProcess:
        Path(command[-1]).write_bytes(b"synthetic recorded bytes")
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
        return 1.0

    def virtual_memory(self) -> Any:
        return SimpleNamespace(total=32 * GIB, available=20 * GIB, percent=37.5)

    def Process(self, pid: int) -> Any:  # noqa: N802
        return SimpleNamespace(pid=pid, cpu_percent=lambda interval=None: 1.0,
                               memory_info=lambda: SimpleNamespace(rss=1000),
                               children=lambda recursive=False: [], parents=lambda: [])


@pytest.fixture
def session_config(config_data: dict[str, Any], tmp_path: Path) -> Configuration:
    config_data["video"]["duration_seconds"] = 2
    config_data["resources"]["sample_interval_seconds"] = 0.01
    return validate_config(config_data, base_dir=tmp_path)


@pytest.fixture
def recorder_fakes(monkeypatch: pytest.MonkeyPatch, session_config: Configuration) -> None:
    tools = {"ffmpeg": "/synthetic/ffmpeg", "ffprobe": "/synthetic/ffprobe",
             "ffmpeg_version": "ffmpeg version synthetic", "ffprobe_version": "ffprobe version synthetic"}
    monkeypatch.setattr("neuropilot_local.session.preflight", lambda: tools)
    monkeypatch.setattr("neuropilot_local.session.monitor_geometry",
                        lambda display: [session_config.to_dict()["monitor"]])
    monkeypatch.setattr("neuropilot_local.session.inspect_video", lambda *args: {
        "codec": "h264", "width": 1920, "height": 1080, "duration_seconds": 2.0, "decode_checked": False})


def record(config: Configuration, *, v3: bool = True, outcomes: list[Any] | None = None) -> dict[str, Any]:
    monitoring = None
    if v3:
        monitoring = MonitoringDeps(psutil_module=FakePsutil(), gpu_enabled=False,
                                    disk_usage=lambda path: SimpleNamespace(free=100 * GIB, total=500 * GIB),
                                    guard_poll_seconds=0.005, guard_grace_seconds=0.05)
    manager = SessionManager(config, recorder=make_recorder(FakeProcess(outcomes)), monitoring=monitoring)
    return manager.record()


def session_files(config: Configuration, session_id: str) -> Path:
    return config.sessions_root / session_id


@pytest.mark.parametrize("v3", [True, False])
def test_analyze_session_writes_quality_json_without_touching_session(
        session_config: Configuration, recorder_fakes: None, v3: bool) -> None:
    result = record(session_config, v3=v3)
    assert result["schema_version"] == (3 if v3 else 2) and result["state"] == "completed"
    directory = session_files(session_config, result["session_id"])
    snapshot = {path.name: path.read_bytes() for path in directory.iterdir()}
    tools = Tools()
    report = analyze_session(session_config.sessions_root, result["session_id"], deps=qdeps(tools))
    written = json.loads((directory / QUALITY_FILE).read_text())
    assert written == report
    assert {path.name: path.read_bytes() for path in directory.iterdir() if path.name != QUALITY_FILE} == snapshot
    assert not [path for path in directory.iterdir() if path.name.endswith(".tmp")]
    analysis = report["analysis"]
    assert analysis["expectations"] == {"codec": "h264", "width": 1920, "height": 1080, "fps": 60,
                                        "duration_seconds": 2.0, "duration_not_applicable": None,
                                        "duration_tolerance_seconds": 1.0}
    assert analysis["context"] == {"session_id": result["session_id"], "manifest_schema_version": result["schema_version"],
                                   "state": "completed", "stop_reason": "duration", "video_artifact": "recording.mkv"}
    assert analysis["source"]["name"] == "recording.mkv"
    assert str(session_config.sessions_root) not in json.dumps(report)


def test_administrative_v1_session_is_refused(session_config: Configuration) -> None:
    created = SessionStorage(session_config.sessions_root).create(session_config)
    tools = Tools()
    with pytest.raises(NeuroPilotError, match="sem gravação"):
        analyze_session(session_config.sessions_root, created["session_id"], deps=qdeps(tools))
    assert tools.calls == []
    assert not (session_files(session_config, created["session_id"]) / QUALITY_FILE).exists()


def test_failed_session_with_video_is_analyzed_with_context(session_config: Configuration, recorder_fakes: None) -> None:
    result = record(session_config, outcomes=[1])
    assert result["state"] == "failed" and result["artifacts"].get("video") == "recording.mkv"
    report = analyze_session(session_config.sessions_root, result["session_id"], deps=qdeps(Tools()))
    analysis = report["analysis"]
    assert analysis["context"]["state"] == "failed"
    assert analysis["expectations"]["duration_not_applicable"]
    assert analysis["checks"]["conformance"]["items"]["duration"]["status"] == "inconclusive"


def test_existing_report_requires_explicit_replace(session_config: Configuration, recorder_fakes: None) -> None:
    result = record(session_config)
    root, sid = session_config.sessions_root, result["session_id"]
    first = analyze_session(root, sid, deps=qdeps(Tools()))
    tools = Tools()
    with pytest.raises(NeuroPilotError, match="--replace"):
        analyze_session(root, sid, deps=qdeps(tools))
    assert tools.calls == []  # Refused before any expensive work.
    second = analyze_session(root, sid, replace=True, deps=qdeps(Tools()))
    assert second["reproducibility"]["status"] == "passed"
    assert second["reproducibility"]["previous_digest"] == first["analysis_digest"]
    assert json.loads((session_files(session_config, sid) / QUALITY_FILE).read_text()) == second


def test_unreadable_previous_report_does_not_block_replace(session_config: Configuration, recorder_fakes: None) -> None:
    result = record(session_config)
    target = session_files(session_config, result["session_id"]) / QUALITY_FILE
    target.write_text("{not json")
    report = analyze_session(session_config.sessions_root, result["session_id"], replace=True, deps=qdeps(Tools()))
    assert report["reproducibility"]["status"] == "inconclusive"


def test_symlinked_report_is_refused(session_config: Configuration, recorder_fakes: None, tmp_path: Path) -> None:
    result = record(session_config)
    outside = tmp_path / "outside.json"
    outside.write_text("{}")
    (session_files(session_config, result["session_id"]) / QUALITY_FILE).symlink_to(outside)
    with pytest.raises(NeuroPilotError):
        analyze_session(session_config.sessions_root, result["session_id"], replace=True, deps=qdeps(Tools()))
    assert outside.read_text() == "{}"


def test_failed_write_keeps_previous_report(session_config: Configuration, recorder_fakes: None,
                                            monkeypatch: pytest.MonkeyPatch) -> None:
    result = record(session_config)
    root, sid = session_config.sessions_root, result["session_id"]
    analyze_session(root, sid, deps=qdeps(Tools()))
    target = session_files(session_config, sid) / QUALITY_FILE
    before = target.read_bytes()

    def broken_replace(*args: Any) -> None:
        raise OSError("synthetic replace failure")

    monkeypatch.setattr("neuropilot_local.storage.os.replace", broken_replace)
    with pytest.raises(OSError):
        analyze_session(root, sid, replace=True, deps=qdeps(Tools()))
    assert target.read_bytes() == before
    assert not [path for path in target.parent.iterdir() if path.name.endswith(".tmp")]


def test_analysis_is_refused_while_root_is_locked(session_config: Configuration, recorder_fakes: None) -> None:
    result = record(session_config)
    tools = Tools()
    with recording_lock(session_config.sessions_root):
        with pytest.raises(NeuroPilotError, match="análise"):
            analyze_session(session_config.sessions_root, result["session_id"], deps=qdeps(tools))
    assert tools.calls == []


def test_user_stopped_session_marks_duration_not_applicable(session_config: Configuration, recorder_fakes: None) -> None:
    result = record(session_config, outcomes=[KeyboardInterrupt(), 255])
    assert result["recording"]["stop_reason"] == "user"
    report = analyze_session(session_config.sessions_root, result["session_id"], deps=qdeps(Tools()))
    assert "user" in report["analysis"]["expectations"]["duration_not_applicable"]


def test_cli_analyze_prints_summary_and_returns_zero(session_config: Configuration, recorder_fakes: None,
                                                     monkeypatch: pytest.MonkeyPatch,
                                                     capsys: pytest.CaptureFixture[str]) -> None:
    result = record(session_config)
    monkeypatch.setattr("neuropilot_local.cli.QualityDeps", lambda: qdeps(Tools()))
    code = main(["analyze", "--root", str(session_config.sessions_root), result["session_id"]])
    out = json.loads(capsys.readouterr().out)
    assert code == 0
    assert out["session_id"] == result["session_id"] and out["quality_file"] == QUALITY_FILE
    assert out["checks"] == {"integrity": "passed", "completeness": "passed", "conformance": "passed"}
    assert out["reproducibility"] == "inconclusive" and out["analysis_digest"].startswith("sha256:")


def test_cli_analyze_errors_return_one(session_config: Configuration, recorder_fakes: None,
                                       monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    result = record(session_config)
    monkeypatch.setattr("neuropilot_local.cli.QualityDeps", lambda: qdeps(Tools()))
    root = str(session_config.sessions_root)
    assert main(["analyze", "--root", root, result["session_id"]]) == 0
    capsys.readouterr()
    assert main(["analyze", "--root", root, result["session_id"]]) == 1
    assert "--replace" in capsys.readouterr().err
    assert main(["analyze", "--root", root, result["session_id"], "--replace"]) == 0
    assert main(["analyze", "--root", root, "not-a-uuid"]) == 1
