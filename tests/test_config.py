import json
from pathlib import Path
from typing import Any

import pytest

from neuropilot_local.config import load_config, validate_config
from neuropilot_local.errors import ValidationError


@pytest.mark.parametrize("name,index,left", [("DP-2", 1, 1920), ("HDMI-0", 2, 0)])
def test_monitor_region_resolution(config_data: dict[str, Any], tmp_path: Path,
                                   name: str, index: int, left: int) -> None:
    config_data["monitor"].update(name=name, mss_index=index, left=left)
    config_data["region"] = {"left": 20, "top": 10, "width": 1280, "height": 720}
    config = validate_config(config_data, base_dir=tmp_path)
    assert config.to_dict()["global_region"] == {
        "left": left + 20, "top": 10, "width": 1280, "height": 720,
    }
    assert not config.sessions_root.exists()


@pytest.mark.parametrize("section,key,value", [
    ("monitor", "width", 0), ("monitor", "mss_index", 0),
    ("monitor", "top", 0.5), ("monitor", "name", ""),
    ("region", "width", 0), ("region", "height", -2),
    ("region", "width", 1919), ("region", "left", -1),
    ("region", "left", 1), ("region", "top", 1),
    ("video", "fps", 0), ("video", "fps", True), ("video", "fps", 59.5),
    ("video", "duration_seconds", -1), ("video", "duration_seconds", float("nan")),
    ("video", "duration_seconds", float("inf")), ("video", "duration_seconds", "600"),
    ("video", "preset", "p8"), ("video", "encoder", "unknown"),
    ("video", "cq", 52), ("video", "cq", False),
    ("resources", "sample_interval_seconds", 0),
    ("storage", "video_budget_bytes", -1), ("storage", "reserve_bytes", True),
    ("storage", "min_free_bytes", 12 * 1024**3),
])
def test_invalid_numeric_and_profile_values(config_data: dict[str, Any], tmp_path: Path,
                                           section: str, key: str, value: Any) -> None:
    config_data[section][key] = value
    with pytest.raises(ValidationError):
        validate_config(config_data, base_dir=tmp_path)


@pytest.mark.parametrize("change", ["missing", "unknown", "bad_object", "empty_root", "bad_global"])
def test_invalid_structure(config_data: dict[str, Any], tmp_path: Path, change: str) -> None:
    if change == "missing":
        del config_data["display"]
    elif change == "unknown":
        config_data["typo"] = 1
    elif change == "bad_object":
        config_data["monitor"] = []
    elif change == "empty_root":
        config_data["sessions_root"] = ""
    else:
        config_data["global_region"] = {"left": 0, "top": 0, "width": 1920, "height": 1080}
    with pytest.raises(ValidationError):
        validate_config(config_data, base_dir=tmp_path)


def test_relative_root_is_anchored_to_config_file(config_data: dict[str, Any], tmp_path: Path,
                                                monkeypatch: pytest.MonkeyPatch) -> None:
    config_data["sessions_root"] = "../sessions"
    directory = tmp_path / "configs"
    directory.mkdir()
    path = directory / "example.json"
    path.write_text(json.dumps(config_data))
    before = path.read_bytes()
    monkeypatch.chdir(tmp_path.parent)
    assert load_config(path).sessions_root == tmp_path / "sessions"
    assert path.read_bytes() == before
    assert not (tmp_path / "sessions").exists()


@pytest.mark.parametrize("payload", [
    b'{', b'[]', b'\xff', b'{"x":1,"x":2}', b'{"x":NaN}',
    b'{"x":' + b'1' * 5000 + b'}',
])
def test_strict_json(tmp_path: Path, payload: bytes) -> None:
    path = tmp_path / "bad.json"
    path.write_bytes(payload)
    with pytest.raises(ValidationError):
        load_config(path)


def test_configuration_snapshot_is_independent(config_data: dict[str, Any], tmp_path: Path) -> None:
    config = validate_config(config_data, base_dir=tmp_path)
    config_data["video"]["fps"] = 1
    exported = config.to_dict()
    exported["region"]["width"] = 2
    assert config.to_dict()["video"]["fps"] == 60
    assert config.to_dict()["region"]["width"] == 1920


@pytest.mark.parametrize("kind", ["file", "ancestor_file", "symlink", "ancestor_symlink"])
def test_invalid_root_is_rejected_without_writes(config_data: dict[str, Any], tmp_path: Path,
                                                kind: str) -> None:
    blocker = tmp_path / "blocker"
    if kind in ("file", "ancestor_file"):
        blocker.write_text("synthetic")
    else:
        target = tmp_path / "outside"
        target.mkdir()
        blocker.symlink_to(target)
    root = blocker / "sessions" if kind.startswith("ancestor") else blocker
    config_data["sessions_root"] = str(root)
    with pytest.raises(ValidationError):
        validate_config(config_data, base_dir=tmp_path)
    if kind == "ancestor_symlink":
        assert not (tmp_path / "outside" / "sessions").exists()
