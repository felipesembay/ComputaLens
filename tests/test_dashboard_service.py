"""I5a: read-only query layer of the local dashboard (dashboard_service + dashboard_schemas).

Synthetic only: sessions, quality.json, resources.jsonl and report pairs are built in tmp_path with the I4b
fixtures (``test_report.Session``) and the real Report Builder. No FFmpeg/FFprobe, sensors, display or network.
Sensitive strings are fictitious and exist only to prove they never reach a dashboard response (A02).
"""

import hashlib
import json
import os
import stat
from pathlib import Path
from typing import Any, Callable

import pytest

pytest.importorskip("pydantic")

import neuropilot_local
from neuropilot_local import dashboard_schemas as schemas
from neuropilot_local.config import Configuration
from neuropilot_local.dashboard_service import DashboardError, DashboardLimits, DashboardService, parse_range
from neuropilot_local.errors import NeuroPilotError
from neuropilot_local.quality import analysis_digest
from neuropilot_local.report import REPORT_JSON, REPORT_MD, render_markdown
from test_report import Session

SECRETS = ("hunter2", "s3cr3t-token", "/home/alice", "alice:pw@", "AKIAFAKEFAKEFAKE1234", "abc.def")
MIB = 1024**2


@pytest.fixture(autouse=True)
def forbid_tools_and_sensors(monkeypatch: pytest.MonkeyPatch) -> None:
    """The dashboard only reads persisted files: no PATH lookup, subprocess, disk usage or sensors."""
    monkeypatch.setattr("shutil.which", lambda name: pytest.fail(f"unexpected PATH lookup: {name}"))
    monkeypatch.setattr("shutil.disk_usage", lambda path: pytest.fail("unexpected disk_usage"))
    monkeypatch.setattr("subprocess.run", lambda *a, **k: pytest.fail("unexpected subprocess.run"))


# ----------------------------------------------------------------------------- synthetic helpers

@pytest.fixture
def make(config: Configuration) -> Callable[..., Session]:
    return lambda **kwargs: Session(config, **kwargs)


@pytest.fixture
def root(config: Configuration) -> Path:
    config.sessions_root.mkdir(parents=True, exist_ok=True)
    return config.sessions_root


def reported(session: Session) -> Session:
    session.write()
    session.run()
    return session


def load_report(session: Session) -> dict[str, Any]:
    return json.loads((session.dir / REPORT_JSON).read_text(encoding="utf-8"))


def rewrite_report(session: Session, document: dict[str, Any]) -> None:
    """Persist a *consistent* pair for an edited body: recomputed digest, re-rendered Markdown and hash."""
    document["report_digest"] = analysis_digest(document["report"])
    markdown = render_markdown(document).encode("utf-8")
    document["execution"]["outputs"]["markdown_sha256"] = "sha256:" + hashlib.sha256(markdown).hexdigest()
    (session.dir / REPORT_JSON).write_text(json.dumps(document, indent=2), encoding="utf-8")
    (session.dir / REPORT_MD).write_bytes(markdown)


def tree_snapshot(base: Path) -> dict[str, tuple[str, bytes | None, int]]:
    """Every entry under ``base`` (links not followed): kind, content of regular files and mtime_ns."""
    result: dict[str, tuple[str, bytes | None, int]] = {}
    for directory, dirs, files in os.walk(base, followlinks=False):
        for name in dirs + files:
            path = Path(directory) / name
            info = path.lstat()
            kind = "link" if stat.S_ISLNK(info.st_mode) else "dir" if stat.S_ISDIR(info.st_mode) else "file"
            content = path.read_bytes() if kind == "file" and stat.S_ISREG(info.st_mode) else None
            result[str(path.relative_to(base))] = (kind, content, info.st_mtime_ns)
    return result


def dumps(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False)


# ----------------------------------------------------------------------------- root and catalog

def test_root_must_exist_and_is_never_created(tmp_path: Path) -> None:
    missing = tmp_path / "missing-root"
    with pytest.raises(NeuroPilotError):
        DashboardService(missing)
    assert not missing.exists()
    target = tmp_path / "file"
    target.write_text("x")
    with pytest.raises(NeuroPilotError):
        DashboardService(target)


def test_symlinked_root_is_refused(tmp_path: Path) -> None:
    real = tmp_path / "real"
    real.mkdir()
    (tmp_path / "link").symlink_to(real)
    with pytest.raises(NeuroPilotError):
        DashboardService(tmp_path / "link")


def test_empty_catalog(root: Path) -> None:
    service = DashboardService(root)
    page = service.sessions()
    assert page["items"] == [] and page["total"] == 0 and page["has_more"] is False
    assert page["catalog_truncated"] is False and page["experimental_evaluation"] == "not_evaluated"
    overview = service.overview()
    assert overview["total_entries"] == 0 and overview["valid_entries"] == 0 and overview["invalid_entries"] == 0
    schemas.SessionPage.model_validate(page)
    schemas.Overview.model_validate(overview)


def test_catalog_lists_v1_v2_v3_manifests(make: Callable[..., Session], root: Path) -> None:
    v1 = make(schema=1).write()
    v2 = make(schema=2).write()
    v3 = make(schema=3, state="failed", stop_reason="error").write()
    page = DashboardService(root).sessions()
    by_id = {item["session_id"]: item for item in page["items"]}
    assert by_id[v1.session_id]["manifest_schema_version"] == 1 and by_id[v1.session_id]["state"] == "created"
    assert by_id[v1.session_id]["stop_reason"] is None
    assert by_id[v2.session_id]["manifest_schema_version"] == 2 and by_id[v2.session_id]["state"] == "completed"
    assert by_id[v3.session_id]["state"] == "failed" and by_id[v3.session_id]["stop_reason"] == "error"
    assert all(item["status"] == "valid" and item["report_pair_status"] == "absent" for item in page["items"])
    assert [item["session_id"] for item in page["items"]] == sorted(by_id)  # Deterministic order.
    schemas.SessionPage.model_validate(page)


def test_invalid_entries_are_flagged_without_interrupting_listing(make: Callable[..., Session], root: Path,
                                                                  tmp_path: Path) -> None:
    good = make().write()
    (root / "not-a-uuid").mkdir()
    empty = root / "00000000-0000-4000-8000-000000000001"
    empty.mkdir()
    corrupt = root / "00000000-0000-4000-8000-000000000002"
    corrupt.mkdir()
    (corrupt / "manifest.json").write_text("{not json", encoding="utf-8")
    outside = tmp_path / "outside"
    outside.mkdir()
    (root / "00000000-0000-4000-8000-000000000003").symlink_to(outside)
    (root / "stray-file.txt").write_text("ignored")
    page = DashboardService(root).sessions()
    statuses = {item["session_id"]: item["status"] for item in page["items"]}
    assert statuses[good.session_id] == "valid"
    for name in ("not-a-uuid", empty.name, corrupt.name, "00000000-0000-4000-8000-000000000003"):
        assert statuses[name] == "invalid"
    assert "stray-file.txt" not in statuses
    invalid = [item for item in page["items"] if item["status"] == "invalid"]
    assert all(item["error"] and item["state"] is None and item["report_pair_status"] is None for item in invalid)
    assert str(root) not in dumps(page) and str(tmp_path) not in dumps(page)


def test_unsafe_entry_names_are_sanitized(root: Path) -> None:
    (root / "token=s3cr3t-token").mkdir()
    page = DashboardService(root).sessions()
    assert "s3cr3t-token" not in dumps(page)
    assert page["items"][0]["status"] == "invalid"


# ----------------------------------------------------------------------------- pagination and filters (A06)

def test_pagination_is_deterministic(make: Callable[..., Session], root: Path) -> None:
    ids = sorted(make().write().session_id for _ in range(5))
    service = DashboardService(root)
    first = service.sessions(limit=2, offset=0)
    second = service.sessions(limit=2, offset=2)
    last = service.sessions(limit=2, offset=4)
    assert [i["session_id"] for i in first["items"] + second["items"] + last["items"]] == ids
    assert first["total"] == 5 and first["has_more"] is True and last["has_more"] is False
    assert service.sessions(offset=10)["items"] == []
    assert service.sessions()["limit"] == 50


@pytest.mark.parametrize("kwargs", [{"limit": 0}, {"limit": 201}, {"offset": -1}, {"state": "running"},
                                    {"report_status": "weird"}, {"search": "../etc"}, {"search": "Z" * 3},
                                    {"search": "a" * 37}])
def test_invalid_query_parameters_are_rejected(root: Path, kwargs: dict[str, Any]) -> None:
    with pytest.raises(DashboardError) as info:
        DashboardService(root).sessions(**kwargs)
    assert info.value.code == "invalid_parameter" and info.value.http_status == 400


def test_filters(make: Callable[..., Session], root: Path) -> None:
    done = reported(make())
    failed = make(schema=3, state="failed", stop_reason="error").write()
    (root / "bad").mkdir()
    service = DashboardService(root)
    assert [i["session_id"] for i in service.sessions(state="failed")["items"]] == [failed.session_id]
    assert [i["session_id"] for i in service.sessions(state="invalid")["items"]] == ["bad"]
    assert [i["session_id"] for i in service.sessions(report_status="consistent")["items"]] == [done.session_id]
    assert [i["session_id"] for i in service.sessions(search=done.session_id[:8])["items"]] == [done.session_id]
    assert service.sessions(state="failed")["total"] == 1


def test_catalog_entry_limit_truncates_and_flags(make: Callable[..., Session], root: Path) -> None:
    ids = sorted(make().write().session_id for _ in range(3))
    service = DashboardService(root, limits=DashboardLimits(max_catalog_entries=2))
    page = service.sessions()
    assert [i["session_id"] for i in page["items"]] == ids[:2]
    assert page["catalog_truncated"] is True and page["total"] == 2
    overview = service.overview()
    assert overview["catalog_truncated"] is True and overview["total_entries"] == 2
    assert overview["max_catalog_entries"] == 2


@pytest.mark.parametrize("field", ["manifest_read_bytes", "report_read_bytes", "max_catalog_entries",
                                   "max_response_bytes", "default_limit", "max_limit"])
def test_limits_must_be_positive_integers(field: str) -> None:
    with pytest.raises(NeuroPilotError):
        DashboardLimits(**{field: 0})
    with pytest.raises(NeuroPilotError):
        DashboardLimits(**{field: True})


def test_default_limit_cannot_exceed_max_limit() -> None:
    with pytest.raises(NeuroPilotError):
        DashboardLimits(default_limit=300, max_limit=200)


# ----------------------------------------------------------------------------- read limits (A06, I4B-06)

def test_manifest_above_read_limit_is_invalid_entry(make: Callable[..., Session], root: Path) -> None:
    session = make().write()
    size = (session.dir / "manifest.json").stat().st_size
    service = DashboardService(root, limits=DashboardLimits(manifest_read_bytes=size - 1))
    item = service.sessions()["items"][0]
    assert item["status"] == "invalid" and "limite" in item["error"]
    detail = service.session_detail(session.session_id)
    assert detail["status"] == "invalid" and detail["manifest"] is None


def test_report_above_read_limit_is_not_projected(make: Callable[..., Session], root: Path) -> None:
    session = reported(make())
    size = (session.dir / REPORT_JSON).stat().st_size
    detail = DashboardService(root, limits=DashboardLimits(report_read_bytes=size - 1)).session_detail(
        session.session_id)
    assert detail["report_pair"]["status"] == "invalid_json"
    assert detail["report_projection"] is None and detail["fallback_note"]
    assert detail["manifest"]["session_id"] == session.session_id


# ----------------------------------------------------------------------------- session detail and Q3 fallback

def test_detail_rejects_invalid_id_and_reports_absent_session(root: Path) -> None:
    service = DashboardService(root)
    for bad in ("../etc", "not-a-uuid", "00000000-0000-1000-8000-000000000000", "", "A" * 36):
        with pytest.raises(DashboardError) as info:
            service.session_detail(bad)
        assert info.value.code == "invalid_session_id" and info.value.http_status == 400
    with pytest.raises(DashboardError) as info:
        service.session_detail("00000000-0000-4000-8000-000000000009")
    assert info.value.code == "session_not_found" and info.value.http_status == 404


def test_detail_without_report_falls_back_to_safe_metadata(make: Callable[..., Session], root: Path) -> None:
    session = make().write()
    detail = DashboardService(root).session_detail(session.session_id)
    schemas.SessionDetail.model_validate(detail)
    assert detail["status"] == "valid" and detail["report_pair"] == {"status": "absent",
                                                                       "reason": "nenhum relatório presente"}
    assert detail["report_projection"] is None
    assert "report" in detail["fallback_note"] and detail["report_unavailable_reason"]
    manifest = detail["manifest"]
    assert manifest["session_id"] == session.session_id and manifest["manifest_schema_version"] == 3
    assert "sessions_root" not in manifest["configuration"] and str(root) not in dumps(detail)
    assert manifest["monitoring"]["resources"]["status"] == "complete"
    assert detail["artifacts_availability"]["quality"]["status"] == "present"
    assert detail["artifacts_availability"]["resources"]["status"] == "present"
    assert detail["artifacts_availability"]["video"]["status"] == "present"
    assert detail["experimental_evaluation"] == "not_evaluated"


def test_detail_of_v1_manifest(make: Callable[..., Session], root: Path) -> None:
    session = make(schema=1).write()
    detail = DashboardService(root).session_detail(session.session_id)
    schemas.SessionDetail.model_validate(detail)
    assert detail["manifest"]["recording"] is None and detail["manifest"]["monitoring"] is None
    assert detail["artifacts_availability"]["video"]["status"] == "absent"
    assert detail["media_info"]["present"] is False and detail["media_info"]["playable_allowed"] is False


def test_detail_of_invalid_session_directory(root: Path) -> None:
    corrupt = root / "00000000-0000-4000-8000-000000000002"
    corrupt.mkdir()
    (corrupt / "manifest.json").write_text("[]", encoding="utf-8")
    detail = DashboardService(root).session_detail(corrupt.name)
    schemas.SessionDetail.model_validate(detail)
    assert detail["status"] == "invalid" and detail["error"] and detail["manifest"] is None
    assert detail["report_projection"] is None


def test_consistent_report_is_projected(make: Callable[..., Session], root: Path) -> None:
    session = reported(make())
    body = load_report(session)["report"]
    detail = DashboardService(root).session_detail(session.session_id)
    schemas.SessionDetail.model_validate(detail)
    assert detail["report_pair"]["status"] == "consistent"
    projection = detail["report_projection"]
    assert projection is not None and detail["fallback_note"] is None
    # The allowlist mirrors every field the Report Builder emits; nulls stay null (never 0).
    for section in ("provenance", "artifacts", "quality", "resources", "storage", "missing_information",
                    "inconsistencies", "warnings_and_limitations"):
        assert projection[section] == body[section], section
    assert projection["report_digest"] == load_report(session)["report_digest"]
    assert projection["projection_notes"] == []
    assert projection["experimental_evaluation"] == "not_evaluated"
    assert projection["resources"]["final_sample"]["present"] is True
    assert set(projection["resources"]["metrics"]) == {"host_global", "neuropilot_tree", "video_growth"}


def test_projection_preserves_null_values(make: Callable[..., Session], root: Path) -> None:
    session = reported(make())
    projection = DashboardService(root).session_detail(session.session_id)["report_projection"]
    gpu = projection["resources"]["metrics"]["host_global"]["gpu0.util_percent"]
    assert gpu["valid_samples"] == 0 and gpu["availability"] == 0.0
    assert projection["storage"]["observed"]["storage_guard"]["longest_gap_seconds"] is None
    assert projection["resources"]["gpu"]["unavailable_reason"] is None


def test_invalid_report_json_is_not_projected(make: Callable[..., Session], root: Path) -> None:
    session = reported(make())
    (session.dir / REPORT_JSON).write_text('{"schema_version": 1, "report": {}}', encoding="utf-8")
    detail = DashboardService(root).session_detail(session.session_id)
    assert detail["report_pair"]["status"] == "invalid_json" and detail["report_projection"] is None


def test_mismatched_pair_is_not_projected(make: Callable[..., Session], root: Path) -> None:
    session = reported(make())
    with (session.dir / REPORT_MD).open("a", encoding="utf-8") as stream:
        stream.write("edited\n")
    detail = DashboardService(root).session_detail(session.session_id)
    assert detail["report_pair"]["status"] == "mismatch" and detail["report_projection"] is None


def test_missing_markdown_is_not_projected(make: Callable[..., Session], root: Path) -> None:
    session = reported(make())
    (session.dir / REPORT_MD).unlink()
    detail = DashboardService(root).session_detail(session.session_id)
    assert detail["report_pair"]["status"] == "missing_markdown" and detail["report_projection"] is None


def test_report_of_another_session_is_inconsistent(make: Callable[..., Session], root: Path) -> None:
    first, second = reported(make()), reported(make())
    for name in (REPORT_JSON, REPORT_MD):
        (second.dir / name).write_bytes((first.dir / name).read_bytes())
    detail = DashboardService(root).session_detail(second.session_id)
    assert detail["report_projection"] is None
    assert "sessão" in detail["report_unavailable_reason"]


def test_projection_drops_non_allowlisted_fields_and_sanitizes_text(make: Callable[..., Session],
                                                                     root: Path) -> None:
    session = reported(make())
    document = load_report(session)
    body = document["report"]
    body["private_dump"] = {"password": "hunter2"}
    body["quality"]["summary"]["source"]["path"] = "/home/alice/recording.mkv"
    body["resources"]["sampling"]["error"] = "Bearer abc.def em /home/alice/x"
    entry = dict(body["resources"]["metrics"]["host_global"]["cpu.global.percent_total"])
    body["resources"]["metrics"]["host_global"]["password=hunter2"] = entry  # Not a known metric name.
    body["missing_information"].append({"area": "x", "field": "y", "reason": "token=s3cr3t-token",
                                        "extra": "AKIAFAKEFAKEFAKE1234"})
    body["inconsistencies"].append({"code": "c", "sources": ["https://alice:pw@example.invalid/x"],
                                    "detail": "secret: hunter2"})
    document["execution"]["limits"]["private"] = "/home/alice"
    rewrite_report(session, document)
    detail = DashboardService(root).session_detail(session.session_id)
    assert detail["report_pair"]["status"] == "consistent"
    projection = detail["report_projection"]
    assert projection is not None
    text = dumps(detail)
    for secret in SECRETS:
        assert secret not in text, secret
    assert "private_dump" not in text and "path" not in projection["quality"]["summary"]["source"]
    assert projection["projection_notes"]  # Ignored fields are counted, never copied.
    assert projection["missing_information"][-1] == {"area": "x", "field": "y", "reason": "token=<redigido>"}


def test_untrusted_report_types_are_not_promoted(make: Callable[..., Session], root: Path) -> None:
    session = reported(make())
    document = load_report(session)
    body = document["report"]
    body["storage"]["configured"]["reserve_bytes"] = {"nested": ["deep"]}
    body["artifacts"]["quality"]["reason"] = ["x", {"nested": 1}]
    body["warnings_and_limitations"].append(42)
    rewrite_report(session, document)  # Still renders: the pair stays consistent despite the odd types.
    detail = DashboardService(root).session_detail(session.session_id)
    assert detail["report_pair"]["status"] == "consistent"
    projection = detail["report_projection"]
    assert projection["storage"]["configured"]["reserve_bytes"] is None
    assert projection["artifacts"]["quality"]["reason"] is None
    assert 42 not in projection["warnings_and_limitations"]
    assert projection["warnings_and_limitations"] == body["warnings_and_limitations"][:-1]
    assert projection["projection_notes"]


def test_manifest_secrets_never_reach_responses(make: Callable[..., Session], root: Path) -> None:
    session = make(schema=3, state="failed", stop_reason="error")
    session.manifest["recording"]["error"] = "FFmpeg falhou em /home/alice/x com password=hunter2"
    session.write()
    service = DashboardService(root)
    text = dumps([service.sessions(), service.overview(), service.session_detail(session.session_id),
                  service.about(), service.health()])
    for secret in SECRETS:
        assert secret not in text, secret
    assert str(root) not in text and "sessions_root" not in text
    assert service.session_detail(session.session_id)["manifest"]["recording"]["error"].startswith("FFmpeg falhou")


# ----------------------------------------------------------------------------- scope: no new analysis (Q4, A03)

def test_quality_and_resources_are_never_read(make: Callable[..., Session], root: Path) -> None:
    session = reported(make())
    for name in ("quality.json", "resources.jsonl"):
        (session.dir / name).chmod(0)
    try:
        detail = DashboardService(root).session_detail(session.session_id)
    finally:
        for name in ("quality.json", "resources.jsonl"):
            (session.dir / name).chmod(0o600)
    assert detail["report_projection"] is not None
    assert detail["artifacts_availability"]["quality"]["status"] == "present"
    assert detail["artifacts_availability"]["resources"]["status"] == "present"


def test_artifact_availability_flags_unsafe_entries(make: Callable[..., Session], root: Path,
                                                    tmp_path: Path) -> None:
    session = make().write()
    (session.dir / "quality.json").unlink()
    (session.dir / "quality.json").symlink_to(tmp_path / "elsewhere")
    (session.dir / "resources.jsonl").unlink()
    detail = DashboardService(root).session_detail(session.session_id)
    assert detail["artifacts_availability"]["quality"]["status"] == "unsafe"
    assert detail["artifacts_availability"]["resources"]["status"] == "absent"
    assert str(tmp_path) not in dumps(detail)


# ----------------------------------------------------------------------------- overview

def test_overview_counts_states_pairs_and_technical_verdicts(make: Callable[..., Session], root: Path) -> None:
    reported(make())
    failing = make()
    failing.quality = failing.build_quality(integrity="failed", conformance="inconclusive")
    reported(failing)
    make(schema=1).write()
    (root / "bad").mkdir()
    overview = DashboardService(root).overview()
    schemas.Overview.model_validate(overview)
    assert overview["total_entries"] == 4 and overview["valid_entries"] == 3 and overview["invalid_entries"] == 1
    assert overview["by_state"]["completed"] == 2 and overview["by_state"]["created"] == 1
    assert overview["by_state"]["invalid"] == 1
    assert overview["report_pair"]["consistent"] == 2 and overview["report_pair"]["absent"] == 1
    assert overview["reports_considered"] == 2
    verdicts = overview["technical_verdicts"]
    assert verdicts["integrity"] == {"passed": 1, "failed": 1, "inconclusive": 0, "unavailable": 0}
    assert verdicts["conformance"]["inconclusive"] == 1
    assert overview["technical_integrity_only"] is True and overview["experimental_evaluation"] == "not_evaluated"


# ----------------------------------------------------------------------------- health, about, version (A05)

def test_health_and_about_use_dynamic_version(root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    service = DashboardService(root)
    assert service.health() == {"status": "ok", "read_only": True, "version": neuropilot_local.__version__,
                                "experimental_evaluation": "not_evaluated"}
    monkeypatch.setattr(neuropilot_local, "__version__", "9.9.9-synthetic")
    assert service.health()["version"] == "9.9.9-synthetic"
    assert service.about()["version"] == "9.9.9-synthetic"


def test_about_distinguishes_limits_and_documents_limitations(root: Path) -> None:
    about = DashboardService(root, limits=DashboardLimits(max_catalog_entries=7)).about()
    schemas.About.model_validate(about)
    limits = about["limits"]
    assert set(limits) == {"read_limits", "catalog_limits", "response_limits", "pagination"}
    assert limits["catalog_limits"]["max_catalog_entries"] == 7
    assert limits["read_limits"]["manifest_json_bytes"] == 64 * MIB
    assert limits["pagination"]["default_limit"] == 50 and limits["pagination"]["max_limit"] == 200
    assert "não limita" in limits["pagination"]["note"]
    joined = " ".join(about["known_limitations"])
    assert "I4B-06" in joined and "MKV" in joined
    assert about["schemas"]["manifest"] == [1, 2, 3] and about["experimental_evaluation"] == "not_evaluated"


# ----------------------------------------------------------------------------- media (A04)

def test_media_of_final_session_is_opened_read_only(make: Callable[..., Session], root: Path) -> None:
    session = make().write()
    service = DashboardService(root)
    info = service.session_detail(session.session_id)["media_info"]
    assert info["present"] is True and info["playable_allowed"] is True and info["artifact_name"] == "recording.mkv"
    assert info["media_type"] == "video/x-matroska" and "não" in info["compatibility_note"]
    with service.open_media(session.session_id) as media:
        assert media.size == (session.dir / "recording.mkv").stat().st_size
        assert media.media_type == "video/x-matroska" and media.filename == "recording.mkv"
        assert b"".join(media.iter_range(0, media.size - 1)) == (session.dir / "recording.mkv").read_bytes()
        assert b"".join(media.iter_range(2, 5)) == (session.dir / "recording.mkv").read_bytes()[2:6]


def test_media_of_active_session_is_refused(make: Callable[..., Session], root: Path) -> None:
    session = make(state="recording").write()
    service = DashboardService(root)
    assert service.session_detail(session.session_id)["media_info"]["playable_allowed"] is False
    with pytest.raises(DashboardError) as info:
        service.open_media(session.session_id)
    assert info.value.code == "session_active" and info.value.http_status == 409


def test_media_unavailable_cases(make: Callable[..., Session], root: Path) -> None:
    service = DashboardService(root)
    v1 = make(schema=1).write()
    with pytest.raises(DashboardError) as info:
        service.open_media(v1.session_id)
    assert info.value.code == "media_not_available"
    fifo = make().write()
    (fifo.dir / "recording.mkv").unlink()
    os.mkfifo(fifo.dir / "recording.mkv")
    with pytest.raises(DashboardError) as info:
        service.open_media(fifo.session_id)
    assert info.value.code == "media_not_available"
    missing = make().write()
    (missing.dir / "recording.mkv").unlink()
    with pytest.raises(DashboardError) as info:
        service.open_media(missing.session_id)
    assert info.value.code == "media_not_available"
    with pytest.raises(DashboardError) as info:
        service.open_media("../../etc/passwd")
    assert info.value.code == "invalid_session_id"


def test_media_with_unsupported_container_is_not_served(make: Callable[..., Session], root: Path) -> None:
    session = make()
    session.manifest["artifacts"]["video"] = "recording.bin"
    session.write()
    (session.dir / "recording.bin").write_bytes(b"x")
    with pytest.raises(DashboardError) as info:
        DashboardService(root).open_media(session.session_id)
    assert info.value.code == "media_not_available"


@pytest.mark.parametrize(("header", "expected"), [
    (None, None), ("bytes=0-9", (0, 9)), ("bytes=5-", (5, 99)), ("bytes=-10", (90, 99)), ("bytes=90-500", (90, 99)),
    ("bytes=0-0", (0, 0)),
])
def test_parse_range_valid(header: str | None, expected: tuple[int, int] | None) -> None:
    assert parse_range(header, 100) == expected


@pytest.mark.parametrize("header", ["bytes=100-", "bytes=10-5", "bytes=-0", "items=0-1", "bytes=0-1,3-4",
                                    "bytes=a-b", "bytes=", "bytes=--1"])
def test_parse_range_invalid(header: str) -> None:
    with pytest.raises(DashboardError) as info:
        parse_range(header, 100)
    assert info.value.code == "range_not_satisfiable" and info.value.http_status == 416


# ----------------------------------------------------------------------------- no side effects

def test_queries_have_no_side_effects(make: Callable[..., Session], root: Path) -> None:
    session = reported(make())
    make(schema=1).write()
    make(state="recording").write()
    (root / "bad").mkdir()
    before = tree_snapshot(root.parent)
    service = DashboardService(root)
    service.health(), service.about(), service.overview(), service.sessions(limit=1, offset=1)
    for item in service.sessions()["items"]:
        try:
            service.session_detail(item["session_id"])
        except DashboardError:
            pass
    with service.open_media(session.session_id) as media:
        b"".join(media.iter_range(0, media.size - 1))
    assert tree_snapshot(root.parent) == before
