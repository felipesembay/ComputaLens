import json
from pathlib import Path
from typing import Any
from uuid import uuid4

import pytest

from neuropilot_local.cli import main


def write_config(tmp_path: Path, value: dict[str, Any]) -> Path:
    path = tmp_path / "config.json"
    path.write_text(json.dumps(value))
    return path


def test_cli_workflow(config_data: dict[str, Any], tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    config_path = write_config(tmp_path, config_data)
    root = config_data["sessions_root"]
    assert main(["validate-config", "--config", str(config_path)]) == 0
    assert json.loads(capsys.readouterr().out)["global_region"]["left"] == 1920
    assert not Path(root).exists()
    assert main(["create", "--config", str(config_path)]) == 0
    record = json.loads(capsys.readouterr().out)
    assert record["state"] == "created"
    assert main(["list", "--root", root]) == 0
    assert json.loads(capsys.readouterr().out)[0]["session_id"] == record["session_id"]
    path = Path(root) / record["session_id"] / "manifest.json"
    before = path.read_bytes()
    assert main(["show", "--root", root, record["session_id"]]) == 0
    output = capsys.readouterr()
    assert json.loads(output.out) == record and output.err == ""
    assert path.read_bytes() == before


@pytest.mark.parametrize("case", ["bad_config", "missing_config", "missing_session", "path_escape", "root_file"])
def test_cli_expected_errors(config_data: dict[str, Any], tmp_path: Path,
                             capsys: pytest.CaptureFixture[str], case: str) -> None:
    path = write_config(tmp_path, config_data)
    if case == "bad_config":
        path.write_text('{')
        args = ["validate-config", "--config", str(path)]
    elif case == "missing_config":
        args = ["create", "--config", str(tmp_path / "missing")]
    elif case == "root_file":
        args = ["list", "--root", str(path)]
    else:
        identifier = str(uuid4()) if case == "missing_session" else "../external"
        args = ["show", "--root", config_data["sessions_root"], identifier]
    assert main(args) == 1
    output = capsys.readouterr()
    assert output.out == "" and output.err.startswith("Erro: ")
    assert "Traceback" not in output.err


def test_cli_catalog_marks_partial_errors(config_data: dict[str, Any], tmp_path: Path,
                                         capsys: pytest.CaptureFixture[str]) -> None:
    path = write_config(tmp_path, config_data)
    assert main(["create", "--config", str(path)]) == 0
    record = json.loads(capsys.readouterr().out)
    bad_directory = Path(config_data["sessions_root"]) / str(uuid4())
    bad_directory.mkdir()
    (bad_directory / "manifest.json").write_text('{')
    assert main(["list", "--root", config_data["sessions_root"]]) == 0
    entries = json.loads(capsys.readouterr().out)
    assert sorted(entry["status"] for entry in entries) == ["invalid", "valid"]
    assert main(["show", "--root", config_data["sessions_root"], bad_directory.name]) == 1
    assert "JSON inválido" in capsys.readouterr().err
    assert record["session_id"] in [entry["session_id"] for entry in entries]


def test_cli_persistence_failure(config_data: dict[str, Any], tmp_path: Path,
                                 monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    path = write_config(tmp_path, config_data)

    def fail(*args: Any) -> None:
        raise OSError("synthetic write denied")

    monkeypatch.setattr("neuropilot_local.storage.os.replace", fail)
    assert main(["create", "--config", str(path)]) == 1
    output = capsys.readouterr()
    assert output.out == "" and "synthetic write denied" in output.err


@pytest.mark.parametrize("args", [[], ["unknown"], ["create"], ["show", "--root", "."]])
def test_cli_usage_errors(args: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(args)
    assert exc.value.code == 2
    assert "usage:" in capsys.readouterr().err


def test_cli_help(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["--help"])
    assert exc.value.code == 0
    assert "validate-config" in capsys.readouterr().out
