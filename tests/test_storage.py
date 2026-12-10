from copy import deepcopy
from contextlib import contextmanager
from datetime import datetime, timedelta
import json
from pathlib import Path
from typing import Any
from collections.abc import Iterator
from uuid import UUID, uuid4

import pytest

from neuropilot_local.config import Configuration
from neuropilot_local.errors import ValidationError
from neuropilot_local.manifest import validate_manifest
from neuropilot_local.storage import SessionStorage


def manifest_path(store: SessionStorage, session_id: str) -> Path:
    return store.root / session_id / "manifest.json"


def test_roundtrip_unique_ids_utc_and_created_only(config: Configuration) -> None:
    store = SessionStorage(config.sessions_root)
    first, second = store.create(config), store.create(config)
    assert first["session_id"] != second["session_id"]
    for manifest in (first, second):
        assert UUID(manifest["session_id"]).version == 4
        assert datetime.fromisoformat(manifest["created_at"]).utcoffset() == timedelta(0)
        assert manifest["schema_version"] == 1 and manifest["state"] == "created"
        assert manifest["artifacts"] == {}
        assert manifest["versions"]["ffmpeg"] is None
        assert manifest["versions"]["ffprobe"] is None
        assert manifest["versions"]["git_revision"] is None
        assert store.read(manifest["session_id"]) == manifest
        directory = store.root / manifest["session_id"]
        assert [p.name for p in directory.iterdir()] == ["manifest.json"]


def test_uuid_collision_never_overwrites(config: Configuration, monkeypatch: pytest.MonkeyPatch) -> None:
    store = SessionStorage(config.sessions_root)
    first = store.create(config)
    path = manifest_path(store, first["session_id"])
    before = path.read_bytes()
    monkeypatch.setattr("neuropilot_local.manifest.uuid4", lambda: UUID(first["session_id"]))
    with pytest.raises(FileExistsError):
        store.create(config)
    assert path.read_bytes() == before


def test_catalog_tolerates_invalid_and_unknown_without_writes(config: Configuration) -> None:
    store = SessionStorage(config.sessions_root)
    good = store.create(config)
    bad = store.create(config)
    unknown = store.create(config)
    manifest_path(store, bad["session_id"]).write_text('{')
    changed = deepcopy(unknown)
    changed["schema_version"] = 99
    manifest_path(store, unknown["session_id"]).write_text(json.dumps(changed))
    paths = sorted(store.root.glob("*/manifest.json"))
    before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in paths}
    entries = store.catalog()
    assert [e["session_id"] for e in entries] == sorted(e["session_id"] for e in entries)
    assert {e["session_id"]: e["status"] for e in entries} == {
        good["session_id"]: "valid", bad["session_id"]: "invalid", unknown["session_id"]: "invalid",
    }
    with pytest.raises(ValidationError, match="versão de esquema desconhecida"):
        store.read(unknown["session_id"])
    with pytest.raises(ValidationError):
        store.write_manifest(unknown)
    assert store.read(good["session_id"]) == good
    assert {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in paths} == before


@pytest.mark.parametrize("field,value", [
    ("session_id", "../external"), ("schema_version", True), ("schema_version", "1"),
    ("created_at", "2026-12-09T10:00:00"), ("created_at", "2026-12-09T10:00:00+01:00"),
    ("created_at", "invalid"), ("state", "completed"), ("artifacts", []), ("versions", {}),
])
def test_invalid_manifest_contract(config: Configuration, field: str, value: Any) -> None:
    store = SessionStorage(config.sessions_root)
    manifest = store.create(config)
    manifest[field] = value
    with pytest.raises(ValidationError):
        validate_manifest(manifest)


@pytest.mark.parametrize("reference", ["../external", "/tmp/external", "nested/../../external", "a//b", ".", "a\\b"])
def test_external_artifact_references_are_rejected(config: Configuration, reference: str) -> None:
    store = SessionStorage(config.sessions_root)
    manifest = store.create(config)
    path = manifest_path(store, manifest["session_id"])
    before = path.read_bytes()
    manifest["artifacts"] = {"fixture": reference}
    with pytest.raises(ValidationError):
        store.write_manifest(manifest)
    assert path.read_bytes() == before
    # An untrusted file placed on disk is rejected by the reader too.
    path.write_text(json.dumps(manifest))
    with pytest.raises(ValidationError):
        store.read(manifest["session_id"])


@pytest.mark.parametrize("kind", ["artifact", "manifest", "directory", "root", "dangling"])
def test_external_symlinks_are_rejected(config: Configuration, tmp_path: Path, kind: str) -> None:
    store = SessionStorage(config.sessions_root)
    manifest = store.create(config)
    path = manifest_path(store, manifest["session_id"])
    external = tmp_path / "external"
    external.mkdir()
    sentinel = external / "private.json"
    sentinel.write_text('synthetic sentinel')
    before = sentinel.read_bytes()
    if kind in ("artifact", "dangling"):
        link = path.parent / "linked"
        link.symlink_to(external if kind == "artifact" else external / "missing")
        manifest["artifacts"] = {"fixture": "linked/private.json" if kind == "artifact" else "linked"}
        path.write_text(json.dumps(manifest))
        with pytest.raises(ValidationError, match="simbólicos"):
            store.read(manifest["session_id"])
    elif kind == "manifest":
        path.unlink()
        path.symlink_to(sentinel)
        with pytest.raises(ValidationError, match="simbólicos"):
            store.read(manifest["session_id"])
        with pytest.raises(ValidationError, match="simbólicos"):
            store.write_manifest(manifest)
    elif kind == "directory":
        linked_id = str(uuid4())
        (store.root / linked_id).symlink_to(external)
        with pytest.raises(ValidationError, match="simbólicos"):
            store.read(linked_id)
        assert any(e["session_id"] == linked_id and e["status"] == "invalid" for e in store.catalog())
    else:
        link = tmp_path / "linked-root"
        link.symlink_to(external)
        with pytest.raises(ValidationError, match="simbólicos"):
            SessionStorage(link)
    assert sentinel.read_bytes() == before


def test_valid_internal_artifact_and_mismatching_root_or_id(config: Configuration, tmp_path: Path) -> None:
    store = SessionStorage(config.sessions_root)
    manifest = store.create(config)
    path = manifest_path(store, manifest["session_id"])
    manifest["artifacts"] = {"synthetic": "fixtures/sample.json"}
    store.write_manifest(manifest)
    assert store.read(manifest["session_id"]) == manifest
    for key in ("root", "id"):
        invalid = deepcopy(manifest)
        if key == "root":
            invalid["configuration"]["sessions_root"] = str(tmp_path / "elsewhere")
        else:
            invalid["session_id"] = str(uuid4())
        path.write_text(json.dumps(invalid))
        with pytest.raises(ValidationError):
            store.read(manifest["session_id"])


@pytest.mark.parametrize("failure_point", ["write", "fsync", "replace"])
def test_failed_persistence_preserves_original(config: Configuration, monkeypatch: pytest.MonkeyPatch,
                                               failure_point: str) -> None:
    store = SessionStorage(config.sessions_root)
    original = store.create(config)
    path = manifest_path(store, original["session_id"])
    before = path.read_bytes()
    replacement = deepcopy(original)
    replacement["versions"]["application"] = "synthetic-update"

    def fail(*args: Any, **kwargs: Any) -> None:
        raise OSError("synthetic persistence failure")

    if failure_point == "write":
        from neuropilot_local import storage
        original_factory = storage.tempfile.NamedTemporaryFile

        @contextmanager
        def broken_file(*args: Any, **kwargs: Any) -> Iterator[Any]:
            with original_factory(*args, **kwargs) as stream:
                original_write = stream.write

                def partial_write(payload: str) -> None:
                    original_write(payload[:10])
                    raise OSError("synthetic persistence failure")

                monkeypatch.setattr(stream, "write", partial_write)
                yield stream

        monkeypatch.setattr("neuropilot_local.storage.tempfile.NamedTemporaryFile", broken_file)
    else:
        monkeypatch.setattr(f"neuropilot_local.storage.os.{failure_point}", fail)
    with pytest.raises(OSError, match="synthetic persistence failure"):
        store.write_manifest(replacement)
    assert path.read_bytes() == before
    assert not list(path.parent.glob(".manifest-*.tmp"))


def test_creation_failure_is_not_reported_as_a_valid_session(config: Configuration,
                                                            monkeypatch: pytest.MonkeyPatch) -> None:
    store = SessionStorage(config.sessions_root)

    def fail(*args: Any) -> None:
        raise OSError("synthetic replace failure")

    monkeypatch.setattr("neuropilot_local.storage.os.replace", fail)
    with pytest.raises(OSError):
        store.create(config)
    entries = store.catalog()
    assert len(entries) == 1 and entries[0]["status"] == "invalid"
    assert not list(store.root.rglob("*.tmp"))


def test_empty_catalog_does_not_create_root(tmp_path: Path) -> None:
    root = tmp_path / "absent"
    assert SessionStorage(root).catalog() == []
    assert not root.exists()
