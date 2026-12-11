"""I5a: `dashboard` command, loopback-only server lifecycle and optional dependencies (A01).

The autouse barrier of conftest.py blocks every connection and subprocess. Only the integration tests below
re-enable them, narrowly: connections to loopback addresses and a child process running this package's own
`dashboard` command on a synthetic tmp_path root.
"""

import ast
import http.client
import ipaddress
import json
import os
import select
import signal
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any, Callable

import pytest

from neuropilot_local import cli
from neuropilot_local.cli import build_parser, main
from neuropilot_local.config import Configuration
from test_report import Session

REAL_CONNECT = socket.socket.connect
REAL_CREATE_CONNECTION = socket.create_connection
REAL_POPEN = subprocess.Popen
SRC = Path(__file__).resolve().parents[1] / "src"
DASHBOARD_MODULES = ("neuropilot_local.dashboard_schemas", "neuropilot_local.dashboard_service",
                     "neuropilot_local.dashboard_api", "neuropilot_local.dashboard_server")
OPTIONAL = ("fastapi", "pydantic", "pydantic_core", "uvicorn", "starlette")


@pytest.fixture
def root(config: Configuration) -> Path:
    config.sessions_root.mkdir(parents=True, exist_ok=True)
    return config.sessions_root


@pytest.fixture
def make(config: Configuration) -> Callable[..., Session]:
    return lambda **kwargs: Session(config, **kwargs)


@pytest.fixture
def loopback_only(monkeypatch: pytest.MonkeyPatch) -> None:
    """Allow connections exclusively to loopback addresses (still no external network)."""
    def connect(self: socket.socket, address: Any) -> Any:
        assert ipaddress.ip_address(address[0]).is_loopback, address
        return REAL_CONNECT(self, address)

    def create_connection(address: Any, *args: Any, **kwargs: Any) -> Any:
        assert address[0] in ("127.0.0.1", "::1", "localhost"), address
        return REAL_CREATE_CONNECTION(address, *args, **kwargs)

    monkeypatch.setattr(socket.socket, "connect", connect)
    monkeypatch.setattr(socket, "create_connection", create_connection)


def get(port: int, path: str, host: str = "127.0.0.1") -> tuple[int, dict[str, str], bytes]:
    connection = http.client.HTTPConnection(host, port, timeout=5)
    try:
        connection.request("GET", path)
        response = connection.getresponse()
        return response.status, {k.lower(): v for k, v in response.getheaders()}, response.read()
    finally:
        connection.close()


# ----------------------------------------------------------------------------- parser and validation (Q7)

def test_parser_defaults() -> None:
    args = build_parser().parse_args(["dashboard", "--root", "x"])
    assert args.host == "127.0.0.1" and args.port == 8765 and args.root == "x"
    with pytest.raises(SystemExit):
        build_parser().parse_args(["dashboard"])  # The root is always explicit.


def test_previous_commands_are_still_registered() -> None:
    parser = build_parser()
    for argv in (["validate-config", "--config", "c"], ["create", "--config", "c"], ["list", "--root", "r"],
                 ["show", "--root", "r", "id"], ["record", "--config", "c", "--confirm-capture"],
                 ["analyze", "--root", "r", "id"], ["report", "--root", "r", "id"]):
        assert parser.parse_args(argv).command == argv[0]


@pytest.mark.parametrize("host", ["0.0.0.0", "::", "192.168.0.10", "example.com", "10.0.0.1", "", "127.0.0.1 "])
def test_non_loopback_hosts_are_refused(root: Path, host: str, capsys: pytest.CaptureFixture[str],
                                        monkeypatch: pytest.MonkeyPatch) -> None:
    from neuropilot_local import dashboard_server
    monkeypatch.setattr(dashboard_server, "DashboardServer", lambda *a, **k: pytest.fail("must not bind"))
    assert main(["dashboard", "--root", str(root), "--host", host]) == 1
    assert "loopback" in capsys.readouterr().err


@pytest.mark.parametrize("port", ["80", "1023", "65536", "-1"])
def test_privileged_or_invalid_ports_are_refused(root: Path, port: str, capsys: pytest.CaptureFixture[str],
                                                 monkeypatch: pytest.MonkeyPatch) -> None:
    from neuropilot_local import dashboard_server
    monkeypatch.setattr(dashboard_server, "DashboardServer", lambda *a, **k: pytest.fail("must not bind"))
    assert main(["dashboard", "--root", str(root), "--port", port]) == 1
    assert "porta" in capsys.readouterr().err.lower()


def test_validate_server_config_accepts_loopback_and_port_zero(root: Path) -> None:
    from neuropilot_local.dashboard_server import validate_server_config
    assert validate_server_config(root, "127.0.0.1", 0).port == 0
    assert validate_server_config(root, "localhost", 8765).host == "127.0.0.1"
    assert validate_server_config(root, "::1", 1024).host == "::1"
    assert validate_server_config(root, "127.0.0.2", 65535).port == 65535


def test_missing_root_is_refused_and_not_created(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    missing = tmp_path / "missing"
    assert main(["dashboard", "--root", str(missing), "--port", "0"]) == 1
    assert not missing.exists()
    err = capsys.readouterr().err
    assert err.startswith("Erro:") and str(tmp_path) not in err


# ----------------------------------------------------------------------------- optional dependencies (A01)

def test_cli_has_no_top_level_dashboard_imports() -> None:
    tree = ast.parse(Path(cli.__file__).read_text(encoding="utf-8"))
    names: list[str] = []
    for node in tree.body:
        if isinstance(node, ast.Import):
            names += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            names.append(node.module or "")
    assert not [name for name in names if "dashboard" in name or name.split(".")[0] in OPTIONAL]


@pytest.fixture
def without_dashboard_dependencies(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in list(sys.modules):
        if name in DASHBOARD_MODULES or name.split(".")[0] in OPTIONAL:
            monkeypatch.delitem(sys.modules, name)
    for name in OPTIONAL:
        monkeypatch.setitem(sys.modules, name, None)  # Any import now raises ModuleNotFoundError.


@pytest.mark.usefixtures("without_dashboard_dependencies")
def test_dashboard_reports_missing_dependencies_clearly(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["dashboard", "--root", str(root)]) == 1
    err = capsys.readouterr().err
    assert "requirements-dashboard.txt" in err and "Traceback" not in err and str(root) not in err


@pytest.mark.usefixtures("without_dashboard_dependencies")
def test_previous_commands_work_without_dashboard_dependencies(
        config_data: dict[str, Any], tmp_path: Path, make: Callable[..., Session],
        capsys: pytest.CaptureFixture[str]) -> None:
    config_file = tmp_path / "config.json"
    config_file.write_text(json.dumps(config_data), encoding="utf-8")
    root = config_data["sessions_root"]
    assert main(["validate-config", "--config", str(config_file)]) == 0
    assert main(["create", "--config", str(config_file)]) == 0
    assert main(["list", "--root", root]) == 0
    session = make().write()
    assert main(["show", "--root", root, session.session_id]) == 0
    assert main(["report", "--root", root, session.session_id]) == 0
    assert main(["analyze", "--root", root, "not-a-uuid"]) == 1  # Validation path, no tools executed.
    assert main(["record", "--config", str(tmp_path / "absent.json"), "--confirm-capture"]) == 1
    assert not [name for name in DASHBOARD_MODULES if sys.modules.get(name) is not None]
    assert all(sys.modules.get(name) is None for name in OPTIONAL)


# ----------------------------------------------------------------------------- loopback lifecycle

@pytest.mark.usefixtures("loopback_only")
def test_server_serves_on_loopback_and_stops_in_order(root: Path, make: Callable[..., Session]) -> None:
    from neuropilot_local.dashboard_server import DashboardServer, validate_server_config
    make().write()
    server = DashboardServer(validate_server_config(root, "127.0.0.1", 0))
    assert server.port > 0 and server.url == f"http://127.0.0.1:{server.port}/"
    thread = threading.Thread(target=server.serve, daemon=True)
    thread.start()
    try:
        deadline = time.monotonic() + 10
        while not server.started and time.monotonic() < deadline:
            time.sleep(0.02)
        assert server.started
        status, headers, body = get(server.port, "/api/v1/health")
        assert status == 200 and json.loads(body)["read_only"] is True
        assert headers["x-frame-options"] == "DENY" and "server" not in headers
        status, _, body = get(server.port, "/api/v1/sessions")
        assert status == 200 and json.loads(body)["total"] == 1
    finally:
        server.stop()
        thread.join(timeout=10)
    assert not thread.is_alive()
    probe = socket.socket()
    try:
        with pytest.raises(OSError):
            probe.connect(("127.0.0.1", server.port))
    finally:
        probe.close()


def test_server_socket_is_bound_to_loopback_only(root: Path) -> None:
    from neuropilot_local.dashboard_server import DashboardServer, validate_server_config
    server = DashboardServer(validate_server_config(root, "127.0.0.1", 0))
    try:
        assert ipaddress.ip_address(server.socket.getsockname()[0]).is_loopback
    finally:
        server.close()


def test_port_in_use_is_reported_cleanly(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    holder = socket.socket()
    holder.bind(("127.0.0.1", 0))
    holder.listen()
    try:
        assert main(["dashboard", "--root", str(root), "--port", str(holder.getsockname()[1])]) == 1
    finally:
        holder.close()
    err = capsys.readouterr().err
    assert err.startswith("Erro:") and "Traceback" not in err


@pytest.mark.usefixtures("loopback_only")
@pytest.mark.parametrize("stop_signal", [signal.SIGINT, signal.SIGTERM])
def test_cli_foreground_process_stops_in_order_on_signal(root: Path, monkeypatch: pytest.MonkeyPatch,
                                                          stop_signal: int) -> None:
    monkeypatch.setattr(subprocess, "Popen", REAL_POPEN)
    env = {"PATH": os.environ.get("PATH", ""), "PYTHONPATH": str(SRC), "LANG": "C.UTF-8"}
    process = subprocess.Popen([sys.executable, "-m", "neuropilot_local", "dashboard", "--root", str(root),
                                "--port", "0"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    try:
        ready, _, _ = select.select([process.stdout], [], [], 20)
        assert ready, "dashboard did not announce its URL"
        line = process.stdout.readline().decode()  # type: ignore[union-attr]
        assert "http://127.0.0.1:" in line and str(root) not in line
        port = int(line.split("http://127.0.0.1:")[1].split("/")[0])
        status, _, _ = get(port, "/api/v1/health")
        assert status == 200
        process.send_signal(stop_signal)
        returncode = process.wait(timeout=10)  # Orderly stop well under the 10 s bound.
    finally:
        if process.poll() is None:
            process.kill()
        out, err = process.communicate()  # Always reaps the child and closes both pipes.
    assert returncode == 0, err.decode()
    assert "Traceback" not in err.decode() and str(root) not in (out + err).decode()
    assert "encerrado" in err.decode()
