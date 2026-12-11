"""I5b CP-2: optional static integration of the local dashboard (``static_dir`` / ``--static-dir``).

Synthetic and generic only: a hand-written ``dist/`` (one index.html and tiny placeholder assets) and the
session fixtures of the previous increments, all in tmp_path. No front-end build, browser, tools or sensors.
The expected policies are transcribed from the plan (docs/I5B_PLAN.md, section 9.1).
"""

import asyncio
import json
import os
import socket
import threading
import time
from pathlib import Path
from typing import Any, Callable

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from neuropilot_local import cli, dashboard_api
from neuropilot_local.cli import build_parser, main
from neuropilot_local.config import Configuration
from neuropilot_local.dashboard_api import INDEX_HTML, create_app
from neuropilot_local.dashboard_service import DashboardService
from neuropilot_local.errors import ValidationError
from test_dashboard_api import PORT, call, error_code
from test_dashboard_cli import get, loopback_only  # noqa: F401
from test_dashboard_service import forbid_tools_and_sensors, tree_snapshot  # noqa: F401
from test_report import Session

STRICT_CSP = ("default-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; "
              "object-src 'none'")
MEDIA_CSP = ("default-src 'none'; media-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; "
             "object-src 'none'")
SPA_CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; media-src 'self'; "
           "font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; "
           "object-src 'none'")

SID = "00000000-0000-4000-8000-000000000001"
SPA_PATHS = ["/", "/files", "/about", f"/sessions/{SID}", "/integrity", f"/integrity/{SID}", "/resources",
             f"/resources/{SID}", "/playback", f"/playback/{SID}"]
INDEX = (b'<!DOCTYPE html>\n<html lang="pt-BR"><head><meta charset="utf-8"><title>Fixture</title>\n'
         b'<link rel="stylesheet" href="/assets/app.css"><script type="module" src="/assets/app.js"></script>\n'
         b'</head><body><div id="root">fixture sintetica</div></body></html>\n')
ASSETS = {
    "app.js": (b"export const fixture = 1;\n", "text/javascript; charset=utf-8"),
    "app.css": (b"body { margin: 0 }\n", "text/css; charset=utf-8"),
    "icon.svg": (b"<svg/>\n", "image/svg+xml"),
    "pixel.png": (b"\x89PNG synthetic", "image/png"),
    "font.woff2": (b"wOF2 synthetic", "font/woff2"),
    "favicon.ico": (b"\x00\x00\x01\x00 synthetic", "image/x-icon"),
    "chunks/page-Ab_1.js": (b"export default 2;\n", "text/javascript; charset=utf-8"),
}
SECRET = b"SEGREDO-SINTETICO-FORA-DE-ASSETS"


@pytest.fixture
def root(config: Configuration) -> Path:
    config.sessions_root.mkdir(parents=True, exist_ok=True)
    return config.sessions_root


@pytest.fixture
def make(config: Configuration) -> Callable[..., Session]:
    return lambda **kwargs: Session(config, **kwargs)


@pytest.fixture
def dist(tmp_path: Path) -> Path:
    directory = tmp_path / "dist"
    (directory / "assets" / "chunks").mkdir(parents=True)
    (directory / "index.html").write_bytes(INDEX)
    for name, (content, _) in ASSETS.items():
        (directory / "assets" / name).write_bytes(content)
    (directory / "secret.js").write_bytes(SECRET)
    (tmp_path / "outside").mkdir()
    (tmp_path / "outside" / "secret.js").write_bytes(SECRET)
    return directory


@pytest.fixture
def plain(root: Path) -> Any:
    """The application exactly as I5a built it: no static_dir argument at all."""
    return create_app(DashboardService(root), port=PORT)


@pytest.fixture
def app(root: Path, dist: Path) -> Any:
    return create_app(DashboardService(root), port=PORT, static_dir=dist)


def raw_get(app: Any, path: str) -> tuple[int, dict[str, str], bytes]:
    """GET with the decoded path exactly as given: no client normalizes ``..`` or empty segments away."""
    messages: list[dict[str, Any]] = []
    scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": "GET", "scheme": "http",
             "path": path, "raw_path": path.encode(), "query_string": b"", "root_path": "",
             "headers": [(b"host", f"127.0.0.1:{PORT}".encode())], "client": ("127.0.0.1", 50000),
             "server": ("127.0.0.1", PORT)}

    async def receive() -> dict[str, Any]:
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message: dict[str, Any]) -> None:
        messages.append(message)

    asyncio.run(app(scope, receive, send))
    headers = {name.decode().lower(): value.decode() for name, value in messages[0]["headers"]}
    body = b"".join(m.get("body", b"") for m in messages if m["type"] == "http.response.body")
    return messages[0]["status"], headers, body


def assert_headers(response: Any, policy: str) -> None:
    assert response.headers.get_list("content-security-policy") == [policy]
    assert response.headers.get_list("cache-control") == ["no-store"]
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["referrer-policy"] == "no-referrer"
    assert response.headers["cross-origin-resource-policy"] == "same-origin"
    assert not any(name.startswith("access-control-") for name in response.headers)


def assert_not_found(response: Any) -> None:
    assert response.status_code == 404, response.text
    assert response.headers["content-type"] == "application/json"
    assert error_code(response) == "not_found"
    assert_headers(response, STRICT_CSP)


# ----------------------------------------------------------------------------- without static_dir (I5a preserved)

def test_without_static_dir_index_is_the_i5a_page(plain: Any) -> None:
    response = call(plain, "GET", "/")
    assert response.status_code == 200 and response.content == INDEX_HTML.encode()
    assert_headers(response, STRICT_CSP)


@pytest.mark.parametrize("path", [*SPA_PATHS[1:], "/assets/app.js"])
def test_without_static_dir_interface_routes_do_not_exist(plain: Any, path: str) -> None:
    assert_not_found(call(plain, "GET", path))


def test_none_is_the_same_as_omitting_static_dir(root: Path) -> None:
    app = create_app(DashboardService(root), port=PORT, static_dir=None)
    assert call(app, "GET", "/").content == INDEX_HTML.encode()
    assert_not_found(call(app, "GET", "/files"))


def test_a_build_directory_is_never_discovered(root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "frontend" / "dist").mkdir(parents=True)
    (tmp_path / "frontend" / "dist" / "index.html").write_bytes(INDEX)
    monkeypatch.chdir(tmp_path)
    app = create_app(DashboardService(root), port=PORT)
    assert call(app, "GET", "/").content == INDEX_HTML.encode()
    assert_not_found(call(app, "GET", "/files"))


# ----------------------------------------------------------------------------- interface routes

@pytest.mark.parametrize("path", SPA_PATHS)
def test_each_allowlisted_route_serves_the_configured_index(app: Any, path: str) -> None:
    response = call(app, "GET", path)
    assert response.status_code == 200 and response.content == INDEX
    assert response.headers["content-type"] == "text/html; charset=utf-8"
    assert_headers(response, SPA_CSP)
    head = call(app, "HEAD", path)
    assert head.status_code == 200 and head.content == b""
    assert head.headers["content-length"] == str(len(INDEX))
    assert_headers(head, SPA_CSP)


@pytest.mark.parametrize("path", [
    "/sessions", "/sessions/", "/files/", "/about/", f"/sessions/{SID}/", "/integrity/", f"/playback/{SID}/",
    "/resources/a/b", "/files//", "/integrity//", f"/sessions/{SID}//", "/overview", "/index.html",
    "/secret.js", "/favicon.ico", "/api", "/api/v1/nothing",
    "/api/v2/health", "/docs", "/redoc", "/etc/passwd", "/assets", "/assets/", "/static/app.js",
])
def test_everything_outside_the_allowlist_stays_a_json_404(app: Any, path: str) -> None:
    assert_not_found(call(app, "GET", path))


@pytest.mark.parametrize("path", ["//", "///"])
def test_bare_slashes_are_not_an_interface_route(app: Any, path: str) -> None:
    status, headers, body = raw_get(app, path)  # An HTTP client would read "//" as a scheme-relative URL.
    assert status == 404 and json.loads(body)["error"]["code"] == "not_found"
    assert headers["content-security-policy"] == STRICT_CSP


def test_api_contracts_are_identical_with_and_without_static_dir(
        app: Any, plain: Any, make: Callable[..., Session]) -> None:
    session = make().write()
    for path in ("/api/v1/health", "/api/v1/about", "/api/v1/overview", "/api/v1/sessions",
                 f"/api/v1/sessions/{session.session_id}", f"/api/v1/sessions/{SID}",
                 "/api/v1/sessions/not-a-uuid", "/api/v1/sessions?limit=0", "/api/v1/openapi.json"):
        expected, actual = call(plain, "GET", path), call(app, "GET", path)
        assert (actual.status_code, actual.content) == (expected.status_code, expected.content), path
        assert actual.headers.multi_items() == expected.headers.multi_items(), path
        assert_headers(actual, STRICT_CSP)


# ----------------------------------------------------------------------------- assets

@pytest.mark.parametrize("name", list(ASSETS))
def test_allowlisted_assets_are_served_with_their_type(app: Any, name: str) -> None:
    content, media_type = ASSETS[name]
    response = call(app, "GET", f"/assets/{name}")
    assert response.status_code == 200 and response.content == content
    assert response.headers["content-type"] == media_type
    assert_headers(response, STRICT_CSP)
    head = call(app, "HEAD", f"/assets/{name}")
    assert head.status_code == 200 and head.content == b""
    assert head.headers["content-length"] == str(len(content))


@pytest.mark.parametrize("name", ["page.html", "app.js.map", "data.json", "notes.txt", "noextension", "UPPER.JS",
                                  ".hidden.js"])
def test_other_file_types_are_not_served(app: Any, dist: Path, name: str) -> None:
    (dist / "assets" / name).write_bytes(SECRET)
    response = call(app, "GET", f"/assets/{name}")
    assert_not_found(response)
    assert SECRET not in response.content


@pytest.mark.parametrize("path", [
    "/assets/../secret.js", "/assets/../index.html", "/assets/../../outside/secret.js",
    "/assets/chunks/../../secret.js", "/assets/./app.js", "/assets//app.js", "/assets/chunks//page-Ab_1.js",
    "/assets//etc/passwd", "/assets/..", "/assets/..\\secret.js", "/assets/app.js\x00.css", "/assets/\x00app.js",
    "/assets/chunks", "/assets/chunks/", "/assets/app.js/", "/assets/app.js/x.js", "/assets/missing.js",
    "/assets/" + "a" * 300 + ".js", "/assets/" + "a/" * 40 + "x.js",
])
def test_traversal_and_non_canonical_asset_paths_are_refused(app: Any, path: str) -> None:
    status, headers, body = raw_get(app, path)
    assert status == 404 and json.loads(body)["error"]["code"] == "not_found", (status, body)
    assert headers["content-security-policy"] == STRICT_CSP
    assert SECRET not in body


def test_percent_encoded_traversal_is_refused(app: Any) -> None:
    for path in ("/assets/%2e%2e/secret.js", "/assets/%2e%2e%2fsecret.js", "/assets/..%2f..%2foutside%2fsecret.js"):
        response = call(app, "GET", path)
        assert_not_found(response)
        assert SECRET not in response.content


def test_symlinks_fifos_and_directories_are_not_served(app: Any, dist: Path, tmp_path: Path) -> None:
    assets = dist / "assets"
    (assets / "outside.js").symlink_to(tmp_path / "outside" / "secret.js")
    (assets / "inside.js").symlink_to(assets / "app.js")
    (assets / "linked").symlink_to(tmp_path / "outside", target_is_directory=True)
    os.mkfifo(assets / "pipe.js")  # A blocking open would hang here.
    (assets / "folder.js").mkdir()
    for name in ("outside.js", "inside.js", "linked/secret.js", "pipe.js", "folder.js"):
        response = call(app, "GET", f"/assets/{name}")
        assert_not_found(response)
        assert SECRET not in response.content


def test_assets_directory_replaced_by_a_symlink_is_refused(app: Any, dist: Path, tmp_path: Path) -> None:
    (dist / "assets").rename(dist / "moved")
    (dist / "assets").symlink_to(tmp_path / "outside", target_is_directory=True)
    response = call(app, "GET", "/assets/secret.js")
    assert_not_found(response)
    assert SECRET not in response.content


def test_missing_assets_directory_is_a_404(app: Any, dist: Path) -> None:
    (dist / "assets").rename(dist / "moved")
    assert_not_found(call(app, "GET", "/assets/app.js"))
    assert call(app, "GET", "/").status_code == 200


@pytest.mark.parametrize("path, content", [("/assets/app.js", ASSETS["app.js"][0]), ("/files", INDEX)])
def test_static_files_have_an_explicit_size_limit(app: Any, monkeypatch: pytest.MonkeyPatch, path: str,
                                                  content: bytes) -> None:
    assert dashboard_api.MAX_STATIC_BYTES == 16 * 1024**2
    monkeypatch.setattr(dashboard_api, "MAX_STATIC_BYTES", len(content))
    assert call(app, "GET", path).content == content
    monkeypatch.setattr(dashboard_api, "MAX_STATIC_BYTES", len(content) - 1)
    response = call(app, "GET", path)
    assert response.status_code == 500 and error_code(response) == "response_too_large"
    assert_headers(response, STRICT_CSP)


def test_index_removed_or_replaced_after_start_is_a_404(app: Any, dist: Path, tmp_path: Path) -> None:
    (dist / "index.html").unlink()
    assert_not_found(call(app, "GET", "/files"))
    (dist / "index.html").symlink_to(tmp_path / "outside" / "secret.js")
    response = call(app, "GET", "/")
    assert_not_found(response)
    assert SECRET not in response.content
    assert call(app, "GET", "/api/v1/health").status_code == 200


# ----------------------------------------------------------------------------- static directory validation

def _without_index(base: Path) -> Path:
    (base / "empty").mkdir()
    return base / "empty"


def _index_directory(base: Path) -> Path:
    (base / "bad" / "index.html").mkdir(parents=True)
    return base / "bad"


def _index_fifo(base: Path) -> Path:
    (base / "bad").mkdir()
    os.mkfifo(base / "bad" / "index.html")
    return base / "bad"


def _index_symlink(base: Path) -> Path:
    (base / "bad").mkdir()
    (base / "bad" / "index.html").symlink_to(base / "dist" / "index.html")
    return base / "bad"


def _directory_symlink(base: Path) -> Path:
    (base / "alias").symlink_to(base / "dist", target_is_directory=True)
    return base / "alias"


def _ancestor_symlink(base: Path) -> Path:
    (base / "real").mkdir()
    (base / "dist").rename(base / "real" / "dist")
    (base / "alias").symlink_to(base / "real", target_is_directory=True)
    return base / "alias" / "dist"


INVALID_DIRECTORIES: dict[str, Callable[[Path], Any]] = {
    "missing": lambda base: base / "missing",
    "file": lambda base: base / "dist" / "index.html",
    "without-index": _without_index,
    "index-is-directory": _index_directory,
    "index-is-fifo": _index_fifo,
    "index-is-symlink": _index_symlink,
    "directory-is-symlink": _directory_symlink,
    "ancestor-is-symlink": _ancestor_symlink,
    "empty-text": lambda base: "",
    "null-byte": lambda base: f"{base}/dist\x00",
}


@pytest.mark.parametrize("case", list(INVALID_DIRECTORIES))
def test_invalid_static_directory_is_refused_without_paths(root: Path, dist: Path, tmp_path: Path,
                                                           case: str) -> None:
    from neuropilot_local.dashboard_server import validate_server_config
    value = INVALID_DIRECTORIES[case](tmp_path)
    for attempt in (lambda: create_app(DashboardService(root), port=PORT, static_dir=value),
                    lambda: validate_server_config(root, "127.0.0.1", 0, value)):
        with pytest.raises(ValidationError, match="diretório estático") as refusal:
            attempt()
        assert str(tmp_path) not in str(refusal.value)


# ----------------------------------------------------------------------------- HTTP security preserved

@pytest.mark.parametrize("path", ["/", "/files", "/assets/app.js"])
def test_local_access_controls_cover_static_responses(app: Any, path: str) -> None:
    refusals = [({"host": "evil.example"}, 400, "host_not_allowed"),
                ({"origin": "http://evil.example"}, 403, "origin_not_allowed"),
                ({"sec-fetch-site": "cross-site"}, 403, "origin_not_allowed"),
                ({"sec-fetch-site": "same-site"}, 403, "origin_not_allowed")]
    for headers, status, code in refusals:
        response = call(app, "GET", path, headers=headers)
        assert (response.status_code, error_code(response)) == (status, code), headers
        assert_headers(response, STRICT_CSP)
    for method in ("POST", "PUT", "DELETE", "OPTIONS"):
        response = call(app, method, path)
        assert response.status_code == 405 and response.headers["allow"] == "GET, HEAD", method
        assert_headers(response, STRICT_CSP)
    for site in ("same-origin", "none"):
        headers = {"origin": f"http://127.0.0.1:{PORT}", "sec-fetch-site": site}
        assert call(app, "GET", path, headers=headers).status_code == 200, site


# ----------------------------------------------------------------------------- media policy

def test_media_policy_allows_same_origin_playback_only_with_static_dir(
        app: Any, plain: Any, make: Callable[..., Session]) -> None:
    session = make().write()
    url = f"/api/v1/sessions/{session.session_id}/media"
    for method, headers, status in (("GET", None, 200), ("HEAD", None, 200), ("GET", {"range": "bytes=0-3"}, 206)):
        response = call(app, method, url, headers=headers)
        assert response.status_code == status
        assert_headers(response, MEDIA_CSP)
        unchanged = call(plain, method, url, headers=headers)
        assert unchanged.content == response.content
        assert_headers(unchanged, STRICT_CSP)


def test_media_errors_keep_the_strict_policy(app: Any, make: Callable[..., Session]) -> None:
    active = make(state="recording").write()
    done = make().write()
    for session_id, headers, status in ((active.session_id, None, 409), (SID, None, 404),
                                        (done.session_id, {"range": "bytes=999999999-"}, 416)):
        response = call(app, "GET", f"/api/v1/sessions/{session_id}/media", headers=headers)
        assert response.status_code == status
        assert_headers(response, STRICT_CSP)


# ----------------------------------------------------------------------------- read-only

def test_static_requests_have_no_side_effects(app: Any, tmp_path: Path, make: Callable[..., Session]) -> None:
    session = make().write()
    before = tree_snapshot(tmp_path)
    for path in (*SPA_PATHS, *(f"/assets/{name}" for name in ASSETS), "/assets/missing.js",
                 f"/api/v1/sessions/{session.session_id}/media"):
        call(app, "GET", path)
        call(app, "HEAD", path)
    assert tree_snapshot(tmp_path) == before


# ----------------------------------------------------------------------------- server configuration and CLI

def test_server_config_static_dir_is_optional(root: Path, dist: Path) -> None:
    from neuropilot_local.dashboard_server import ServerConfig, validate_server_config
    assert ServerConfig(root, "127.0.0.1", 0).static_dir is None
    assert validate_server_config(root, "127.0.0.1", 0).static_dir is None
    assert validate_server_config(root, "127.0.0.1", 0, dist).static_dir == dist


def test_socket_is_closed_if_the_static_directory_disappears(root: Path, dist: Path,
                                                             monkeypatch: pytest.MonkeyPatch) -> None:
    from neuropilot_local.dashboard_server import DashboardServer, validate_server_config
    config = validate_server_config(root, "127.0.0.1", 0, dist)
    (dist / "index.html").unlink()
    created: list[socket.socket] = []

    class Recorded(socket.socket):
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            super().__init__(*args, **kwargs)
            created.append(self)

    monkeypatch.setattr(socket, "socket", Recorded)
    with pytest.raises(ValidationError, match="diretório estático"):
        DashboardServer(config)
    assert all(item.fileno() == -1 for item in created)


@pytest.mark.usefixtures("loopback_only")
def test_real_server_serves_interface_assets_and_api_on_loopback(root: Path, dist: Path) -> None:
    from neuropilot_local.dashboard_server import DashboardServer, validate_server_config
    server = DashboardServer(validate_server_config(root, "127.0.0.1", 0, dist))
    thread = threading.Thread(target=server.serve, daemon=True)
    thread.start()
    try:
        deadline = time.monotonic() + 10
        while not server.started and time.monotonic() < deadline:
            time.sleep(0.02)
        assert server.started
        status, headers, body = get(server.port, "/files")
        assert (status, body) == (200, INDEX) and headers["content-security-policy"] == SPA_CSP
        status, headers, body = get(server.port, "/assets/app.js")
        assert (status, body) == (200, ASSETS["app.js"][0]) and headers["cache-control"] == "no-store"
        status, headers, _ = get(server.port, "/api/v1/health")
        assert status == 200 and headers["content-security-policy"] == STRICT_CSP
    finally:
        server.stop()
        thread.join(timeout=10)
    assert not thread.is_alive()


def test_parser_static_dir_is_optional_and_has_no_default() -> None:
    assert build_parser().parse_args(["dashboard", "--root", "x"]).static_dir is None
    args = build_parser().parse_args(["dashboard", "--root", "x", "--static-dir", "d"])
    assert args.static_dir == "d"


def fake_server(monkeypatch: pytest.MonkeyPatch, error: Exception | None = None) -> list[Any]:
    """Captures the configuration the CLI builds; binds nothing."""
    from neuropilot_local import dashboard_server
    configs: list[Any] = []

    class Fake:
        url = "http://127.0.0.1:8765/"

        def __init__(self, config: Any) -> None:
            configs.append(config)

        def serve(self) -> None:
            if error is not None:
                raise error

    monkeypatch.setattr(dashboard_server, "DashboardServer", Fake)
    return configs


def test_cli_passes_only_an_explicit_static_dir(root: Path, dist: Path, tmp_path: Path,
                                                monkeypatch: pytest.MonkeyPatch,
                                                capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / "frontend" / "dist").mkdir(parents=True)
    (tmp_path / "frontend" / "dist" / "index.html").write_bytes(INDEX)
    monkeypatch.chdir(tmp_path)
    configs = fake_server(monkeypatch)
    assert main(["dashboard", "--root", str(root)]) == 0
    assert main(["dashboard", "--root", str(root), "--static-dir", "dist"]) == 0
    assert [config.static_dir for config in configs] == [None, dist]
    assert str(tmp_path) not in "".join(capsys.readouterr())


@pytest.mark.parametrize("value", ["nao-existe", "", "sessions"])
def test_cli_refuses_an_invalid_static_dir_before_binding(
        root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
        value: str) -> None:
    monkeypatch.chdir(tmp_path)
    configs = fake_server(monkeypatch)
    assert main(["dashboard", "--root", str(root), "--static-dir", value]) == 1
    err = capsys.readouterr().err
    assert err.startswith("Erro: diretório estático") and str(tmp_path) not in err and not configs


def test_cli_redacts_the_static_dir_from_server_errors(root: Path, dist: Path, monkeypatch: pytest.MonkeyPatch,
                                                       capsys: pytest.CaptureFixture[str]) -> None:
    fake_server(monkeypatch, ValidationError(f"falha ao ler {dist}"))
    assert main(["dashboard", "--root", str(root), "--static-dir", str(dist)]) == 1
    err = capsys.readouterr().err
    assert str(dist) not in err and "<raiz>" in err


def test_cli_module_still_imports_nothing_optional_at_top_level() -> None:
    source = Path(cli.__file__).read_text(encoding="utf-8")
    assert not [line for line in source.splitlines() if line.startswith(("from .dashboard", "import fastapi"))]
