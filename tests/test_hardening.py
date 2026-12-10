"""I1.1 regressions from the independent review; synthetic filesystem only."""

import json
import os
from contextlib import redirect_stdout
from copy import deepcopy
from io import BytesIO, TextIOWrapper
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

import pytest

from neuropilot_local.cli import main
from neuropilot_local.config import Configuration, load_config, validate_config
from neuropilot_local.errors import ValidationError
from neuropilot_local.manifest import new_manifest, validate_manifest, validate_session_id
from neuropilot_local.paths import reject_symlinks, validate_root
from neuropilot_local.storage import SessionStorage


@pytest.mark.parametrize("existing", ["missing", "orphan", "corrupt", "unknown", "foreign_root"])
def test_update_requires_existing_valid_record(config: Configuration, existing: str) -> None:
    store = SessionStorage(config.sessions_root)
    manifest = new_manifest(config)
    directory = store.root / manifest["session_id"]
    path = directory / "manifest.json"
    if existing != "missing":
        directory.mkdir(parents=True)
    if existing in ("corrupt", "unknown", "foreign_root"):
        original = deepcopy(manifest)
        if existing == "unknown":
            original["schema_version"] = 2
        elif existing == "foreign_root":
            original["configuration"]["sessions_root"] = str(store.root.parent / "other")
        path.write_text("{" if existing == "corrupt" else json.dumps(original))
    before = path.read_bytes() if path.exists() else None
    with pytest.raises(ValidationError):
        store.write_manifest(manifest)
    assert (path.read_bytes() if path.exists() else None) == before
    assert not list(store.root.rglob("*.tmp"))
    assert existing != "missing" or not directory.exists()


@pytest.mark.parametrize("suffix", ["/.", "/unused/..", "/", "//", "internal_double", "leading_double"])
@pytest.mark.parametrize("operation", ["validate", "read", "update"])
def test_noncanonical_manifest_roots_are_rejected(config: Configuration, suffix: str, operation: str) -> None:
    store = SessionStorage(config.sessions_root)
    manifest = store.create(config)
    path = store.root / manifest["session_id"] / "manifest.json"
    original = path.read_bytes()
    root = manifest["configuration"]["sessions_root"]
    if suffix == "internal_double":
        root = root.replace("/sessions", "//sessions")
    elif suffix == "leading_double":
        root = "/" + root
    else:
        root += suffix
    manifest["configuration"]["sessions_root"] = root
    with pytest.raises(ValidationError):
        if operation == "validate":
            validate_manifest(manifest)
        elif operation == "read":
            path.write_text(json.dumps(manifest))
            store.read(manifest["session_id"])
        else:
            store.write_manifest(manifest)
    if operation != "read":
        assert path.read_bytes() == original


def test_lexical_normalization_is_consistent(config_data: dict[str, Any], tmp_path: Path) -> None:
    raw = str(tmp_path) + "/unused/../sessions//"
    config_data["sessions_root"] = raw
    config = validate_config(config_data, base_dir=tmp_path)
    store = SessionStorage(raw)
    assert str(config.sessions_root) == str(store.root) == str(tmp_path / "sessions")
    manifest = store.create(config)
    assert store.read(manifest["session_id"])["configuration"]["sessions_root"] == str(store.root)


@pytest.mark.parametrize("kind", ["symlink", "file"])
def test_normalization_does_not_erase_unsafe_components(config_data: dict[str, Any], tmp_path: Path,
                                                       kind: str) -> None:
    component = tmp_path / "unsafe"
    if kind == "symlink":
        outside = tmp_path / "outside"
        outside.mkdir()
        component.symlink_to(outside)
    else:
        component.write_text("synthetic")
    raw = str(component) + "/../sessions"
    config_data["sessions_root"] = raw
    with pytest.raises(ValidationError):
        validate_config(config_data, base_dir=tmp_path)
    with pytest.raises(ValidationError):
        SessionStorage(raw)
    assert not (tmp_path / "sessions").exists()


@pytest.mark.skipif(os.name != "posix", reason="Raw byte filenames require a POSIX filesystem")
def test_non_utf8_directory_does_not_break_cli_catalog(config: Configuration) -> None:
    store = SessionStorage(config.sessions_root)
    valid = store.create(config)
    raw_name = b"\xffbad"
    os.mkdir(os.fsencode(store.root) + b"/" + raw_name)
    buffer = BytesIO()
    stream = TextIOWrapper(buffer, encoding="utf-8", errors="strict")
    try:
        with redirect_stdout(stream):
            code = main(["list", "--root", str(store.root)])
        stream.flush()
        entries = json.loads(buffer.getvalue().decode("utf-8"))
    finally:
        stream.close()
    assert code == 0
    assert any(e["session_id"] == valid["session_id"] and e["status"] == "valid" for e in entries)
    invalid = next(e for e in entries if e["status"] == "invalid")
    assert os.fsencode(invalid["session_id"]) == raw_name
    assert invalid["error"]


@pytest.mark.skipif(os.name != "posix", reason="Raw byte filenames require a POSIX filesystem")
def test_non_utf8_root_and_unicode_metadata_roundtrip(config_data: dict[str, Any], tmp_path: Path) -> None:
    raw_root = os.fsencode(tmp_path) + b"/sessions-\xff"
    config_data["sessions_root"] = os.fsdecode(raw_root)
    config_data["monitor"]["name"] = "Sessão sintética — monitor"
    config = validate_config(config_data, base_dir=tmp_path)
    storage = SessionStorage(config.sessions_root)
    record = storage.create(config)
    assert storage.read(record["session_id"]) == record
    buffer = BytesIO()
    stream = TextIOWrapper(buffer, encoding="utf-8", errors="strict")
    try:
        with redirect_stdout(stream):
            code = main(["show", "--root", str(config.sessions_root), record["session_id"]])
        stream.flush()
        decoded = json.loads(buffer.getvalue().decode("utf-8"))
    finally:
        stream.close()
    assert code == 0 and decoded == record
    assert os.fsencode(decoded["configuration"]["sessions_root"]) == raw_root


@pytest.mark.parametrize("command,option", [("list", "--root"), ("show", "--root"),
                                          ("validate-config", "--config"), ("create", "--config")])
@pytest.mark.parametrize("value", ["", "   ", "bad\x00path"])
def test_cli_rejects_invalid_raw_paths(command: str, option: str, value: str, tmp_path: Path,
                                     monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.chdir(tmp_path)
    args = [command, option, value]
    if command == "show":
        args.append(str(uuid4()))
    assert main(args) == 1
    output = capsys.readouterr()
    assert not output.out and output.err.startswith("Erro: ")
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("value", ["", "   ", "bad\x00path"])
def test_storage_rejects_invalid_raw_roots(value: str) -> None:
    with pytest.raises(ValidationError):
        SessionStorage(value)


@pytest.mark.parametrize("validator", [reject_symlinks, validate_root])
def test_path_checks_reject_nul_before_filesystem_queries(validator: Any) -> None:
    with pytest.raises(ValidationError):
        validator(Path("bad\x00path"))


def test_checked_in_example_and_relative_cli_paths(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                                 capsys: pytest.CaptureFixture[str]) -> None:
    example = Path(__file__).resolve().parents[1] / "configs" / "i1.example.json"
    original = example.read_bytes()
    directory = tmp_path / "configs"
    directory.mkdir()
    copied = directory / example.name
    copied.write_bytes(original)
    config = load_config(copied)
    assert config.to_dict()["global_region"] == {"left": 1920, "top": 0, "width": 1920, "height": 1080}
    assert config.to_dict()["storage"]["min_free_bytes"] == 13 * 1024**3
    assert not config.sessions_root.exists()
    assert example.read_bytes() == original
    monkeypatch.chdir(tmp_path)
    assert main(["create", "--config", "configs/i1.example.json"]) == 0
    record = json.loads(capsys.readouterr().out)
    path = config.sessions_root / record["session_id"] / "manifest.json"
    before = path.read_bytes(), path.stat().st_mtime_ns
    assert main(["list", "--root", "data/sessions"]) == 0
    assert json.loads(capsys.readouterr().out)[0]["session_id"] == record["session_id"]
    assert main(["show", "--root", "./data/sessions", record["session_id"]]) == 0
    assert json.loads(capsys.readouterr().out) == record
    assert (path.read_bytes(), path.stat().st_mtime_ns) == before


@pytest.mark.parametrize("field,value,valid", [
    ("cq", -1, False), ("cq", 0, True), ("cq", 51, True),
    ("preset", "p0", False), ("preset", "p1", True), ("preset", "p7", True),
    ("duration_seconds", False, False), ("duration_seconds", True, False),
    ("duration_seconds", 0, False), ("duration_seconds", float("-inf"), False),
    ("duration_seconds", 10**400, False),
])
def test_video_boundaries(config_data: dict[str, Any], tmp_path: Path, field: str,
                          value: Any, valid: bool) -> None:
    config_data["video"][field] = value
    if valid:
        assert validate_config(config_data, base_dir=tmp_path).to_dict()["video"][field] == value
    else:
        with pytest.raises(ValidationError):
            validate_config(config_data, base_dir=tmp_path)


def test_overflowing_json_number(config_data: dict[str, Any], tmp_path: Path) -> None:
    payload = json.dumps(config_data).replace('"duration_seconds": 600', '"duration_seconds": 1e400')
    path = tmp_path / "overflow.json"
    path.write_text(payload)
    with pytest.raises(ValidationError):
        load_config(path)
    config_data["resources"]["sample_interval_seconds"] = 10**400
    with pytest.raises(ValidationError):
        validate_config(config_data, base_dir=tmp_path)


@pytest.mark.parametrize("value", [None, 1920.0, True])
def test_global_region_roundtrip_and_types(config: Configuration, tmp_path: Path, value: Any) -> None:
    data = config.to_dict()
    if value is None:
        assert validate_config(data, base_dir=tmp_path).to_dict() == data
    else:
        data["global_region"]["left"] = value
        with pytest.raises(ValidationError):
            validate_config(data, base_dir=tmp_path)


def test_odd_height_rejected(config_data: dict[str, Any], tmp_path: Path) -> None:
    config_data["region"]["height"] = 1079
    with pytest.raises(ValidationError):
        validate_config(config_data, base_dir=tmp_path)


@pytest.mark.parametrize("value", [
    "AAAAAAAA-AAAA-4AAA-8AAA-AAAAAAAAAAAA",  # Uppercase v4.
    "aaaaaaaa-aaaa-1aaa-8aaa-aaaaaaaaaaaa",  # Wrong version.
    "aaaaaaaa-aaaa-4aaa-0aaa-aaaaaaaaaaaa",  # Non-RFC variant.
])
def test_noncanonical_or_invalid_uuid_rejected(value: str) -> None:
    assert isinstance(UUID(value), UUID)
    with pytest.raises(ValidationError):
        validate_session_id(value)


@pytest.mark.parametrize("field,value", [
    ("schema_version", 1.0), ("schema_version", None), ("schema_version", False),
    ("ffmpeg", ""), ("ffmpeg", 6), ("artifact", "a/b/"), ("artifact_key", ""),
    ("missing", "created_at"), ("extra", "unexpected"),
])
def test_manifest_edge_cases(config: Configuration, field: str, value: Any) -> None:
    record = new_manifest(config)
    if field == "ffmpeg":
        record["versions"]["ffmpeg"] = value
    elif field == "artifact":
        record["artifacts"] = {"fixture": value}
    elif field == "artifact_key":
        record["artifacts"] = {value: "fixture.json"}
    elif field == "missing":
        del record[value]
    elif field == "extra":
        record[value] = True
    else:
        record[field] = value
    with pytest.raises(ValidationError):
        validate_manifest(record)


def test_create_rejects_incompatible_root(config: Configuration, tmp_path: Path) -> None:
    storage = SessionStorage(tmp_path / "different")
    with pytest.raises(ValidationError):
        storage.create(config)
    assert not storage.root.exists()


@pytest.mark.parametrize("logger_fails", [False, True])
def test_cleanup_failure_preserves_original_exception(config: Configuration, monkeypatch: pytest.MonkeyPatch,
                                                     caplog: pytest.LogCaptureFixture, logger_fails: bool) -> None:
    storage = SessionStorage(config.sessions_root)
    record = storage.create(config)
    path = storage.root / record["session_id"] / "manifest.json"
    before = path.read_bytes()
    primary = OSError("primary replace failure")

    def fail_replace(*args: Any) -> None:
        raise primary

    def fail_cleanup(*args: Any, **kwargs: Any) -> None:
        raise PermissionError("secondary cleanup failure")

    def fail_logging(*args: Any, **kwargs: Any) -> None:
        raise RuntimeError("synthetic logging failure")

    with monkeypatch.context() as patcher:
        patcher.setattr("neuropilot_local.storage.os.replace", fail_replace)
        patcher.setattr(Path, "unlink", fail_cleanup)
        if logger_fails:
            patcher.setattr("neuropilot_local.storage.logger.warning", fail_logging)
        with pytest.raises(OSError) as captured:
            storage.write_manifest(record)
    assert captured.value is primary
    if logger_fails:
        assert "synthetic logging failure" in " ".join(captured.value.__notes__)
    else:
        assert "secondary cleanup failure" in caplog.text
    assert "secondary cleanup failure" in " ".join(captured.value.__notes__)
    assert path.read_bytes() == before


def test_success_does_not_try_to_unlink_moved_temporary(config: Configuration,
                                                      monkeypatch: pytest.MonkeyPatch) -> None:
    storage = SessionStorage(config.sessions_root)
    record = storage.create(config)

    def forbidden_cleanup(*args: Any, **kwargs: Any) -> None:
        raise AssertionError("Successful replace already moved the temporary file")

    monkeypatch.setattr(Path, "unlink", forbidden_cleanup)
    storage.write_manifest(record)
    assert storage.read(record["session_id"]) == record


def test_artifact_ancestor_cannot_be_regular_file(config: Configuration) -> None:
    storage = SessionStorage(config.sessions_root)
    record = storage.create(config)
    directory = storage.root / record["session_id"]
    path = directory / "manifest.json"
    (directory / "blocker").write_text("synthetic")
    before = path.read_bytes()
    record["artifacts"] = {"fixture": "blocker/nested/file.json"}
    with pytest.raises(ValidationError):
        storage.write_manifest(record)
    assert path.read_bytes() == before
    path.write_text(json.dumps(record))
    with pytest.raises(ValidationError):
        storage.read(record["session_id"])


def test_whitespace_in_valid_paths_is_preserved(config_data: dict[str, Any], tmp_path: Path,
                                               capsys: pytest.CaptureFixture[str]) -> None:
    raw = " sessions with spaces "
    config_data["sessions_root"] = raw
    path = tmp_path / "config.json"
    path.write_text(json.dumps(config_data))
    config = load_config(path)
    assert config.sessions_root == tmp_path / raw
    record = SessionStorage(config.sessions_root).create(config)
    assert main(["show", "--root", str(tmp_path / raw), record["session_id"]]) == 0
    assert json.loads(capsys.readouterr().out)["configuration"]["sessions_root"] == str(tmp_path / raw)


def test_regular_files_at_root_are_intentionally_ignored(config: Configuration) -> None:
    storage = SessionStorage(config.sessions_root)
    record = storage.create(config)
    file = storage.root / "unrelated.json"
    file.write_text("not a session")
    assert [entry["session_id"] for entry in storage.catalog()] == [record["session_id"]]
    assert file.read_text() == "not a session"


def test_cli_help_identifies_module(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as caught:
        main(["--help"])
    assert caught.value.code == 0
    assert "usage: python -m neuropilot_local" in capsys.readouterr().out
