"""I4b.1: regressions for the independent audit of the Report Builder (docs/I4B_AUDIT.md, I4B-01..I4B-07).

Synthetic only, same autouse barriers as tests/test_report.py (imported below): no tool, sensor, display or
real session is touched. Sensitive strings are fictitious.
"""

import errno
import json
import os
from pathlib import Path
from typing import Any, Callable

import pytest

from neuropilot_local import report as report_module
from neuropilot_local.cli import main
from neuropilot_local.errors import NeuroPilotError, ValidationError
from neuropilot_local.report import (
    REPORT_JSON, REPORT_MD, ReportInterrupted, ReportOptions, render_markdown, report_session, verify_report_pair,
)
from neuropilot_local.quality import analysis_digest
from neuropilot_local.storage import SessionStorage

from test_report import (  # noqa: F401 - fixtures are registered by import.
    SECRETS, Session, _pair, codes, forbid_real_tools_and_sensors, make, no_temporaries, outputs,
)

MakeSession = Callable[..., Session]


def _resources(doc: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any] | None, dict[str, Any]]:
    body = doc["report"]
    return body["artifacts"]["resources"], body["provenance"]["resources"], body["resources"]


# ----------------------------------------------------------------------------- I4B-01 provenance precision

def _header_schema(value: Any) -> Callable[[Session], bytes]:
    def build(session: Session) -> bytes:
        session.records[0]["schema_version"] = value
        return session.jsonl_bytes()
    return build


def _bad_third_line(session: Session) -> bytes:
    lines = session.jsonl_bytes().split(b"\n")
    lines[2] = b"{not json"
    return b"\n".join(lines)


@pytest.mark.parametrize("label,build,status,schema", [
    ("empty", lambda s: b"", "invalid", None),
    ("garbage_header", lambda s: b"{not json\n", "invalid", None),
    ("header_not_header", lambda s: b'{"schema_version":1,"kind":"sample"}\n', "invalid", None),
    ("unknown_int_schema", _header_schema(2), "unknown_schema", 2),
    ("schema_as_text", _header_schema("1"), "unknown_schema", None),
    ("invalid_after_valid_header", _bad_third_line, "invalid", 1),
])
def test_resources_provenance_records_only_observed_schema(make: MakeSession, label: str,
                                                           build: Callable[[Session], bytes], status: str,
                                                           schema: int | None) -> None:
    session = make()
    session.write(jsonl=build(session))
    artifact, provenance, block = _resources(session.run())
    assert artifact["status"] == status
    assert provenance is not None and provenance["schema_version"] == schema
    assert block["origin"] == {"manifest_monitoring": True, "jsonl_file": None, "jsonl_schema_version": None}
    assert block["metrics"] is None


def test_missing_referenced_resources_has_no_jsonl_origin(make: MakeSession) -> None:
    session = make()
    session.write_resources = False
    session.write()
    artifact, provenance, block = _resources(session.run())
    assert artifact["status"] == "missing_referenced" and provenance is None
    assert block["origin"] == {"manifest_monitoring": True, "jsonl_file": None, "jsonl_schema_version": None}


def test_inconsistent_resources_is_not_attributed_as_origin(make: MakeSession) -> None:
    session = make()
    session.records[0]["session_id"] = "00000000-0000-4000-8000-000000000000"  # Diverges from the manifest.
    session.write()
    artifact, provenance, block = _resources(session.run())
    assert artifact["status"] == "inconsistent"
    assert provenance is not None and provenance["schema_version"] == 1  # Header was observed.
    assert block["origin"]["jsonl_file"] is None and block["origin"]["jsonl_schema_version"] is None


@pytest.mark.parametrize("summary", [True, False])
def test_consolidated_resources_keep_origin(make: MakeSession, summary: bool) -> None:
    session = make()
    if not summary:
        session.manifest["monitoring"]["resources"]["status"] = "failed"
    session.write(summary=summary)
    artifact, provenance, block = _resources(session.run())
    assert artifact["status"] == ("present_valid" if summary else "incomplete")
    assert provenance is not None and provenance["schema_version"] == 1
    assert block["origin"] == {"manifest_monitoring": True, "jsonl_file": "resources.jsonl",
                               "jsonl_schema_version": 1}


# ----------------------------------------------------------------------------- I4B-03 booleans are not integers

def test_quality_schema_version_true_is_unknown_schema(make: MakeSession) -> None:
    session = make()
    session.quality["schema_version"] = True  # type: ignore[index]
    session.write()
    doc = session.run()
    assert doc["report"]["artifacts"]["quality"]["status"] == "unknown_schema"
    assert doc["report"]["quality"]["checks"] is None


def test_resources_header_schema_true_is_unknown_schema(make: MakeSession) -> None:
    session = make()
    session.write(jsonl=_header_schema(True)(session))
    artifact, provenance, _ = _resources(session.run())
    assert artifact["status"] == "unknown_schema" and provenance["schema_version"] is None  # type: ignore[index]


def test_resources_sample_schema_true_is_invalid(make: MakeSession) -> None:
    session = make()
    session.records[1]["schema_version"] = True
    session.write()
    artifact, _, _ = _resources(session.run())
    assert artifact["status"] == "invalid" and "linha 2" in artifact["reason"]


@pytest.mark.parametrize("field,value,code", [
    ("missed", False, "resources_summary_mismatch"),
    ("collector_errors", False, "resources_summary_mismatch"),
    ("final_samples", True, "resources_final_count_mismatch"),
])
def test_summary_booleans_never_match_integers(make: MakeSession, field: str, value: bool, code: str) -> None:
    session = make()
    session.write()
    summary = session.summary_record()
    summary[field] = value
    data = session.jsonl_bytes(summary=False) + (json.dumps(summary) + "\n").encode()
    session.write(jsonl=data)
    doc = session.run()
    assert code in codes(doc)
    assert doc["report"]["artifacts"]["resources"]["status"] == "inconsistent"


def test_summary_nested_boolean_count_is_inconsistent(make: MakeSession) -> None:
    session = make(ticks=1, expected=1)
    session.write()
    summary = session.summary_record()
    key = "cpu.global.percent_total"
    assert summary["valid_samples_by_metric"][key] == 1
    summary["valid_samples_by_metric"][key] = True
    session.write(jsonl=session.jsonl_bytes(summary=False) + (json.dumps(summary) + "\n").encode())
    assert "resources_summary_mismatch" in codes(session.run())


def test_report_with_boolean_schema_is_not_a_valid_report(make: MakeSession) -> None:
    session = make().write()
    doc = session.run()
    doc["schema_version"] = True  # Outside the digest: only the strict type check can catch it.
    with pytest.raises(ValueError):
        render_markdown(doc)
    (session.dir / REPORT_JSON).write_text(json.dumps(doc), encoding="utf-8")
    assert verify_report_pair(session.dir)["status"] == "invalid_json"
    rerun = session.run(replace=True)
    assert rerun["execution"]["previous_report"]["valid"] is False


# ----------------------------------------------------------------------------- I4B-04 counts survive sanitization

def test_unavailable_reasons_colliding_after_sanitization_are_summed(make: MakeSession) -> None:
    session = make()
    key = "mem.global.used_percent"
    for index, tick in enumerate(session.ticks()):
        tick["metrics"][key] = None
        tick["unavailable"][key] = f"OSError em /tmp/fict{index}/proc"
    session.refresh_monitoring()
    session.write()
    entry = session.run()["report"]["resources"]["metrics"]["host_global"][key]
    assert entry["missing_samples"] == 3
    assert entry["unavailable_reasons"] == {"OSError em <caminho>": 3}
    assert sum(entry["unavailable_reasons"].values()) == entry["missing_samples"]


def test_errors_by_source_colliding_after_sanitization_are_summed(make: MakeSession) -> None:
    session = make()
    session.write()
    summary = session.summary_record()
    summary["errors_by_source"] = {"/tmp/fict-a/src": 1, "/tmp/fict-b/src": 2, "psutil": 4}
    session.write(jsonl=session.jsonl_bytes(summary=False) + (json.dumps(summary) + "\n").encode())
    sampling = session.run()["report"]["resources"]["sampling"]
    assert sampling["errors_by_source"] == {"<caminho>": 3, "psutil": 4}


# ----------------------------------------------------------------------------- I4B-05 unknown metric names

def test_unknown_metric_name_never_reaches_inconsistency_detail(make: MakeSession) -> None:
    session = make()
    for tick in session.ticks():
        tick["metrics"]["custom.privatename"] = 1.0  # Not in the manifest counts: valid-count mismatch.
    session.write()
    doc = session.run()
    assert "resources_valid_count_mismatch" in codes(doc)
    text = json.dumps(doc) + (session.dir / REPORT_MD).read_text(encoding="utf-8")
    assert "privatename" not in text
    details = [i["detail"] for i in doc["report"]["inconsistencies"] if i["code"] == "resources_valid_count_mismatch"]
    assert details and all("não reconhecida" in detail for detail in details)


def test_known_metric_name_is_kept_in_inconsistency_detail(make: MakeSession) -> None:
    session = make()
    session.manifest["monitoring"]["resources"]["valid_samples_by_metric"]["cpu.global.percent_total"] = 2
    session.write()
    details = [i["detail"] for i in session.run()["report"]["inconsistencies"]
               if i["code"] == "resources_valid_count_mismatch"]
    assert any("cpu.global.percent_total" in detail for detail in details)


# ----------------------------------------------------------------------------- I4B-06 read limits

def test_oversized_manifest_is_refused_before_any_unbounded_read(make: MakeSession,
                                                                 monkeypatch: pytest.MonkeyPatch) -> None:
    session = make().write()
    size = (session.dir / "manifest.json").stat().st_size
    monkeypatch.setattr(report_module, "MANIFEST_READ_LIMIT", size - 1)

    def unbounded(self: SessionStorage, session_id: str) -> dict[str, Any]:
        raise AssertionError("SessionStorage.read must not run before the bounded manifest read")

    monkeypatch.setattr(SessionStorage, "read", unbounded)
    with pytest.raises(NeuroPilotError, match="limite"):
        session.run()
    assert not (session.dir / REPORT_JSON).exists()


def test_manifest_at_limit_is_accepted(make: MakeSession, monkeypatch: pytest.MonkeyPatch) -> None:
    session = make().write()
    monkeypatch.setattr(report_module, "MANIFEST_READ_LIMIT", (session.dir / "manifest.json").stat().st_size)
    assert session.run()["report"]["artifacts"]["manifest"]["status"] == "present_valid"


def test_symlinked_or_special_manifest_is_refused_before_reading(make: MakeSession, tmp_path: Path) -> None:
    session = make().write()
    real = tmp_path / "elsewhere.json"
    real.write_bytes((session.dir / "manifest.json").read_bytes())
    (session.dir / "manifest.json").unlink()
    (session.dir / "manifest.json").symlink_to(real)
    with pytest.raises(ValidationError):
        session.run()
    (session.dir / "manifest.json").unlink()
    os.mkfifo(session.dir / "manifest.json")
    with pytest.raises(NeuroPilotError):
        session.run()


def _padded_unterminated(session: Session) -> bytes:
    summary = session.summary_record()
    summary["gpu_start_error"] = "x" * 4000  # Makes the unterminated summary the longest line.
    return session.jsonl_bytes(summary=False) + json.dumps(summary).encode()


def test_unterminated_last_line_of_exactly_max_bytes_is_accepted(make: MakeSession) -> None:
    session = make()
    data = _padded_unterminated(session)
    last = len(data.rsplit(b"\n", 1)[1])
    assert max(len(line) + 1 for line in data.split(b"\n")[:-1]) < last
    session.write(jsonl=data)
    doc = session.run(options=ReportOptions(max_line_bytes=last))
    assert doc["report"]["artifacts"]["resources"]["status"] == "present_valid"
    with pytest.raises(NeuroPilotError, match="limite"):
        session.run(replace=True, options=ReportOptions(max_line_bytes=last - 1))


# ----------------------------------------------------------------------------- I4B-07 verify_report_pair inputs

def test_verify_report_pair_validates_options(make: MakeSession) -> None:
    session = make().write()
    session.run()
    with pytest.raises(ValidationError):
        verify_report_pair(session.dir, options="x")  # type: ignore[arg-type]


@pytest.mark.parametrize("kwargs", [{"replace": 1}, {"options": "x"}])
def test_report_session_validates_arguments(make: MakeSession, kwargs: dict[str, Any]) -> None:
    session = make().write()
    with pytest.raises(ValidationError):
        session.run(**kwargs)
    assert not (session.dir / REPORT_JSON).exists()


def test_verify_report_pair_accepts_relative_path_and_refuses_relative_symlink(
        make: MakeSession, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    session = make().write()
    session.run()
    monkeypatch.chdir(session.storage.root)
    assert verify_report_pair(session.session_id)["status"] == "consistent"
    link = tmp_path / "link"
    link.symlink_to(session.storage.root, target_is_directory=True)
    monkeypatch.chdir(tmp_path)
    with pytest.raises(ValidationError):
        verify_report_pair(f"link/{session.session_id}")
    with pytest.raises(ValidationError):
        verify_report_pair(f"link/../link/{session.session_id}")


def _structurally_empty_report(session: Session) -> dict[str, Any]:
    body: dict[str, Any] = {}
    return {"schema_version": 1, "kind": "neuropilot.session_report", "report": body,
            "report_digest": analysis_digest(body), "execution": {"outputs": {"markdown_sha256": "sha256:" + "0" * 64}}}


@pytest.mark.parametrize("with_markdown", [True, False])
def test_structurally_incomplete_report_json_is_invalid_json(make: MakeSession, with_markdown: bool) -> None:
    session = make().write()
    session.run()
    (session.dir / REPORT_JSON).write_text(json.dumps(_structurally_empty_report(session)), encoding="utf-8")
    if not with_markdown:
        (session.dir / REPORT_MD).unlink()
    before = session.snapshot()
    assert verify_report_pair(session.dir)["status"] == "invalid_json"
    assert session.snapshot() == before


def test_structurally_incomplete_previous_report_is_recorded_invalid(make: MakeSession) -> None:
    session = make().write()
    session.run()
    (session.dir / REPORT_JSON).write_text(json.dumps(_structurally_empty_report(session)), encoding="utf-8")
    assert session.run(replace=True)["execution"]["previous_report"]["valid"] is False


# ----------------------------------------------------------------------------- audit 6.1 coverage gaps

def test_interrupt_after_completion_is_classified_completed(make: MakeSession, monkeypatch: pytest.MonkeyPatch,
                                                            capsys: pytest.CaptureFixture[str]) -> None:
    session = make().write()

    def checkpoint(name: str) -> None:
        if name == "completed":
            raise KeyboardInterrupt

    monkeypatch.setattr(report_module, "_checkpoint", checkpoint)
    with pytest.raises(ReportInterrupted) as info:
        session.run()
    assert info.value.phase == "completed" and info.value.previous_preserved is False
    assert verify_report_pair(session.dir)["status"] == "consistent" and no_temporaries(session)
    (session.dir / REPORT_JSON).unlink()
    (session.dir / REPORT_MD).unlink()
    assert main(["report", "--root", str(session.storage.root), session.session_id]) == 130
    err = capsys.readouterr().err
    assert "verifique o par" in err and "preservados" not in err


def test_more_text_fields_and_home_relative_paths_are_sanitized(make: MakeSession) -> None:
    session = make(state="failed", stop_reason="error")
    checks = session.quality["analysis"]["checks"]  # type: ignore[index]
    checks["completeness"]["notes"] = ["nota em ~/private/notes.txt password=hunter2"]
    checks["conformance"]["items"]["codec"]["reason"] = "lido de /home/alice/cfg token=s3cr3t-token"
    session.redigest_quality()
    key = "mem.global.used_percent"
    for tick in session.ticks():
        tick["metrics"][key] = None
        tick["unavailable"][key] = "AccessDenied ~/alice-home/proc Bearer abc.def"
    session.refresh_monitoring()
    session.write()
    session.run()
    doc, markdown = outputs(session)
    text = json.dumps(doc) + markdown
    for secret in (*SECRETS, "~/private", "~/alice-home"):
        assert secret not in text, secret


def test_cli_error_with_host_path_is_sanitized(make: MakeSession, monkeypatch: pytest.MonkeyPatch,
                                               capsys: pytest.CaptureFixture[str]) -> None:
    session = make().write()

    def fsync(descriptor: int) -> None:
        raise OSError(errno.EIO, "falha de E/S", "/home/alice/secret/report.tmp")

    monkeypatch.setattr(report_module, "_fsync", fsync)
    assert main(["report", "--root", str(session.storage.root), session.session_id]) == 1
    err = capsys.readouterr().err
    assert err.startswith("Erro:") and "/home/alice" not in err and str(session.storage.root) not in err


@pytest.mark.parametrize("kind", ["symlink", "fifo"])
def test_verify_report_pair_refuses_special_markdown_without_blocking(make: MakeSession, tmp_path: Path,
                                                                      kind: str) -> None:
    session = make().write()
    session.run()
    md = session.dir / REPORT_MD
    content = md.read_bytes()
    md.unlink()
    if kind == "symlink":
        other = tmp_path / "other.md"
        other.write_bytes(content)
        md.symlink_to(other)
    else:
        os.mkfifo(md)
    assert verify_report_pair(session.dir)["status"] == "invalid_markdown"


def test_verify_report_pair_over_limit_is_invalid(make: MakeSession) -> None:
    session = make().write()
    session.run()
    size = (session.dir / REPORT_JSON).stat().st_size
    options = ReportOptions(max_previous_report_bytes=size - 1)
    assert verify_report_pair(session.dir, options=options)["status"] == "invalid_json"


@pytest.mark.parametrize("target", [REPORT_JSON, REPORT_MD])
@pytest.mark.parametrize("kind", ["fifo", "directory"])
def test_special_existing_target_is_refused_even_with_replace(make: MakeSession, target: str, kind: str) -> None:
    session = make().write()
    session.run()
    (session.dir / target).unlink()
    if kind == "fifo":
        os.mkfifo(session.dir / target)
    else:
        (session.dir / target).mkdir()
    other = REPORT_MD if target == REPORT_JSON else REPORT_JSON
    before = (session.dir / other).read_bytes()
    with pytest.raises(ValidationError, match="regular"):
        session.run(replace=True)
    assert (session.dir / other).read_bytes() == before and no_temporaries(session)


def test_second_replace_failure_without_previous_json_does_not_claim_preservation(
        make: MakeSession, monkeypatch: pytest.MonkeyPatch) -> None:
    session = make().write()
    real = report_module._replace_file

    def replace(source: Path, target: Path) -> None:
        if Path(target).name == REPORT_JSON:
            raise OSError(errno.EIO, "replace failed")
        real(source, target)

    monkeypatch.setattr(report_module, "_replace_file", replace)
    with pytest.raises(NeuroPilotError) as info:
        session.run()
    message = str(info.value)
    assert "anterior (fonte canônica) foi preservado" not in message
    assert "não existia" in message and "dessincronizad" in message
    assert not (session.dir / REPORT_JSON).exists() and no_temporaries(session)
    assert verify_report_pair(session.dir)["status"] == "missing_json"


def test_second_replace_failure_with_previous_json_still_reports_preservation(
        make: MakeSession, monkeypatch: pytest.MonkeyPatch) -> None:
    session = make().write()
    session.run()
    previous_json, _ = _pair(session)
    real = report_module._replace_file

    def replace(source: Path, target: Path) -> None:
        if Path(target).name == REPORT_JSON:
            raise OSError(errno.EIO, "replace failed")
        real(source, target)

    monkeypatch.setattr(report_module, "_replace_file", replace)
    with pytest.raises(NeuroPilotError, match="anterior .*preservado") as info:
        session.run(replace=True)
    assert "dessincronizad" in str(info.value)
    assert (session.dir / REPORT_JSON).read_bytes() == previous_json
