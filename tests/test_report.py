"""I4b: generic offline Report Builder (report.json canonical + report.md derived).

Synthetic only: manifests, quality.json and resources.jsonl are hand-built fixtures in tmp_path. The builder
never runs FFmpeg/FFprobe, nvidia-smi, psutil, MSS or disk_usage; autouse barriers fail loudly if it tries.
Sensitive strings below are fictitious and exist only to prove they never reach the reports (A03).
"""

import errno
import hashlib
import json
import os
import sys
import types
from copy import deepcopy
from pathlib import Path
from typing import Any, Callable

import pytest

from neuropilot_local import __version__
from neuropilot_local import report as report_module
from neuropilot_local.cli import main
from neuropilot_local.config import Configuration
from neuropilot_local.errors import NeuroPilotError, ValidationError
from neuropilot_local.quality import analysis_digest
from neuropilot_local.report import (
    PAIR_STATES, REPORT_JSON, REPORT_KIND, REPORT_MD, ReportInterrupted, ReportOptions, render_markdown,
    report_session, verify_report_pair,
)
from neuropilot_local.session import recording_lock
from neuropilot_local.storage import SessionStorage

KIB, MIB, GIB = 1024, 1024**2, 1024**3
SECRETS = ("hunter2", "s3cr3t-token", "/home/alice", "alice:pw@", "AKIAFAKEFAKEFAKE1234", "Bearer abc.def")


@pytest.fixture(autouse=True)
def forbid_real_tools_and_sensors(monkeypatch: pytest.MonkeyPatch) -> None:
    """The Report Builder consolidates persisted evidence only: no tool, PATH, X11, disk or sensor access."""
    monkeypatch.setattr("shutil.which", lambda name: pytest.fail(f"unexpected PATH lookup: {name}"))
    monkeypatch.setattr("shutil.disk_usage", lambda path: pytest.fail("unexpected disk_usage"))
    monkeypatch.setattr("subprocess.run", lambda *a, **k: pytest.fail("unexpected subprocess.run"))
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
        setattr(psutil_module, name, forbidden_sensor)
    monkeypatch.setitem(sys.modules, "psutil", psutil_module)


# ----------------------------------------------------------------------------- synthetic fixtures

TICK_UNAVAILABLE_GPU = {"gpu0.util_percent": "not_supported"}


def tick_metrics(index: int) -> tuple[dict[str, Any], dict[str, str]]:
    metrics: dict[str, Any] = {
        "cpu.global.percent_total": 10.0 * (index + 1),
        "mem.global.total_bytes": 32 * GIB,
        "mem.global.used_percent": 50.0,
        "cpu.tree.percent_one_cpu": 24.0 * (index + 1),
        "cpu.tree.percent_total": 1.5 * (index + 1),
        "mem.tree.rss_bytes": 100 * MIB + index,
        "cpu.ffmpeg.percent_total": 1.0,
        "mem.ffmpeg.rss_bytes": 80 * MIB,
        "gpu0.util_percent": None,
        "gpu0.mem_used_bytes": 1 * GIB,
        "disk.free_bytes": 100 * GIB - index,
        "video.size_bytes": 1000 * (index + 1),
    }
    unavailable = dict(TICK_UNAVAILABLE_GPU)
    if index == 0:
        metrics["cpu.tree.percent_one_cpu"] = metrics["cpu.tree.percent_total"] = None
        unavailable["cpu.tree.percent_one_cpu"] = unavailable["cpu.tree.percent_total"] = "warming_up"
    return metrics, unavailable


class Session:
    """Writes a coherent synthetic session; tests mutate the pieces before calling ``write``."""

    def __init__(self, config: Configuration, *, schema: int = 3, state: str = "completed",
                 stop_reason: str = "duration", ticks: int = 3, expected: int = 3) -> None:
        self.storage = SessionStorage(config.sessions_root)
        base = self.storage.create(config)
        self.session_id = base["session_id"]
        self.dir = self.storage.root / self.session_id
        self.schema, self.state, self.stop_reason = schema, state, stop_reason
        self.records = self.build_records(ticks)
        self.expected = expected
        self.manifest = base if schema == 1 else self.build_manifest(base)
        self.quality: dict[str, Any] | None = None if schema == 1 else self.build_quality()
        self.write_resources = schema == 3

    # -- resources.jsonl --------------------------------------------------------------------
    def build_records(self, ticks: int) -> list[dict[str, Any]]:
        header = {"schema_version": 1, "kind": "header", "session_id": None, "utc": "2026-12-10T00:00:00Z",
                  "interval_s": 1.0, "host": {"logical_cpus": 16}, "gpu_fields": ["index", "utilization.gpu"],
                  "gpu_unsupported_fields": ["utilization.encoder"], "gpu_unavailable": None,
                  "host_unavailable": None, "units": {"cpu.global.percent_total": "% da capacidade total da máquina",
                                                      "gpu<N>.util_percent": "%", "video.size_bytes": "bytes"}}
        records: list[dict[str, Any]] = [header]
        for index in range(ticks):
            metrics, unavailable = tick_metrics(index)
            records.append({"schema_version": 1, "kind": "sample", "seq": index + 1, "trigger": "tick",
                            "utc": "2026-12-10T00:00:01Z", "elapsed_s": float(index + 1), "metrics": metrics,
                            "unavailable": unavailable, "errors": []})
        final_metrics, final_unavailable = tick_metrics(ticks)
        final_metrics["cpu.global.percent_total"] = 999.0  # Must never distort periodic statistics.
        records.append({"schema_version": 1, "kind": "sample", "seq": ticks + 1, "trigger": "final",
                        "utc": "2026-12-10T00:00:04Z", "elapsed_s": float(ticks) + 0.4, "metrics": final_metrics,
                        "unavailable": final_unavailable, "errors": []})
        return records

    def ticks(self) -> list[dict[str, Any]]:
        return [r for r in self.records if r.get("kind") == "sample" and r.get("trigger") == "tick"]

    def summary_fields(self) -> dict[str, Any]:
        ticks = self.ticks()
        written = len(ticks)
        keys = sorted({key for tick in ticks for key in tick["metrics"]})
        valid = {key: sum(1 for t in ticks if t["metrics"].get(key) is not None) for key in keys}
        expected = self.expected
        return {
            "status": "complete", "samples": written, "expected_samples": expected,
            "attempted_samples": written, "written_samples": written, "missed": 0,
            "coverage": None if not expected else round(min(1.0, written / expected), 6),
            "temporal_coverage": None if not expected else round(min(1.0, written / expected), 6),
            "valid_samples_by_metric": valid,
            "availability_by_metric": {k: (None if written == 0 else round(v / written, 6)) for k, v in valid.items()},
            "effective_coverage_by_metric": {k: (None if not expected else round(min(1.0, v / expected), 6))
                                             for k, v in valid.items()},
            "collector_errors": 0, "error": None,
        }

    def summary_record(self) -> dict[str, Any]:
        finals = sum(1 for r in self.records if r.get("trigger") == "final")
        return {"schema_version": 1, "kind": "summary", "utc": "2026-12-10T00:00:05Z", **self.summary_fields(),
                "final_samples": finals, "errors_by_source": {}, "gpu_returncode": 0, "gpu_start_error": None,
                "gpu_stop_error": None, "host_unavailable": None}

    # -- manifest ------------------------------------------------------------------------------
    def build_manifest(self, base: dict[str, Any]) -> dict[str, Any]:
        manifest = deepcopy(base)
        manifest["schema_version"] = self.schema
        manifest["state"] = self.state
        manifest["artifacts"] = {"diagnostic": "ffmpeg.log", "video": "recording.mkv"}
        manifest["versions"].update(ffmpeg="ffmpeg version 6.1.1-synthetic", ffprobe="ffprobe version 6.1.1-synthetic")
        final = self.state in ("completed", "failed", "interrupted")
        active = self.state in ("recording", "stopping")
        recording: dict[str, Any] = {
            "started_at": "2026-12-10T00:00:00Z" if (final or active) else None,
            "ended_at": "2026-12-10T00:00:03Z" if final else None,
            "elapsed_seconds": 3.2 if final else None,
            "shutdown_seconds": None, "stop_reason": self.stop_reason if final else None,
            "returncode": None, "forced": False, "inspection": None, "error": None,
        }
        if final:
            recording["returncode"] = 0 if self.state == "completed" else 1
            if self.state == "completed":
                recording["inspection"] = {"codec": "h264", "width": 1920, "height": 1080,
                                           "duration_seconds": 3.0, "decode_checked": False}
            else:
                recording["error"] = "FFmpeg terminou com código 1"
        if self.schema == 2 and self.state == "completed":
            recording["shutdown_seconds"] = 0.0
        if self.schema == 3:
            requested = final and self.stop_reason != "duration"
            recording.update(stop_requested=requested, experimental_evaluation="not_evaluated")
            if requested and self.state == "completed":
                recording["shutdown_seconds"] = 0.25
                recording["returncode"] = 255 if self.stop_reason == "user" else 0
            manifest["artifacts"]["resources"] = "resources.jsonl"
            storage = manifest["configuration"]["storage"]
            trigger = self.stop_reason if self.stop_reason in ("storage", "guard_unavailable") else None
            manifest["monitoring"] = {
                "preflight_free_bytes": None if self.state == "created" else 100 * GIB,
                "resources": self.summary_fields() if final else {
                    "status": "not_started" if self.state == "created" else "running", "samples": 0,
                    "expected_samples": None, "attempted_samples": 0, "written_samples": 0, "missed": 0,
                    "coverage": None, "temporal_coverage": None, "valid_samples_by_metric": {},
                    "availability_by_metric": {}, "effective_coverage_by_metric": {}, "collector_errors": 0,
                    "error": None},
                "storage_guard": {"status": "pending" if self.state == "created" else "stopped", "degraded": False,
                                  "failed_checks": 0, "longest_gap_seconds": None,
                                  "min_free_bytes_observed": None if self.state == "created" else 99 * GIB,
                                  "reserve_bytes": storage["reserve_bytes"], "trigger": trigger, "last_error": None},
                "budget": {"video_budget_bytes": storage["video_budget_bytes"],
                           "final_video_bytes": 3000 if final else None, "exceeded": False if final else None},
            }
        manifest["recording"] = recording
        return manifest

    def refresh_monitoring(self) -> None:
        """Recompute manifest counters after editing tick records (keeps the manifest schema-valid)."""
        self.manifest["monitoring"]["resources"] = self.summary_fields()

    # -- quality.json ----------------------------------------------------------------------------
    def build_quality(self, *, integrity: str = "passed", completeness: str = "passed",
                      conformance: str = "passed") -> dict[str, Any]:
        recording = self.manifest["recording"]
        analysis = {
            "source": {"name": "recording.mkv", "size_bytes": 3000, "sha256": "ab" * 32,
                       "sha256_role": "identificação do conteúdo analisado"},
            "expectations": {"codec": "h264", "width": 1920, "height": 1080, "fps": 60, "duration_seconds": 3.0,
                             "duration_not_applicable": None, "duration_tolerance_seconds": 1.0},
            "context": {"session_id": self.session_id, "manifest_schema_version": self.schema,
                        "state": self.state, "stop_reason": recording.get("stop_reason"),
                        "video_artifact": "recording.mkv"},
            "tools": {"ffmpeg": "ffmpeg version 6.1.1-synthetic", "ffprobe": "ffprobe version 6.1.1-synthetic",
                      "decode": "CPU (FFmpeg framemd5), -threads 1, base de tempo do demuxer"},
            "container": {"readable": True, "unavailable_reason": None,
                          "messages": {"count": 0, "sample": [], "truncated": False}, "format_name": "matroska,webm",
                          "duration_seconds": 3.0, "duration_source": "header", "start_seconds": 0.0,
                          "stream_count": 1, "video_stream_count": 1},
            "video_stream": {"index": 0, "codec_name": "h264", "width": 1920, "height": 1080, "pix_fmt": "yuv420p",
                             "time_base": "1/1000", "r_frame_rate": "60/1", "avg_frame_rate": "60/1",
                             "declared_frames": None},
            "packets": {"available": True, "status": "completed", "returncode": 0, "reason": None, "count": 180,
                        "keyframes": 1, "total_bytes": 3000, "pts_missing": 0, "dts_missing": 180,
                        "pts_out_of_file_order": 0, "order_note": "nota", "messages": {
                            "count": 0, "sample": [], "truncated": False}},
            "decode": {"status": "completed", "returncode": 0, "frames": 180,
                       "messages": {"count": 0, "sample": [], "truncated": False}, "time_base": "1/1000",
                       "threads": 1},
            "presentation": {"frames": 180, "first_pts_seconds": 0.0, "end_seconds": 3.0, "span_seconds": 2.983,
                             "pts_backwards": 0, "pts_repeated": 0, "identical_consecutive_frames": 0,
                             "identical_note": "nota", "timestamp_note": "nota"},
            "temporal": {"nominal_fps": 60.0, "nominal_fps_source": "expectativa (configuração)",
                         "intervals_ms": {"n": 179, "min": 16.0, "p5": 16.0, "p50": 17.0, "p95": 17.0, "p99": 17.0,
                                          "max": 17.0, "mean": 16.66, "stdev": 0.47},
                         "histogram": {"lt_0_5T": 0, "0_5T_to_1_5T": 179, "1_5T_to_2_5T": 0, "ge_2_5T": 0,
                                       "T_ms": 16.666667},
                         "intervals_over_100ms": 0, "nominal_slots_without_frame": 0,
                         "mean_presentation_rate_fps": 60.0, "frames_vs_container_duration": {
                             "expected_at_nominal": 180.0, "difference": 0.0, "deviation_percent": 0.0},
                         "unavailable_reason": None, "interpretation": "texto"},
            "checks": {
                "integrity": {"status": integrity, "reasons": [f"integridade {integrity}"]},
                "completeness": {"status": completeness, "reasons": [f"completude {completeness}"],
                                 "tolerance_seconds": 0.033333, "notes": [], "shortfall_seconds": 0.0},
                "conformance": {"status": conformance, "reasons": ["codec: passed (comparação exata)"], "items": {
                    "codec": {"status": "passed", "expected": "h264", "observed": "h264", "reason": "comparação exata"},
                    "resolution": {"status": "passed", "expected": [1920, 1080], "observed": [1920, 1080],
                                   "reason": "comparação exata"},
                    "duration": {"status": conformance, "expected": 3.0, "observed": 3.0, "reason": "|d| = 0.0 s",
                                 "tolerance_seconds": 1.0}}},
            },
        }
        return {"schema_version": 1, "kind": "neuropilot.video_quality", "analysis": analysis,
                "analysis_digest": analysis_digest(analysis),
                "reproducibility": {"status": "inconclusive", "reason": "sem análise anterior para comparar",
                                    "previous_digest": None, "source_changed": None},
                "execution": {"analyzer_version": "0.4.0", "started_at": "2026-12-10T00:00:06Z"}}

    def redigest_quality(self) -> None:
        assert self.quality is not None
        self.quality["analysis_digest"] = analysis_digest(self.quality["analysis"])

    # -- persistence ------------------------------------------------------------------------------
    def jsonl_bytes(self, *, summary: bool = True) -> bytes:
        self.records[0]["session_id"] = self.records[0]["session_id"] or self.session_id
        lines = [json.dumps(r, separators=(",", ":")) for r in self.records]
        if summary:
            lines.append(json.dumps(self.summary_record(), separators=(",", ":")))
        return ("\n".join(lines) + "\n").encode()

    def write(self, *, summary: bool = True, jsonl: bytes | None = None) -> "Session":
        (self.dir / "manifest.json").write_text(json.dumps(self.manifest, indent=2), encoding="utf-8")
        if self.schema != 1:
            (self.dir / "recording.mkv").write_bytes(b"synthetic video bytes " * 100)
            (self.dir / "ffmpeg.log").write_bytes(b"")
        if self.quality is not None:
            (self.dir / "quality.json").write_text(json.dumps(self.quality, indent=2), encoding="utf-8")
        if self.write_resources:
            (self.dir / "resources.jsonl").write_bytes(jsonl if jsonl is not None else self.jsonl_bytes(summary=summary))
        return self

    def run(self, **kwargs: Any) -> dict[str, Any]:
        return report_session(self.storage.root, self.session_id, **kwargs)

    def snapshot(self) -> dict[str, tuple[bytes, int]]:
        return {path.name: (path.read_bytes(), path.stat().st_mtime_ns)
                for path in sorted(self.dir.iterdir()) if path.is_file() and not path.is_symlink()}


@pytest.fixture
def make(config: Configuration) -> Callable[..., Session]:
    return lambda **kwargs: Session(config, **kwargs)


def outputs(session: Session) -> tuple[dict[str, Any], str]:
    return (json.loads((session.dir / REPORT_JSON).read_text(encoding="utf-8")),
            (session.dir / REPORT_MD).read_text(encoding="utf-8"))


def codes(doc: dict[str, Any]) -> list[str]:
    return [item["code"] for item in doc["report"]["inconsistencies"]]


def no_temporaries(session: Session) -> bool:
    return not [p for p in session.dir.iterdir() if p.name.startswith(".report-")]


# ----------------------------------------------------------------------------- contracts of input (D1)

def test_v3_completed_session_produces_canonical_json_and_derived_markdown(make: Callable[..., Session]) -> None:
    session = make().write()
    returned = session.run()
    doc, markdown = outputs(session)
    assert returned == doc
    assert doc["schema_version"] == 1 and doc["kind"] == REPORT_KIND
    body = doc["report"]
    assert doc["report_digest"] == analysis_digest(body)  # Canonical sha256 over report["report"] only.
    assert body["report_id"] == session.session_id
    assert body["session"]["session_id"] == session.session_id and body["session"]["manifest_schema_version"] == 3
    assert {k: v["status"] for k, v in body["artifacts"].items()} == {
        "manifest": "present_valid", "quality": "present_valid", "resources": "present_valid"}
    assert body["inconsistencies"] == []
    assert body["experimental_evaluation"] == "not_evaluated"
    assert body["quality"]["origin"]["analysis_digest"] == session.quality["analysis_digest"]  # type: ignore[index]
    assert body["quality"]["origin"]["reproduced_without_reinterpretation"] is True
    assert {name: c["status"] for name, c in body["quality"]["checks"].items()} == {
        "integrity": "passed", "completeness": "passed", "conformance": "passed", "reproducibility": "inconclusive"}
    assert markdown == render_markdown(doc)
    assert doc["execution"]["generator_version"] == __version__ == "0.5.0"
    assert doc["execution"]["outputs"]["markdown_sha256"] == "sha256:" + hashlib.sha256(markdown.encode()).hexdigest()
    assert doc["execution"]["limits"] == {"max_quality_bytes": 64 * MIB, "max_resources_bytes": 128 * MIB,
                                          "max_resources_lines": 200_000, "max_line_bytes": MIB,
                                          "max_previous_report_bytes": 64 * MIB}
    assert verify_report_pair(session.dir)["status"] == "consistent"


def test_v1_created_session_reports_only_administrative_data(make: Callable[..., Session]) -> None:
    session = make(schema=1)
    doc = session.run()
    body = doc["report"]
    assert body["session"]["state"] == "created" and body["session"]["recording"] is None
    assert body["artifacts"]["quality"]["status"] == "absent"
    assert body["artifacts"]["resources"]["status"] == "absent"
    assert body["quality"]["checks"] is None and body["resources"]["metrics"] is None
    assert body["storage"]["configured"] == {"min_free_bytes": 13 * GIB, "reserve_bytes": 5 * GIB,
                                             "video_budget_bytes": 4 * GIB}
    assert body["storage"]["observed"] == {"preflight_free_bytes": None, "storage_guard": None, "budget": None}
    areas = {item["area"] for item in body["missing_information"]}
    assert {"recording", "quality", "resources", "storage"} <= areas
    assert all(item["reason"] for item in body["missing_information"])


def test_v2_completed_session_has_no_monitoring_and_consolidates_quality(make: Callable[..., Session]) -> None:
    session = make(schema=2).write()
    body = session.run()["report"]
    assert body["artifacts"]["quality"]["status"] == "present_valid"
    assert body["artifacts"]["resources"]["status"] == "absent"
    assert "v2" in body["artifacts"]["resources"]["reason"]
    assert body["storage"]["observed"]["storage_guard"] is None
    assert body["session"]["recording"]["stop_reason"] == "duration"


@pytest.mark.parametrize("state,reason", [("completed", "user"), ("completed", "storage"),
                                          ("completed", "guard_unavailable"), ("failed", "error"),
                                          ("interrupted", "error")])
def test_v3_final_states_and_stop_reasons_are_accepted(make: Callable[..., Session], state: str, reason: str) -> None:
    session = make(state=state, stop_reason=reason).write()
    body = session.run()["report"]
    assert body["session"]["state"] == state
    assert body["session"]["recording"]["stop_reason"] == reason
    assert body["experimental_evaluation"] == "not_evaluated"


@pytest.mark.parametrize("schema", [2, 3])
@pytest.mark.parametrize("state", ["created", "recording", "stopping"])
def test_active_or_unfinished_recordings_are_refused(make: Callable[..., Session], schema: int, state: str) -> None:
    session = make(schema=schema, state=state)
    session.quality = None
    session.write_resources = False
    session.write()
    before = session.snapshot()
    with pytest.raises(NeuroPilotError, match="encerrad"):
        session.run()
    assert session.snapshot() == before
    assert not (session.dir / REPORT_JSON).exists() and not (session.dir / REPORT_MD).exists()


@pytest.mark.parametrize("content", [b"{", b'{"schema_version": 9}', b"[]", b""])
def test_invalid_or_unknown_manifests_are_refused_and_preserved(make: Callable[..., Session], content: bytes) -> None:
    session = make().write()
    (session.dir / "manifest.json").write_bytes(content)
    with pytest.raises(ValidationError):
        session.run()
    assert (session.dir / "manifest.json").read_bytes() == content
    assert not (session.dir / REPORT_JSON).exists()


def test_absent_session_is_refused_without_creating_anything(config: Configuration) -> None:
    root = config.sessions_root
    with pytest.raises(NeuroPilotError):
        report_session(root, "0b7c8c1e-2f4e-4c1d-9a51-2f7a6f2d3c11")
    assert not root.exists()


# ----------------------------------------------------------------------------- quality.json (D2, A06)

def test_absent_quality_is_reported_as_missing_information(make: Callable[..., Session]) -> None:
    session = make()
    session.quality = None
    body = session.write().run()["report"]
    assert body["artifacts"]["quality"] == {"status": "absent", "reason": "quality.json inexistente"}
    assert body["quality"]["checks"] is None and body["quality"]["origin"] is None
    assert any(item["area"] == "quality" for item in body["missing_information"])


@pytest.mark.parametrize("content", [b"", b"{not json", b'{"a": 1, "a": 2}', b'{"x": NaN}', b"[1, 2]",
                                     b'{"schema_version": 1, "kind": "neuropilot.video_quality"}',
                                     b"\xff\xfe invalid utf-8"])
def test_invalid_quality_is_registered_and_never_promoted(make: Callable[..., Session], content: bytes) -> None:
    session = make().write()
    (session.dir / "quality.json").write_bytes(content)
    body = session.run()["report"]
    assert body["artifacts"]["quality"]["status"] == "invalid"
    assert body["artifacts"]["quality"]["reason"]
    assert body["quality"]["checks"] is None


@pytest.mark.parametrize("change", [{"schema_version": 2}, {"kind": "other.kind"}])
def test_quality_of_unknown_schema_is_not_interpreted(make: Callable[..., Session], change: dict[str, Any]) -> None:
    session = make()
    session.quality.update(change)  # type: ignore[union-attr]
    body = session.write().run()["report"]
    assert body["artifacts"]["quality"]["status"] == "unknown_schema"
    assert body["quality"]["checks"] is None


def test_quality_digest_mismatch_is_flagged_and_not_promoted(make: Callable[..., Session]) -> None:
    session = make()
    session.quality["analysis"]["checks"]["integrity"]["status"] = "failed"  # type: ignore[index]
    body = session.write().run()["report"]
    assert body["artifacts"]["quality"]["status"] == "digest_mismatch"
    assert body["quality"]["checks"] is None
    assert "quality_digest_mismatch" in [i["code"] for i in body["inconsistencies"]]


@pytest.mark.parametrize("field,value", [("session_id", "11111111-2222-4333-8444-555555555555"),
                                         ("state", "failed"), ("video_artifact", "other.mkv"),
                                         ("manifest_schema_version", 2), ("stop_reason", "user")])
def test_quality_context_divergent_from_manifest_is_inconsistent(make: Callable[..., Session], field: str,
                                                                 value: Any) -> None:
    session = make()
    session.quality["analysis"]["context"][field] = value  # type: ignore[index]
    session.redigest_quality()
    body = session.write().run()["report"]
    assert body["artifacts"]["quality"]["status"] == "inconsistent"
    assert body["quality"]["checks"] is None
    assert any(i["code"] == "quality_context_mismatch" and field in i["detail"] for i in body["inconsistencies"])


def test_failed_and_inconclusive_quality_verdicts_are_reproduced_verbatim(make: Callable[..., Session]) -> None:
    session = make()
    session.quality = session.build_quality(integrity="failed", completeness="inconclusive", conformance="inconclusive")
    session.write()
    doc = session.run()
    checks = doc["report"]["quality"]["checks"]
    assert checks["integrity"]["status"] == "failed"
    assert checks["completeness"]["status"] == "inconclusive"
    assert checks["conformance"]["status"] == "inconclusive"
    assert checks["integrity"]["reasons"] == ["integridade failed"]
    assert doc["report"]["experimental_evaluation"] == "not_evaluated"
    assert "passed" not in {checks[name]["status"] for name in ("integrity", "completeness", "conformance")}


def test_cli_exit_zero_does_not_mean_quality_approval(make: Callable[..., Session],
                                                      capsys: pytest.CaptureFixture[str]) -> None:
    session = make()
    session.quality = session.build_quality(integrity="failed")
    session.write()
    assert main(["report", "--root", str(session.storage.root), session.session_id]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["experimental_evaluation"] == "not_evaluated"
    assert out["artifacts"]["quality"] == "present_valid"


# ----------------------------------------------------------------------------- resources.jsonl (D6)

def test_descriptive_statistics_use_periodic_samples_and_separate_groups(make: Callable[..., Session]) -> None:
    session = make().write()
    resources = session.run()["report"]["resources"]
    groups = resources["metrics"]
    assert set(groups) == {"host_global", "neuropilot_tree", "video_growth"}
    assert {"cpu.global.percent_total", "mem.global.used_percent", "gpu0.util_percent", "gpu0.mem_used_bytes",
            "disk.free_bytes"} <= set(groups["host_global"])
    assert {"cpu.tree.percent_total", "mem.tree.rss_bytes", "cpu.ffmpeg.percent_total",
            "mem.ffmpeg.rss_bytes"} <= set(groups["neuropilot_tree"])
    assert set(groups["video_growth"]) == {"video.size_bytes"}
    assert not set(groups["host_global"]) & set(groups["neuropilot_tree"])
    cpu = groups["host_global"]["cpu.global.percent_total"]
    assert cpu["stats"] == {"n": 3, "min": 10.0, "p5": 11.0, "p50": 20.0, "p95": 29.0, "p99": 29.8, "max": 30.0,
                            "mean": 20.0, "stdev": 8.164966}
    assert cpu["unit"] == "% da capacidade total da máquina"
    assert cpu["valid_samples"] == 3 and cpu["missing_samples"] == 0 and cpu["availability"] == 1.0
    assert resources["final_sample"]["present"] is True
    assert resources["final_sample"]["metrics"]["cpu.global.percent_total"] == 999.0  # Final kept apart.


def test_unavailable_metrics_stay_null_with_reasons_never_zero(make: Callable[..., Session]) -> None:
    session = make().write()
    groups = session.run()["report"]["resources"]["metrics"]
    gpu = groups["host_global"]["gpu0.util_percent"]
    assert gpu["stats"] is None and gpu["valid_samples"] == 0 and gpu["missing_samples"] == 3
    assert gpu["unavailable_reasons"] == {"not_supported": 3}
    assert gpu["availability"] == 0.0 and gpu["unit"] == "%"
    tree = groups["neuropilot_tree"]["cpu.tree.percent_total"]
    assert tree["valid_samples"] == 2 and tree["unavailable_reasons"] == {"warming_up": 1}
    assert tree["stats"]["n"] == 2 and tree["effective_coverage"] == round(2 / 3, 6)


def test_zero_denominators_produce_null_fractions(make: Callable[..., Session]) -> None:
    session = make(ticks=0, expected=0)
    session.write()
    resources = session.run()["report"]["resources"]
    assert resources["sampling"]["temporal_coverage"] is None
    assert any(resources["metrics"].values())  # Metrics seen only in the final sample are listed, without stats.
    for group in resources["metrics"].values():
        for entry in group.values():
            assert entry["availability"] is None and entry["effective_coverage"] is None and entry["stats"] is None


def test_incomplete_monitor_without_summary_is_coherent_and_flagged(make: Callable[..., Session]) -> None:
    session = make()
    session.manifest["monitoring"]["resources"]["status"] = "incomplete"
    body = session.write(summary=False).run()["report"]
    assert body["artifacts"]["resources"]["status"] == "incomplete"
    assert body["inconsistencies"] == []
    assert any("summary" in text for text in body["warnings_and_limitations"])
    assert body["resources"]["metrics"]["host_global"]["cpu.global.percent_total"]["stats"]["n"] == 3


def test_complete_status_without_summary_is_inconsistent(make: Callable[..., Session]) -> None:
    session = make().write(summary=False)
    body = session.run()["report"]
    assert body["artifacts"]["resources"]["status"] == "inconsistent"
    assert "resources_summary_missing" in [i["code"] for i in body["inconsistencies"]]
    assert body["resources"]["metrics"] is None  # Inconsistent data is never promoted to statistics.


def test_referenced_but_missing_resources_file(make: Callable[..., Session]) -> None:
    session = make()
    session.write_resources = False
    body = session.write().run()["report"]
    assert body["artifacts"]["resources"]["status"] == "missing_referenced"
    assert "resources_missing_referenced" in [i["code"] for i in body["inconsistencies"]]


def test_unreferenced_resources_file_is_flagged_not_ignored(make: Callable[..., Session]) -> None:
    session = make(schema=2).write()
    (session.dir / "resources.jsonl").write_bytes(b'{"kind": "header"}\n')
    body = session.run()["report"]
    assert body["artifacts"]["resources"]["status"] == "absent"
    assert "resources_unreferenced" in [i["code"] for i in body["inconsistencies"]]


def _drop_line(data: bytes, index: int) -> bytes:
    lines = data.split(b"\n")
    del lines[index]
    return b"\n".join(lines)


@pytest.mark.parametrize("mutate,line", [
    (lambda data: b"", None),
    (lambda data: data.replace(b'"seq":2,', b'"seq":3,', 1), 3),
    (lambda data: data.replace(b'"seq":2,', b'"seq":1,', 1), 3),
    (lambda data: data.replace(b'"trigger":"tick"', b'"trigger":"other"', 1), 2),
    (lambda data: data.replace(b'{"schema_version":1,"kind":"sample","seq":1', b'{oops', 1), 2),
    (lambda data: data[:-20], 6),
    (lambda data: _drop_line(data, 0), 1),
    (lambda data: data.replace(b'"elapsed_s":1.0', b'"elapsed_s":NaN', 1), 2),
    (lambda data: data.replace(b'"metrics":{', b'"metrics":[],"x":{', 1), 2),
])
def test_structurally_invalid_jsonl_is_reported_with_line(make: Callable[..., Session],
                                                         mutate: Callable[[bytes], bytes], line: int | None) -> None:
    session = make()
    session.write(jsonl=mutate(session.jsonl_bytes()))
    body = session.run()["report"]
    assert body["artifacts"]["resources"]["status"] == "invalid"
    assert body["resources"]["metrics"] is None
    if line is not None:
        assert f"linha {line}" in body["artifacts"]["resources"]["reason"]


def test_jsonl_of_unknown_schema_is_not_interpreted(make: Callable[..., Session]) -> None:
    session = make()
    session.records[0]["schema_version"] = 2
    body = session.write().run()["report"]
    assert body["artifacts"]["resources"]["status"] == "unknown_schema"
    assert body["resources"]["metrics"] is None


@pytest.mark.parametrize("mutate,code", [
    (lambda s: s.records[0].update(session_id="11111111-2222-4333-8444-555555555555"), "resources_session_mismatch"),
    (lambda s: s.records[0].update(interval_s=2.0), "resources_interval_mismatch"),
])
def test_header_divergence_from_manifest_is_inconsistent(make: Callable[..., Session],
                                                         mutate: Callable[[Session], None], code: str) -> None:
    session = make()
    mutate(session)
    body = session.write().run()["report"]
    assert body["artifacts"]["resources"]["status"] == "inconsistent"
    assert code in codes({"report": body})


def test_summary_divergent_from_manifest_is_inconsistent(make: Callable[..., Session]) -> None:
    session = make()
    summary = session.summary_record()
    summary["missed"] = 5
    data = session.jsonl_bytes(summary=False) + (json.dumps(summary) + "\n").encode()
    body = session.write(jsonl=data).run()["report"]
    assert body["artifacts"]["resources"]["status"] == "inconsistent"
    assert any(i["code"] == "resources_summary_mismatch" and "missed" in i["detail"] for i in body["inconsistencies"])


def test_tick_count_divergent_from_written_samples_is_inconsistent(make: Callable[..., Session]) -> None:
    session = make()
    data = session.jsonl_bytes()
    session.records = [r for r in session.records if not (r.get("seq") == 3)]
    session.records[-1]["seq"] = 3  # Renumber the final sample so the sequence stays continuous.
    tampered = [json.dumps(r, separators=(",", ":")) for r in session.records]
    tampered.append(data.rstrip(b"\n").split(b"\n")[-1].decode())
    body = session.write(jsonl=("\n".join(tampered) + "\n").encode()).run()["report"]
    assert body["artifacts"]["resources"]["status"] == "inconsistent"
    assert "resources_tick_count_mismatch" in codes({"report": body})


def test_valid_count_per_metric_divergent_is_inconsistent(make: Callable[..., Session]) -> None:
    session = make()
    data = session.jsonl_bytes()
    session.records[1]["metrics"]["video.size_bytes"] = None
    session.records[1]["unavailable"]["video.size_bytes"] = "not_created"
    tampered = [json.dumps(r, separators=(",", ":")) for r in session.records]
    tampered.append(data.rstrip(b"\n").split(b"\n")[-1].decode())
    body = session.write(jsonl=("\n".join(tampered) + "\n").encode()).run()["report"]
    assert any(i["code"] == "resources_valid_count_mismatch" and "video.size_bytes" in i["detail"]
               for i in body["inconsistencies"])


def test_records_after_summary_are_inconsistent(make: Callable[..., Session]) -> None:
    session = make()
    data = session.jsonl_bytes() + b'{"schema_version":1,"kind":"sample","seq":5}\n'
    body = session.write(jsonl=data).run()["report"]
    assert body["artifacts"]["resources"]["status"] == "inconsistent"
    assert "resources_records_after_summary" in codes({"report": body})


def test_unknown_metric_keys_are_ignored_and_counted(make: Callable[..., Session]) -> None:
    session = make()
    for record in session.records[1:]:
        record["metrics"]["/home/alice/custom.metric"] = 1.0
    session.refresh_monitoring()
    body = session.write().run()["report"]
    names = {name for group in body["resources"]["metrics"].values() for name in group}
    assert not any("alice" in name for name in names)
    assert any("não reconhecida" in text for text in body["warnings_and_limitations"])


# ----------------------------------------------------------------------------- determinism and privacy (D5, A03)

def test_repeated_generation_is_deterministic(make: Callable[..., Session]) -> None:
    session = make().write()
    first = session.run()
    first_md = (session.dir / REPORT_MD).read_bytes()
    second = session.run(replace=True)
    assert second["report_digest"] == first["report_digest"]
    assert (session.dir / REPORT_MD).read_bytes() == first_md
    assert second["execution"]["previous_report"] == {"present": True, "valid": True,
                                                      "previous_digest": first["report_digest"],
                                                      "identical_to_previous": True}


def test_no_absolute_host_path_appears_in_reports(make: Callable[..., Session], tmp_path: Path) -> None:
    session = make().write()
    session.run()
    doc, markdown = outputs(session)
    text = json.dumps(doc) + markdown
    assert str(tmp_path) not in text and str(session.storage.root) not in text
    assert "sessions_root" not in doc["report"]["session"]["configuration"]


def test_fictitious_sensitive_values_never_reach_reports_or_cli(make: Callable[..., Session],
                                                               capsys: pytest.CaptureFixture[str]) -> None:
    session = make(state="failed", stop_reason="error")
    session.manifest["configuration"]["monitor"]["name"] = "DP-2 /home/alice/.ssh/id_rsa"
    session.manifest["recording"]["error"] = ("falha em /home/alice/videos/x.mkv password=hunter2 "
                                              "https://alice:pw@example.invalid/x AKIAFAKEFAKEFAKE1234")
    session.manifest["monitoring"]["storage_guard"].update(last_error="token: s3cr3t-token em /home/alice/x",
                                                           failed_checks=1, degraded=True)
    session.manifest["monitoring"]["resources"]["error"] = "Authorization: Bearer abc.def /home/alice/y"
    session.records[0]["host_unavailable"] = "PermissionError: /home/alice/proc password=hunter2"
    session.records[1]["errors"] = [{"source": "psutil", "code": "access_denied",
                                     "detail": "AccessDenied /home/alice/z token=s3cr3t-token"}]
    session.quality["analysis"]["checks"]["integrity"]["reasons"] = ["erro em /home/alice/q password=hunter2"]  # type: ignore[index]
    session.redigest_quality()
    session.write()
    summary = session.summary_record()
    summary["gpu_stop_error"] = "OSError /home/alice/gpu secret=hunter2"
    summary["error"] = session.manifest["monitoring"]["resources"]["error"]
    (session.dir / "resources.jsonl").write_bytes(session.jsonl_bytes(summary=False) + (json.dumps(summary) + "\n").encode())
    assert main(["report", "--root", str(session.storage.root), session.session_id]) == 0
    captured = capsys.readouterr()
    doc, markdown = outputs(session)
    text = json.dumps(doc) + markdown + captured.out + captured.err
    for secret in SECRETS:
        assert secret not in text, secret
    assert doc["report"]["session"]["recording"]["error"]  # Redacted, not dropped silently.
    assert "<redigido>" in doc["report"]["session"]["recording"]["error"]


# ----------------------------------------------------------------------------- Markdown derivation (4.2)

def test_render_markdown_is_pure_and_ignores_execution(make: Callable[..., Session]) -> None:
    session = make().write()
    doc = session.run()
    snapshot = deepcopy(doc)
    first = render_markdown(doc)
    assert doc == snapshot and render_markdown(doc) == first
    altered = deepcopy(doc)
    altered["execution"] = {"anything": "else"}
    assert render_markdown(altered) == first
    assert f"<!-- neuropilot-report-meta: schema=1 session={session.session_id} digest={doc['report_digest']} -->" in first
    assert "not_evaluated" in first


def test_render_markdown_reflects_structured_data(make: Callable[..., Session]) -> None:
    session = make().write()
    doc = session.run()
    changed = deepcopy(doc)
    changed["report"]["quality"]["checks"]["integrity"]["status"] = "failed"
    assert render_markdown(changed) != render_markdown(doc)
    assert "failed" in render_markdown(changed)


def test_render_markdown_escapes_table_breaking_characters(make: Callable[..., Session]) -> None:
    session = make()
    session.quality["analysis"]["checks"]["integrity"]["reasons"] = ["a | b\nc"]  # type: ignore[index]
    session.redigest_quality()
    session.write()
    markdown = render_markdown(session.run())
    assert "a \\| b c" in markdown


def test_render_markdown_rejects_non_report_documents() -> None:
    with pytest.raises(ValueError):
        render_markdown({"schema_version": 1, "kind": "other"})


# ----------------------------------------------------------------------------- persistence and preservation (D3, D4, A02)

def test_sources_are_never_modified(make: Callable[..., Session]) -> None:
    session = make().write()
    before = session.snapshot()
    session.run()
    after = session.snapshot()
    for name, value in before.items():
        assert after[name] == value, name
    manifest = json.loads((session.dir / "manifest.json").read_text())
    assert "report" not in json.dumps(manifest["artifacts"])


@pytest.mark.parametrize("existing", [REPORT_JSON, REPORT_MD])
def test_existing_report_file_requires_replace(make: Callable[..., Session], existing: str) -> None:
    session = make().write()
    (session.dir / existing).write_text("anterior\n")
    with pytest.raises(NeuroPilotError, match="--replace"):
        session.run()
    assert (session.dir / existing).read_text() == "anterior\n"
    other = REPORT_MD if existing == REPORT_JSON else REPORT_JSON
    assert not (session.dir / other).exists()


def test_replace_with_invalid_previous_report_records_it(make: Callable[..., Session]) -> None:
    session = make().write()
    (session.dir / REPORT_JSON).write_text("{broken")
    doc = session.run(replace=True)
    assert doc["execution"]["previous_report"] == {"present": True, "valid": False, "previous_digest": None,
                                                   "identical_to_previous": None}


def _pair(session: Session) -> tuple[bytes, bytes]:
    return (session.dir / REPORT_JSON).read_bytes(), (session.dir / REPORT_MD).read_bytes()


@pytest.mark.parametrize("failing_call", [1, 2])
def test_failure_while_preparing_temporaries_preserves_previous_pair(make: Callable[..., Session],
                                                                    monkeypatch: pytest.MonkeyPatch,
                                                                    failing_call: int) -> None:
    session = make().write()
    session.run()
    previous = _pair(session)
    session.quality = session.build_quality(integrity="failed")
    session.write()
    calls = {"n": 0}
    real = report_module._fsync

    def fsync(descriptor: int) -> None:
        calls["n"] += 1
        if calls["n"] == failing_call:
            raise OSError(errno.ENOSPC, "No space left on device")
        real(descriptor)

    monkeypatch.setattr(report_module, "_fsync", fsync)
    with pytest.raises(OSError, match="No space"):
        session.run(replace=True)
    assert _pair(session) == previous
    assert no_temporaries(session)


def test_failure_on_first_replace_preserves_previous_pair(make: Callable[..., Session],
                                                          monkeypatch: pytest.MonkeyPatch) -> None:
    session = make().write()
    session.run()
    previous = _pair(session)

    def replace(source: Path, target: Path) -> None:
        raise OSError(errno.EIO, "I/O error")

    monkeypatch.setattr(report_module, "_replace_file", replace)
    with pytest.raises(OSError):
        session.run(replace=True)
    assert _pair(session) == previous
    assert no_temporaries(session)


def test_failure_on_second_replace_keeps_canonical_json_and_warns_desync(make: Callable[..., Session],
                                                                        monkeypatch: pytest.MonkeyPatch) -> None:
    session = make().write()
    session.run()
    previous_json, previous_md = _pair(session)
    session.quality = session.build_quality(integrity="failed")
    session.write()
    real = report_module._replace_file

    def replace(source: Path, target: Path) -> None:
        if Path(target).name == REPORT_JSON:
            raise OSError(errno.EIO, "I/O error")
        real(source, target)

    monkeypatch.setattr(report_module, "_replace_file", replace)
    with pytest.raises(NeuroPilotError, match="dessincronizad") as info:
        session.run(replace=True)
    assert isinstance(info.value.__cause__, OSError)
    current_json, current_md = _pair(session)
    assert current_json == previous_json and current_md != previous_md  # No automatic repair (D4).
    assert verify_report_pair(session.dir)["status"] == "mismatch"
    assert no_temporaries(session)


def test_cleanup_failure_keeps_original_exception(make: Callable[..., Session],
                                                  monkeypatch: pytest.MonkeyPatch) -> None:
    session = make().write()

    def fsync(descriptor: int) -> None:
        raise OSError(errno.EIO, "fsync failed")

    def unlink(path: Path) -> None:
        raise PermissionError(errno.EACCES, "cleanup denied", str(path))  # Absolute path in the OSError.

    monkeypatch.setattr(report_module, "_fsync", fsync)
    monkeypatch.setattr(report_module, "_unlink", unlink)
    with pytest.raises(OSError, match="fsync failed") as info:
        session.run()
    notes = getattr(info.value, "__notes__", [])
    assert any("cleanup denied" in note for note in notes)
    assert notes and not any(str(session.storage.root) in note for note in notes)  # No host path in notes (A03).
    assert not (session.dir / REPORT_JSON).exists() and not (session.dir / REPORT_MD).exists()


# ----------------------------------------------------------------------------- interruptions (A01)

def _interrupt(*args: Any, **kwargs: Any) -> None:
    raise KeyboardInterrupt


@pytest.mark.parametrize("phase", ["before_persistence", "replacing_markdown", "markdown_replaced",
                                   "replacing_json"])
def test_interruptions_are_classified_by_persistence_phase(make: Callable[..., Session],
                                                           monkeypatch: pytest.MonkeyPatch, phase: str) -> None:
    session = make().write()
    session.run()
    previous = _pair(session)
    real = report_module._replace_file
    if phase == "before_persistence":
        monkeypatch.setattr(report_module, "_fsync", _interrupt)
    elif phase == "markdown_replaced":
        def checkpoint(name: str) -> None:  # Signal delivered between the two replace calls.
            if name == "markdown_replaced":
                raise KeyboardInterrupt

        monkeypatch.setattr(report_module, "_checkpoint", checkpoint)
    else:
        def replace(source: Path, target: Path) -> None:
            name = Path(target).name
            if phase == "replacing_markdown" and name == REPORT_MD:
                raise KeyboardInterrupt
            if phase == "replacing_json" and name == REPORT_JSON:
                real(source, target)  # Interrupted after the kernel replaced: the outcome is unknown to us.
                raise KeyboardInterrupt
            real(source, target)

        monkeypatch.setattr(report_module, "_replace_file", replace)
    with pytest.raises(ReportInterrupted) as info:
        session.run(replace=True)
    assert isinstance(info.value, KeyboardInterrupt)
    assert info.value.phase == phase
    assert info.value.previous_preserved is (phase == "before_persistence")
    if phase == "before_persistence":
        assert _pair(session) == previous
    assert no_temporaries(session)


@pytest.mark.parametrize("phase,expected", [
    ("before_persistence", "permanecem preservados"),
    ("replacing_markdown", "não pode ser determinado"),
    ("markdown_replaced", "dessincronizado"),
    ("replacing_json", "não pode ser determinado"),
])
def test_cli_interrupt_messages_never_overpromise(make: Callable[..., Session], monkeypatch: pytest.MonkeyPatch,
                                                  capsys: pytest.CaptureFixture[str], phase: str,
                                                  expected: str) -> None:
    session = make().write()

    def fake(root: Any, session_id: str, **kwargs: Any) -> dict[str, Any]:
        raise ReportInterrupted(phase)

    monkeypatch.setattr("neuropilot_local.cli.report_session", fake)
    assert main(["report", "--root", str(session.storage.root), session.session_id]) == 130
    err = capsys.readouterr().err
    assert expected in err
    if phase != "before_persistence":
        assert "nenhum relatório parcial" not in err


def test_plain_keyboard_interrupt_in_cli_is_130_without_false_guarantee(make: Callable[..., Session],
                                                                        monkeypatch: pytest.MonkeyPatch,
                                                                        capsys: pytest.CaptureFixture[str]) -> None:
    session = make().write()
    monkeypatch.setattr("neuropilot_local.cli.report_session", _interrupt)
    assert main(["report", "--root", str(session.storage.root), session.session_id]) == 130
    assert "não pode ser determinado" in capsys.readouterr().err


# ----------------------------------------------------------------------------- verify_report_pair (A05)

def test_pair_state_names_are_documented() -> None:
    assert PAIR_STATES == ("absent", "missing_json", "missing_markdown", "invalid_json", "invalid_markdown",
                           "mismatch", "consistent")


def _verify_cases() -> list[tuple[str, Callable[[Path], None], str]]:
    def remove(name: str) -> Callable[[Path], None]:
        return lambda d: (d / name).unlink()

    def write(name: str, data: bytes) -> Callable[[Path], None]:
        return lambda d: (d / name).write_bytes(data)

    def edit_markdown(d: Path) -> None:
        (d / REPORT_MD).write_text((d / REPORT_MD).read_text() + "\nedição manual\n")

    def tamper_marker(d: Path) -> None:
        text = (d / REPORT_MD).read_text()
        (d / REPORT_MD).write_text(text.replace("digest=sha256:", "digest=sha256:0", 1))

    def tamper_json_digest(d: Path) -> None:
        doc = json.loads((d / REPORT_JSON).read_text())
        doc["report"]["experimental_evaluation"] = "passed"
        (d / REPORT_JSON).write_text(json.dumps(doc))

    def drop_both(d: Path) -> None:
        (d / REPORT_JSON).unlink()
        (d / REPORT_MD).unlink()

    def symlink_json(d: Path) -> None:
        target = d / "elsewhere.json"
        (d / REPORT_JSON).rename(target)
        (d / REPORT_JSON).symlink_to(target)

    return [
        ("intact", lambda d: None, "consistent"),
        ("both_absent", drop_both, "absent"),
        ("json_absent", remove(REPORT_JSON), "missing_json"),
        ("md_absent", remove(REPORT_MD), "missing_markdown"),
        ("json_malformed", write(REPORT_JSON, b"{"), "invalid_json"),
        ("json_digest", tamper_json_digest, "invalid_json"),
        ("json_symlink", symlink_json, "invalid_json"),
        ("md_not_utf8", write(REPORT_MD, b"\xff\xfe"), "invalid_markdown"),
        ("md_without_marker", write(REPORT_MD, b"# texto sem marcador\n"), "invalid_markdown"),
        ("md_edited", edit_markdown, "mismatch"),
        ("md_marker", tamper_marker, "mismatch"),
    ]


@pytest.mark.parametrize("label,mutate,expected", _verify_cases(), ids=[c[0] for c in _verify_cases()])
def test_verify_report_pair_classifies_every_state_read_only(make: Callable[..., Session], label: str,
                                                            mutate: Callable[[Path], None], expected: str) -> None:
    session = make().write()
    session.run()
    mutate(session.dir)
    before = session.snapshot()
    links = sorted(p.name for p in session.dir.iterdir() if p.is_symlink())
    result = verify_report_pair(session.dir)
    assert result["status"] == expected and result["status"] in PAIR_STATES
    assert isinstance(result["reason"], (str, type(None)))
    assert session.snapshot() == before  # Read-only: no repair, no rewrite.
    assert sorted(p.name for p in session.dir.iterdir() if p.is_symlink()) == links


# ----------------------------------------------------------------------------- security and limits (A04)

def test_symlinked_quality_is_a_security_refusal(make: Callable[..., Session], tmp_path: Path) -> None:
    session = make().write()
    outside = tmp_path / "outside.json"
    outside.write_text(json.dumps(session.quality))
    (session.dir / "quality.json").unlink()
    (session.dir / "quality.json").symlink_to(outside)
    with pytest.raises(ValidationError):
        session.run()
    assert not (session.dir / REPORT_JSON).exists()


def test_symlinked_resources_is_a_security_refusal(make: Callable[..., Session], tmp_path: Path) -> None:
    session = make().write()
    outside = tmp_path / "outside.jsonl"
    outside.write_bytes(session.jsonl_bytes())
    (session.dir / "resources.jsonl").unlink()
    (session.dir / "resources.jsonl").symlink_to(outside)
    with pytest.raises(ValidationError):
        session.run()


@pytest.mark.parametrize("name", [REPORT_JSON, REPORT_MD])
def test_symlinked_previous_report_is_refused_even_with_replace(make: Callable[..., Session], tmp_path: Path,
                                                                name: str) -> None:
    session = make().write()
    outside = tmp_path / "victim.txt"
    outside.write_text("não tocar\n")
    (session.dir / name).symlink_to(outside)
    with pytest.raises(ValidationError):
        session.run(replace=True)
    assert outside.read_text() == "não tocar\n" and (session.dir / name).is_symlink()


def test_symlinked_lock_is_not_masked_as_concurrency(make: Callable[..., Session], tmp_path: Path) -> None:
    session = make().write()
    (session.storage.root / ".recording.lock").symlink_to(tmp_path / "lock-target")
    with pytest.raises(ValidationError) as info:
        session.run()
    assert "ocupada" not in str(info.value)


def test_active_lock_refuses_generation(make: Callable[..., Session]) -> None:
    session = make().write()
    with recording_lock(session.storage.root):
        with pytest.raises(NeuroPilotError, match="ocupada"):
            session.run()
    assert not (session.dir / REPORT_JSON).exists()


@pytest.mark.parametrize("name", ["quality.json", "resources.jsonl"])
@pytest.mark.parametrize("kind", ["directory", "fifo"])
def test_non_regular_sources_are_refused_without_blocking(make: Callable[..., Session], name: str, kind: str) -> None:
    session = make().write()
    (session.dir / name).unlink()
    if kind == "directory":
        (session.dir / name).mkdir()
    else:
        os.mkfifo(session.dir / name)  # A blocking open would hang this test; O_NONBLOCK must prevent it.
    with pytest.raises(ValidationError, match="regular"):
        session.run()


@pytest.mark.parametrize("field,value", [("max_quality_bytes", 0), ("max_resources_bytes", -1),
                                         ("max_resources_lines", True), ("max_line_bytes", 1.5),
                                         ("max_previous_report_bytes", "64")])
def test_report_options_are_validated(field: str, value: Any) -> None:
    with pytest.raises(ValidationError):
        ReportOptions(**{field: value})


def test_report_options_defaults_match_authorization() -> None:
    options = ReportOptions()
    assert (options.max_quality_bytes, options.max_resources_bytes, options.max_resources_lines,
            options.max_line_bytes, options.max_previous_report_bytes) == (64 * MIB, 128 * MIB, 200_000, MIB,
                                                                          64 * MIB)


def _limit_case(session: Session) -> dict[str, tuple[int, int]]:
    quality_size = (session.dir / "quality.json").stat().st_size
    data = (session.dir / "resources.jsonl").read_bytes()
    lines = data.count(b"\n")
    longest = max(len(line) + 1 for line in data.split(b"\n")[:-1])
    return {"max_quality_bytes": (quality_size, quality_size - 1),
            "max_resources_bytes": (len(data), len(data) - 1),
            "max_resources_lines": (lines, lines - 1),
            "max_line_bytes": (longest, longest - 1)}


@pytest.mark.parametrize("field", ["max_quality_bytes", "max_resources_bytes", "max_resources_lines",
                                   "max_line_bytes"])
def test_read_limits_are_exact_boundaries_and_preserve_previous(make: Callable[..., Session], field: str) -> None:
    session = make().write()
    session.run()
    previous = _pair(session)
    allowed, refused = _limit_case(session)[field]
    base = {"max_line_bytes": MIB, "max_resources_bytes": 128 * MIB}
    if field == "max_resources_bytes":
        base["max_line_bytes"] = min(MIB, allowed)
    session.run(replace=True, options=ReportOptions(**{**base, field: allowed}))
    accepted = _pair(session)
    assert verify_report_pair(session.dir)["status"] == "consistent"
    with pytest.raises(NeuroPilotError, match="limite"):
        session.run(replace=True, options=ReportOptions(**{**base, field: refused}))
    assert _pair(session) == accepted
    assert previous[0] != b""


def test_previous_report_over_limit_is_refused_and_preserved(make: Callable[..., Session]) -> None:
    session = make().write()
    session.run()
    previous = _pair(session)
    with pytest.raises(NeuroPilotError, match="limite"):
        session.run(replace=True, options=ReportOptions(max_previous_report_bytes=10))
    assert _pair(session) == previous


def test_capped_reader_enforces_limit_during_actual_read() -> None:
    """The cap holds on the bytes really read, independently of any stat size (e.g. a growing file)."""
    read_fd, write_fd = os.pipe()
    try:
        os.write(write_fd, b"x" * 100)
        os.close(write_fd)
        write_fd = -1
        with pytest.raises(NeuroPilotError, match="limite"):
            report_module._read_capped(read_fd, 64, "teste")
    finally:
        os.close(read_fd)
        if write_fd >= 0:
            os.close(write_fd)
    read_fd, write_fd = os.pipe()
    try:
        os.write(write_fd, b"y" * 64)
        os.close(write_fd)
        assert report_module._read_capped(read_fd, 64, "teste") == b"y" * 64
    finally:
        os.close(read_fd)


# ----------------------------------------------------------------------------- CLI (6)

def test_cli_success_prints_compact_summary(make: Callable[..., Session], capsys: pytest.CaptureFixture[str]) -> None:
    session = make().write()
    assert main(["report", "--root", str(session.storage.root), session.session_id]) == 0
    captured = capsys.readouterr()
    out = json.loads(captured.out)
    doc, _ = outputs(session)
    assert out == {"session_id": session.session_id, "report_files": [REPORT_JSON, REPORT_MD],
                   "report_digest": doc["report_digest"],
                   "artifacts": {"manifest": "present_valid", "quality": "present_valid",
                                 "resources": "present_valid"},
                   "inconsistencies_count": 0, "experimental_evaluation": "not_evaluated"}
    assert captured.err == ""


def test_cli_warns_about_missing_or_inconsistent_artifacts(make: Callable[..., Session],
                                                           capsys: pytest.CaptureFixture[str]) -> None:
    session = make()
    session.quality = None
    session.write(summary=False)
    assert main(["report", "--root", str(session.storage.root), session.session_id]) == 0
    err = capsys.readouterr().err
    assert "Aviso:" in err and "quality=absent" in err and "inconsistência" in err


def test_cli_existing_report_without_replace_is_exit_1(make: Callable[..., Session],
                                                       capsys: pytest.CaptureFixture[str]) -> None:
    session = make().write()
    root = str(session.storage.root)
    assert main(["report", "--root", root, session.session_id]) == 0
    capsys.readouterr()
    assert main(["report", "--root", root, session.session_id]) == 1
    assert "--replace" in capsys.readouterr().err
    assert main(["report", "--root", root, session.session_id, "--replace"]) == 0


@pytest.mark.parametrize("root", ["", "   ", "a\x00b"])
def test_cli_rejects_invalid_root_text(make: Callable[..., Session], root: str,
                                       capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["report", "--root", root, "0b7c8c1e-2f4e-4c1d-9a51-2f7a6f2d3c11"]) == 1
    assert capsys.readouterr().err.startswith("Erro:")


def test_cli_syntax_error_is_exit_2(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as info:
        main(["report", "0b7c8c1e-2f4e-4c1d-9a51-2f7a6f2d3c11"])
    assert info.value.code == 2


def test_cli_help_documents_codes_and_semantics(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as info:
        main(["report", "--help"])
    assert info.value.code == 0
    text = " ".join(capsys.readouterr().out.split())
    for token in ("report.json", "report.md", "not_evaluated", "0", "1", "2", "130", "--replace"):
        assert token in text
