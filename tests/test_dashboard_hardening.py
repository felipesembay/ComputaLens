"""I5a.1: regressions for the audit findings I5A-02 (loopback Host contract), I5A-03 (CLI error sanitization)
and I5A-04 (no ASGI body on refused HEAD requests). See docs/I5A_AUDIT.md.

Synthetic only: tmp_path roots, fictitious secrets and in-memory ASGI calls; the single integration test opens a
connection restricted to loopback addresses.
"""

import asyncio
import http.client
import ipaddress
import json
import socket
import threading
import time
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from neuropilot_local.cli import main
from neuropilot_local.dashboard_api import create_app
from neuropilot_local.dashboard_service import DashboardService
from neuropilot_local.errors import ValidationError
from test_dashboard_api import PORT, assert_security_headers, call, error_code
from test_dashboard_service import forbid_tools_and_sensors  # noqa: F401

REAL_CONNECT = socket.socket.connect
REAL_CREATE_CONNECTION = socket.create_connection
HEALTH = "/api/v1/health"


@pytest.fixture
def root(tmp_path: Path) -> Path:
    path = tmp_path / "sessions"
    path.mkdir()
    return path


def app_for(root: Path, **kwargs: Any) -> Any:
    return create_app(DashboardService(root), port=PORT, **kwargs)


# ----------------------------------------------------------------------------- I5A-02: loopback Host contract

@pytest.mark.parametrize("bound", ["127.0.0.2", "127.1.2.3"])
def test_bound_loopback_address_is_accepted_as_host_and_origin(root: Path, bound: str) -> None:
    app = app_for(root, host=bound)
    own = f"{bound}:{PORT}"
    assert call(app, "GET", HEALTH, headers={"Host": own}).status_code == 200
    assert call(app, "GET", HEALTH, headers={"Host": own, "Origin": f"http://{own}"}).status_code == 200


@pytest.mark.parametrize("host", [f"LOCALHOST:{PORT}", f"LocalHost:{PORT}"])
def test_host_name_comparison_ignores_case(root: Path, host: str) -> None:
    assert call(app_for(root), "GET", HEALTH, headers={"Host": host}).status_code == 200


def test_origin_scheme_and_host_comparison_ignores_case(root: Path) -> None:
    headers = {"Host": f"localhost:{PORT}", "Origin": f"HTTP://LOCALHOST:{PORT}"}
    assert call(app_for(root), "GET", HEALTH, headers=headers).status_code == 200


@pytest.mark.parametrize("host", [f"127.0.0.3:{PORT}", f"evil.example:{PORT}", f"192.168.0.10:{PORT}",
                                  f"0.0.0.0:{PORT}", "127.0.0.2:1", "127.0.0.2", f"127.0.0.2.evil.example:{PORT}"])
def test_other_hosts_stay_refused_on_a_specific_bind(root: Path, host: str) -> None:
    response = call(app_for(root, host="127.0.0.2"), "GET", HEALTH, headers={"Host": host})
    assert response.status_code == 400 and error_code(response) == "host_not_allowed"
    assert_security_headers(response)


@pytest.mark.parametrize("origin", [f"http://127.0.0.3:{PORT}", f"https://127.0.0.2:{PORT}", "null",
                                    f"http://evil.example:{PORT}"])
def test_other_origins_stay_refused_on_a_specific_bind(root: Path, origin: str) -> None:
    headers = {"Host": f"127.0.0.2:{PORT}", "Origin": origin}
    response = call(app_for(root, host="127.0.0.2"), "GET", HEALTH, headers=headers)
    assert response.status_code == 403 and error_code(response) == "origin_not_allowed"


def test_default_application_does_not_accept_every_loopback_address(root: Path) -> None:
    response = call(app_for(root), "GET", HEALTH, headers={"Host": f"127.0.0.2:{PORT}"})
    assert response.status_code == 400


@pytest.mark.parametrize("host", ["0.0.0.0", "::", "192.168.0.10", "example.com", ""])
def test_application_refuses_a_non_loopback_bound_address(root: Path, host: str) -> None:
    with pytest.raises(ValueError, match="loopback"):
        app_for(root, host=host)


@pytest.fixture
def loopback_only(monkeypatch: pytest.MonkeyPatch) -> None:
    """Allow connections exclusively to loopback addresses (still no external network)."""
    def connect(self: socket.socket, address: Any) -> Any:
        assert ipaddress.ip_address(address[0]).is_loopback, address
        return REAL_CONNECT(self, address)

    def create_connection(address: Any, *args: Any, **kwargs: Any) -> Any:
        assert ipaddress.ip_address(address[0]).is_loopback, address
        return REAL_CREATE_CONNECTION(address, *args, **kwargs)

    monkeypatch.setattr(socket.socket, "connect", connect)
    monkeypatch.setattr(socket, "create_connection", create_connection)


@pytest.mark.usefixtures("loopback_only")
def test_server_answers_on_the_url_it_announces(root: Path) -> None:
    from neuropilot_local.dashboard_server import DashboardServer, validate_server_config
    server = DashboardServer(validate_server_config(root, "127.0.0.2", 0))
    thread = threading.Thread(target=server.serve, daemon=True)
    thread.start()
    try:
        deadline = time.monotonic() + 10
        while not server.started and time.monotonic() < deadline:
            time.sleep(0.02)
        assert server.started and server.url == f"http://127.0.0.2:{server.port}/"
        connection = http.client.HTTPConnection("127.0.0.2", server.port, timeout=5)
        try:
            connection.request("GET", HEALTH, headers={"Origin": server.url.rstrip("/")})
            response = connection.getresponse()
            status, body = response.status, response.read()
        finally:
            connection.close()
        assert status == 200, body
        assert json.loads(body)["read_only"] is True
    finally:
        server.stop()
        thread.join(timeout=10)
    assert not thread.is_alive()


# ----------------------------------------------------------------------------- I5A-03: CLI error sanitization

PRIVATE = ("/home/alice", "hunter2", "abc123", "Traceback")


def failing_server(monkeypatch: pytest.MonkeyPatch, error: BaseException) -> None:
    """A server that binds nothing and fails while serving."""
    from neuropilot_local import dashboard_server

    class Failing:
        url = "http://127.0.0.1:8765/"

        def __init__(self, config: Any) -> None:
            pass

        def serve(self) -> None:
            raise error

    monkeypatch.setattr(dashboard_server, "DashboardServer", Failing)


@pytest.mark.parametrize("make_error", [
    lambda root: OSError(5, f"falha em /home/alice/privado e {root}/x token=abc123"),
    lambda root: OSError(f"falha em {root}/x password=hunter2"),
    lambda root: PermissionError(13, "Permission denied", "/home/alice/privado"),
    lambda root: ValidationError(f"falha em {root} e /home/alice/privado password=hunter2"),
    lambda root: RuntimeError(f"diagnóstico bruto {root} /home/alice password=hunter2"),
], ids=["oserror", "oserror-without-strerror", "oserror-with-filename", "project-error", "unexpected"])
def test_serve_failure_is_sanitized(root: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
                                    make_error: Any) -> None:
    failing_server(monkeypatch, make_error(root))
    assert main(["dashboard", "--root", str(root)]) == 1
    out, err = capsys.readouterr()
    assert err.startswith("Erro:") and "encerrado" not in err
    for private in (*PRIVATE, str(root)):
        assert private not in out + err, private


def test_interrupt_while_serving_keeps_its_exit_code(root: Path, monkeypatch: pytest.MonkeyPatch,
                                                     capsys: pytest.CaptureFixture[str]) -> None:
    failing_server(monkeypatch, KeyboardInterrupt())
    assert main(["dashboard", "--root", str(root)]) == 130
    assert "Traceback" not in capsys.readouterr().err


def test_relative_root_is_redacted_from_errors(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                               capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "dados" / "privados").mkdir(parents=True)
    failing_server(monkeypatch, ValidationError("falha ao ler dados/privados"))
    assert main(["dashboard", "--root", "dados/privados"]) == 1
    err = capsys.readouterr().err
    assert "dados/privados" not in err and "<raiz>" in err


def test_current_directory_root_does_not_mangle_messages(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                                         capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.chdir(tmp_path)
    failing_server(monkeypatch, ValidationError("Falha genérica. Tente novamente."))
    assert main(["dashboard", "--root", "."]) == 1
    assert "Erro: Falha genérica. Tente novamente." in capsys.readouterr().err


# ----------------------------------------------------------------------------- I5A-04: HEAD carries no body

def raw_call(app: Any, method: str, headers: list[tuple[bytes, bytes]]) -> tuple[int, dict[bytes, bytes], bytes]:
    """Invoke the ASGI application directly, without any server or client that would discard a HEAD body."""
    messages: list[dict[str, Any]] = []
    scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": method, "scheme": "http",
             "path": HEALTH, "raw_path": HEALTH.encode(), "query_string": b"", "root_path": "", "headers": headers,
             "client": ("127.0.0.1", 50000), "server": ("127.0.0.1", PORT)}

    async def receive() -> dict[str, Any]:
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message: dict[str, Any]) -> None:
        messages.append(message)

    asyncio.run(app(scope, receive, send))
    start = messages[0]
    body = b"".join(m.get("body", b"") for m in messages if m["type"] == "http.response.body")
    return start["status"], dict(start["headers"]), body


OWN_HOST = (b"host", f"127.0.0.1:{PORT}".encode())


@pytest.mark.parametrize("headers, status", [
    ([(b"host", b"evil.example")], 400),
    ([], 400),
    ([OWN_HOST, (b"origin", b"http://evil.example")], 403),
    ([OWN_HOST, (b"sec-fetch-site", b"cross-site")], 403),
], ids=["wrong-host", "missing-host", "wrong-origin", "cross-site"])
def test_refused_head_has_the_get_status_and_headers_but_no_body(
        root: Path, headers: list[tuple[bytes, bytes]], status: int) -> None:
    app = app_for(root)
    get_status, get_headers, get_body = raw_call(app, "GET", headers)
    head_status, head_headers, head_body = raw_call(app, "HEAD", headers)
    assert get_status == head_status == status
    assert get_body and head_body == b""
    assert head_headers == get_headers
    assert head_headers[b"content-length"] == str(len(get_body)).encode()
    assert head_headers[b"x-frame-options"] == b"DENY"


def test_accepted_head_still_has_no_body(root: Path) -> None:
    status, headers, body = raw_call(app_for(root), "HEAD", [OWN_HOST])
    assert status == 200 and body == b"" and int(headers[b"content-length"]) > 0
