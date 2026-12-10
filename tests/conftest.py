"""Synthetic configuration and temporary storage only."""

from pathlib import Path
from typing import Any

import pytest

from neuropilot_local.config import Configuration, validate_config


@pytest.fixture
def config_data(tmp_path: Path) -> dict[str, Any]:
    return {
        "sessions_root": str(tmp_path / "sessions"),
        "display": ":99",
        "monitor": {
            "name": "DP-2", "mss_index": 1, "left": 1920, "top": 0,
            "width": 1920, "height": 1080,
        },
        "region": {"left": 0, "top": 0, "width": 1920, "height": 1080},
        "video": {
            "fps": 60, "duration_seconds": 600, "encoder": "h264_nvenc", "preset": "p4", "cq": 23,
        },
        "resources": {"sample_interval_seconds": 1},
        "storage": {
            "video_budget_bytes": 4 * 1024**3,
            "reserve_bytes": 5 * 1024**3,
            "min_free_bytes": 13 * 1024**3,
        },
    }


@pytest.fixture
def config(config_data: dict[str, Any], tmp_path: Path) -> Configuration:
    return validate_config(config_data, base_dir=tmp_path)


@pytest.fixture(autouse=True)
def forbid_external_activity(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fail immediately on subprocess launches or network connections."""
    def forbidden(*args: Any, **kwargs: Any) -> None:
        raise AssertionError("I1 must not launch processes or connect to a network")

    monkeypatch.setattr("subprocess.Popen", forbidden)
    monkeypatch.setattr("os.system", forbidden)
    monkeypatch.setattr("socket.socket.connect", forbidden)
    monkeypatch.setattr("socket.socket.connect_ex", forbidden)
    monkeypatch.setattr("socket.create_connection", forbidden)
