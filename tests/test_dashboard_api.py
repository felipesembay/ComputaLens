"""I5a: versioned read-only REST API of the local dashboard (dashboard_api).

Requests go through ``httpx.ASGITransport`` in memory (no socket); loopback integration lives in
test_dashboard_cli.py. Synthetic sessions only (tmp_path); fictitious secrets prove nothing private leaks.
"""

import asyncio
import json
from pathlib import Path
from typing import Any, Callable

import pytest

pytest.importorskip("fastapi")
httpx = pytest.importorskip("httpx")

import neuropilot_local
from neuropilot_local.config import Configuration
from neuropilot_local.dashboard_api import create_app
from neuropilot_local.dashboard_service import DashboardLimits, DashboardService
from test_dashboard_service import SECRETS, forbid_tools_and_sensors, reported, tree_snapshot  # noqa: F401
from test_report import Session

PORT = 8765
BASE = f"http://127.0.0.1:{PORT}"
API_HEADERS = ("content-security-policy", "x-content-type-options", "referrer-policy", "x-frame-options",
               "cache-control")


def call(app: Any, method: str, path: str, *, headers: dict[str, str] | None = None, base: str = BASE,
         raise_app_exceptions: bool = True) -> Any:
    async def go() -> Any:
        transport = httpx.ASGITransport(app=app, raise_app_exceptions=raise_app_exceptions)
        async with httpx.AsyncClient(transport=transport, base_url=base) as client:
            return await client.request(method, path, headers=headers)
    return asyncio.run(go())


@pytest.fixture
def make(config: Configuration) -> Callable[..., Session]:
    return lambda **kwargs: Session(config, **kwargs)


@pytest.fixture
def root(config: Configuration) -> Path:
    config.sessions_root.mkdir(parents=True, exist_ok=True)
    return config.sessions_root


@pytest.fixture
def app(root: Path) -> Any:
    return create_app(DashboardService(root), port=PORT)


def error_code(response: Any) -> str:
    return response.json()["error"]["code"]


def assert_security_headers(response: Any) -> None:
    for name in API_HEADERS:
        assert name in response.headers, name
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["referrer-policy"] == "no-referrer"
    assert response.headers["x-frame-options"] == "DENY"
    assert "default-src 'none'" in response.headers["content-security-policy"]
    assert "frame-ancestors 'none'" in response.headers["content-security-policy"]
    assert response.headers["cache-control"] == "no-store"
    assert not any(name.startswith("access-control-") for name in response.headers)


# ----------------------------------------------------------------------------- basic contracts

def test_health(app: Any) -> None:
    response = call(app, "GET", "/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "read_only": True, "version": neuropilot_local.__version__,
                               "experimental_evaluation": "not_evaluated"}
    assert response.headers["content-type"].startswith("application/json")
    assert_security_headers(response)


def test_version_is_dynamic(app: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(neuropilot_local, "__version__", "9.9.9-synthetic")
    assert call(app, "GET", "/api/v1/health").json()["version"] == "9.9.9-synthetic"
    assert call(app, "GET", "/api/v1/about").json()["version"] == "9.9.9-synthetic"


def test_about_and_overview(app: Any) -> None:
    about = call(app, "GET", "/api/v1/about")
    assert about.status_code == 200 and set(about.json()["limits"]) == {
        "read_limits", "catalog_limits", "response_limits", "pagination"}
    overview = call(app, "GET", "/api/v1/overview")
    assert overview.status_code == 200 and overview.json()["total_entries"] == 0
    assert overview.json()["experimental_evaluation"] == "not_evaluated"


def test_sessions_listing_and_detail(app: Any, make: Callable[..., Session]) -> None:
    session = reported(make())
    page = call(app, "GET", "/api/v1/sessions?limit=10&offset=0")
    assert page.status_code == 200
    assert [item["session_id"] for item in page.json()["items"]] == [session.session_id]
    detail = call(app, "GET", f"/api/v1/sessions/{session.session_id}")
    assert detail.status_code == 200
    body = detail.json()
    assert body["report_pair"]["status"] == "consistent" and body["report_projection"] is not None
    assert body["experimental_evaluation"] == "not_evaluated"
    assert_security_headers(detail)


@pytest.mark.parametrize("query", ["limit=0", "limit=201", "offset=-1", "limit=abc", "state=running",
                                   "report_status=x", "search=..%2Fetc", "limit=1&limit=2"])
def test_invalid_parameters_are_rejected_without_echo(app: Any, query: str) -> None:
    response = call(app, "GET", f"/api/v1/sessions?{query}")
    assert response.status_code == 400 and error_code(response) == "invalid_parameter"
    assert "etc" not in response.text and "abc" not in response.text
    assert_security_headers(response)


def test_detail_errors(app: Any) -> None:
    bad = call(app, "GET", "/api/v1/sessions/not-a-uuid")
    assert bad.status_code == 400 and error_code(bad) == "invalid_session_id"
    missing = call(app, "GET", "/api/v1/sessions/00000000-0000-4000-8000-000000000009")
    assert missing.status_code == 404 and error_code(missing) == "session_not_found"
    traversal = call(app, "GET", "/api/v1/sessions/..%2F..%2Fetc%2Fpasswd")
    assert traversal.status_code in (400, 404) and "root:" not in traversal.text


@pytest.mark.parametrize("path", ["/api/v1/nothing", "/api/v1/sessions/00000000-0000-4000-8000-000000000009/"
                                  "resources/series", "/docs", "/redoc", "/etc/passwd", "/api/v2/health"])
def test_unknown_routes_are_404_envelopes(app: Any, path: str) -> None:
    response = call(app, "GET", path)
    assert response.status_code == 404 and error_code(response) == "not_found"


def test_resources_series_is_not_implemented(app: Any, make: Callable[..., Session]) -> None:
    session = reported(make())
    response = call(app, "GET", f"/api/v1/sessions/{session.session_id}/resources/series")
    assert response.status_code == 404


def test_raw_report_markdown_is_not_served(app: Any, make: Callable[..., Session]) -> None:
    session = reported(make())
    for suffix in ("report/markdown", "report.md", "report.json", "manifest.json"):
        response = call(app, "GET", f"/api/v1/sessions/{session.session_id}/{suffix}")
        assert response.status_code == 404, suffix


# ----------------------------------------------------------------------------- methods and HTTP security

@pytest.mark.parametrize("method", ["POST", "PUT", "PATCH", "DELETE", "OPTIONS", "TRACE", "CONNECT"])
@pytest.mark.parametrize("path", ["/api/v1/health", "/api/v1/sessions", "/", "/api/v1/nothing"])
def test_write_methods_are_refused(app: Any, root: Path, method: str, path: str) -> None:
    before = tree_snapshot(root.parent)
    response = call(app, method, path)
    assert response.status_code == 405 and error_code(response) == "method_not_allowed"
    assert response.headers["allow"] == "GET, HEAD"
    assert not any(name.startswith("access-control-") for name in response.headers)
    assert tree_snapshot(root.parent) == before


def test_head_is_supported(app: Any, make: Callable[..., Session]) -> None:
    session = reported(make())
    for path in ("/api/v1/health", "/api/v1/about", "/api/v1/overview", "/api/v1/sessions",
                 f"/api/v1/sessions/{session.session_id}", "/"):
        response = call(app, "HEAD", path)
        assert response.status_code == 200, path
        assert response.content == b""


@pytest.mark.parametrize("host", ["evil.example", "127.0.0.1:9999", "localhost.evil.example:8765",
                                  "192.168.0.10:8765", "", "127.0.0.1:8765@evil"])
def test_invalid_host_is_refused(app: Any, host: str) -> None:
    response = call(app, "GET", "/api/v1/health", headers={"host": host})
    assert response.status_code == 400 and error_code(response) == "host_not_allowed"


@pytest.mark.parametrize("host", ["127.0.0.1:8765", "localhost:8765", "[::1]:8765"])
def test_loopback_hosts_are_accepted(app: Any, host: str) -> None:
    assert call(app, "GET", "/api/v1/health", headers={"host": host}).status_code == 200


@pytest.mark.parametrize("headers", [{"origin": "https://evil.example"}, {"origin": "null"},
                                     {"origin": "http://127.0.0.1:9999"}, {"sec-fetch-site": "cross-site"}])
def test_cross_origin_requests_are_refused(app: Any, headers: dict[str, str]) -> None:
    response = call(app, "GET", "/api/v1/health", headers=headers)
    assert response.status_code == 403 and error_code(response) == "origin_not_allowed"
    assert not any(name.startswith("access-control-") for name in response.headers)


def test_same_origin_request_is_accepted(app: Any) -> None:
    response = call(app, "GET", "/api/v1/health", headers={"origin": BASE, "sec-fetch-site": "same-origin"})
    assert response.status_code == 200
    assert not any(name.startswith("access-control-") for name in response.headers)


def test_index_page_is_minimal_and_offline(app: Any) -> None:
    response = call(app, "GET", "/")
    assert response.status_code == 200 and response.headers["content-type"].startswith("text/html")
    assert "http://" not in response.text and "https://" not in response.text and "<script" not in response.text
    assert "frame-ancestors 'none'" in response.headers["content-security-policy"]
    assert response.headers["x-frame-options"] == "DENY" and response.headers["cache-control"] == "no-store"


def test_internal_errors_are_sanitized(root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    service = DashboardService(root)

    def explode() -> None:
        raise RuntimeError("Traceback em /home/alice/neuropilot com password=hunter2")

    monkeypatch.setattr(service, "overview", explode)
    response = call(create_app(service, port=PORT), "GET", "/api/v1/overview", raise_app_exceptions=False)
    assert response.status_code == 500 and error_code(response) == "internal_error"
    for secret in ("/home/alice", "hunter2", "Traceback", "RuntimeError"):
        assert secret not in response.text
    assert_security_headers(response)


def test_response_size_limit(root: Path, make: Callable[..., Session]) -> None:
    reported(make())
    app = create_app(DashboardService(root, limits=DashboardLimits(max_response_bytes=200)), port=PORT)
    response = call(app, "GET", "/api/v1/about")
    assert response.status_code == 500 and error_code(response) == "response_too_large"
    assert call(app, "GET", "/api/v1/health").status_code == 200


def test_no_secret_or_root_in_any_response(app: Any, root: Path, make: Callable[..., Session]) -> None:
    failed = make(schema=3, state="failed", stop_reason="error")
    failed.manifest["recording"]["error"] = "falha em /home/alice/x password=hunter2 AKIAFAKEFAKEFAKE1234"
    failed.write()
    done = reported(make())
    (root / "token=s3cr3t-token").mkdir()
    texts = [call(app, "GET", path).text for path in (
        "/", "/api/v1/health", "/api/v1/about", "/api/v1/overview", "/api/v1/sessions",
        f"/api/v1/sessions/{failed.session_id}", f"/api/v1/sessions/{done.session_id}",
        "/api/v1/sessions/token=s3cr3t-token", "/api/v1/openapi.json")]
    joined = "\n".join(texts)
    for secret in SECRETS:
        assert secret not in joined, secret
    assert str(root) not in joined and "sessions_root" not in joined


def test_openapi_contract_is_local_and_read_only(app: Any) -> None:
    response = call(app, "GET", "/api/v1/openapi.json")
    assert response.status_code == 200
    spec = response.json()
    methods = {method for operations in spec["paths"].values() for method in operations}
    assert methods <= {"get", "head"}
    assert not any("series" in path for path in spec["paths"])


# ----------------------------------------------------------------------------- media streaming (A04)

def test_media_full_head_and_ranges(app: Any, make: Callable[..., Session]) -> None:
    session = make().write()
    data = (session.dir / "recording.mkv").read_bytes()
    url = f"/api/v1/sessions/{session.session_id}/media"
    full = call(app, "GET", url)
    assert full.status_code == 200 and full.content == data
    assert full.headers["accept-ranges"] == "bytes" and full.headers["content-length"] == str(len(data))
    assert full.headers["content-type"] == "video/x-matroska"
    assert full.headers["content-disposition"].startswith("inline")
    assert full.headers["cache-control"] == "no-store" and full.headers["x-content-type-options"] == "nosniff"
    head = call(app, "HEAD", url)
    assert head.status_code == 200 and head.content == b"" and head.headers["content-length"] == str(len(data))
    part = call(app, "GET", url, headers={"range": "bytes=2-9"})
    assert part.status_code == 206 and part.content == data[2:10]
    assert part.headers["content-range"] == f"bytes 2-9/{len(data)}"
    suffix = call(app, "GET", url, headers={"range": "bytes=-4"})
    assert suffix.status_code == 206 and suffix.content == data[-4:]
    bad = call(app, "GET", url, headers={"range": f"bytes={len(data)}-"})
    assert bad.status_code == 416 and bad.headers["content-range"] == f"bytes */{len(data)}"
    assert error_code(bad) == "range_not_satisfiable"


def test_media_refusals(app: Any, make: Callable[..., Session]) -> None:
    active = make(state="recording").write()
    response = call(app, "GET", f"/api/v1/sessions/{active.session_id}/media")
    assert response.status_code == 409 and error_code(response) == "session_active"
    admin = make(schema=1).write()
    response = call(app, "GET", f"/api/v1/sessions/{admin.session_id}/media")
    assert response.status_code == 404 and error_code(response) == "media_not_available"
    response = call(app, "GET", "/api/v1/sessions/not-a-uuid/media")
    assert response.status_code == 400


def test_api_requests_have_no_side_effects(app: Any, root: Path, make: Callable[..., Session]) -> None:
    session = reported(make())
    make(schema=1).write()
    before = tree_snapshot(root.parent)
    for path in ("/", "/api/v1/health", "/api/v1/about", "/api/v1/overview", "/api/v1/sessions",
                 f"/api/v1/sessions/{session.session_id}", f"/api/v1/sessions/{session.session_id}/media"):
        call(app, "GET", path)
        call(app, "HEAD", path)
    call(app, "GET", f"/api/v1/sessions/{session.session_id}/media", headers={"range": "bytes=0-3"})
    assert tree_snapshot(root.parent) == before
    assert json.dumps(call(app, "GET", "/api/v1/overview").json())
