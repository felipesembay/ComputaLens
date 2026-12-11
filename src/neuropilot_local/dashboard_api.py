"""I5a — versioned, read-only REST API of the local dashboard (FastAPI).

Only GET and HEAD reach the application; anything else is answered 405 before routing. A pure ASGI middleware
validates the Host header (loopback names and the bound loopback address on the bound port, case-insensitive,
against DNS rebinding), refuses cross-origin requests (no CORS headers are ever emitted) and adds restrictive
security headers to every response. Every JSON body is validated against a dashboard_schemas model and bounded
by ``max_response_bytes``; errors use one sanitized envelope, without stack traces or host paths. Imported only
by the ``dashboard`` command (A01).
"""

import ipaddress
import re
from collections.abc import Awaitable, Callable, Iterator, MutableMapping
from typing import Any

from fastapi import FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import Response, StreamingResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import dashboard_schemas as schemas
from .dashboard_service import DashboardError, DashboardService, MediaFile, current_version, parse_range

Scope = MutableMapping[str, Any]
Message = MutableMapping[str, Any]
Receive = Callable[[], Awaitable[Message]]
Send = Callable[[Message], Awaitable[None]]

ALLOWED_METHODS = ("GET", "HEAD")
CONTENT_SECURITY_POLICY = ("default-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; "
                           "object-src 'none'")
SECURITY_HEADERS = (
    (b"content-security-policy", CONTENT_SECURITY_POLICY.encode()),
    (b"x-content-type-options", b"nosniff"),
    (b"referrer-policy", b"no-referrer"),
    (b"x-frame-options", b"DENY"),
    (b"cache-control", b"no-store"),
    (b"cross-origin-resource-policy", b"same-origin"),
    (b"cross-origin-opener-policy", b"same-origin"),
)
MANAGED_HEADERS = frozenset(name for name, _ in SECURITY_HEADERS)
SAFE_FILENAME = re.compile(r"[A-Za-z0-9._-]{1,128}")
INDEX_HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head><meta charset="utf-8"><title>NeuroPilot — Dashboard local (somente leitura)</title></head>
<body>
<h1>NeuroPilot — Dashboard local</h1>
<p>Backend local somente leitura (I5a), acessível apenas em loopback. A interface gráfica (I5b) ainda não foi
implementada; este servidor não compila nem instala nada.</p>
<p>API versionada: <a href="/api/v1/health">/api/v1/health</a>, <a href="/api/v1/about">/api/v1/about</a>,
<a href="/api/v1/overview">/api/v1/overview</a>, <a href="/api/v1/sessions">/api/v1/sessions</a>.</p>
<p>experimental_evaluation: not_evaluated</p>
</body>
</html>
"""


def _envelope(code: str, message: str) -> bytes:
    return schemas.ErrorEnvelope(error=schemas.ErrorBody(code=code, message=message)).model_dump_json().encode()


def error_response(code: str, message: str, status: int, headers: dict[str, str] | None = None) -> Response:
    return Response(_envelope(code, message), status_code=status, media_type="application/json", headers=headers)


def _loopback_authority(host: str) -> str:
    """Host header form of a loopback IP address; anything else is refused."""
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        address = None
    if address is None or not address.is_loopback:
        raise ValueError("host: endereço IP loopback efetivamente vinculado")
    return f"[{address}]" if address.version == 6 else str(address)


def _without_body(send: Send) -> Send:
    """Responses to HEAD keep status and headers, never a body."""
    async def headless(message: Message) -> None:
        if message["type"] == "http.response.body":
            message = {**message, "body": b""}
        await send(message)
    return headless


class LocalSecurityMiddleware:
    """Host/origin validation, GET/HEAD only, security headers and no body on HEAD (pure ASGI)."""

    def __init__(self, app: Callable[..., Awaitable[None]], *, port: int, host: str = "127.0.0.1") -> None:
        self.app = app
        names = ("127.0.0.1", "localhost", "[::1]", _loopback_authority(host))
        self.hosts = {f"{name}:{port}".encode() for name in names}
        self.origins = {b"http://" + authority for authority in self.hosts}

    async def _refuse(self, send: Send, status: int, code: str, message: str,
                      extra: tuple[tuple[bytes, bytes], ...] = ()) -> None:
        body = _envelope(code, message)
        headers = [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode()),
                   *extra, *SECURITY_HEADERS]
        await send({"type": "http.response.start", "status": status, "headers": headers})
        await send({"type": "http.response.body", "body": body})

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            if scope["type"] == "websocket":
                await send({"type": "websocket.close", "code": 1008})
                return
            await self.app(scope, receive, send)
            return
        method = scope["method"]
        if method == "HEAD":
            send = _without_body(send)  # Covers refusals and application responses alike.
        values: dict[bytes, list[bytes]] = {}
        for name, value in scope["headers"]:
            values.setdefault(name.lower(), []).append(value)
        hosts = values.get(b"host", [])
        if len(hosts) != 1 or hosts[0].lower() not in self.hosts:  # bytes.lower(): ASCII only.
            await self._refuse(send, 400, "host_not_allowed", "Host não permitido; use o endereço loopback "
                               "anunciado pelo servidor.")
            return
        origins = values.get(b"origin", [])
        fetch_site = values.get(b"sec-fetch-site", [])
        if (len(origins) > 1 or (origins and origins[0].lower() not in self.origins)
                or any(site not in (b"same-origin", b"none") for site in fetch_site)):
            await self._refuse(send, 403, "origin_not_allowed", "Requisições de outra origem não são permitidas.")
            return
        if method not in ALLOWED_METHODS:
            await self._refuse(send, 405, "method_not_allowed", "Método não permitido: o dashboard é somente "
                               "leitura (GET e HEAD).", ((b"allow", b"GET, HEAD"),))
            return

        async def secured_send(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = [(name, value) for name, value in message.get("headers", [])  # No CORS, ever.
                           if name.lower() not in MANAGED_HEADERS and not name.lower().startswith(b"access-control-")]
                message["headers"] = [*headers, *SECURITY_HEADERS]
            await send(message)

        await self.app(scope, receive, secured_send)


def create_app(service: DashboardService, *, port: int, host: str = "127.0.0.1") -> LocalSecurityMiddleware:
    """Application bound to one service (one authorized root) and the loopback address and port listened on."""
    if not isinstance(service, DashboardService):
        raise TypeError("service: DashboardService")
    if type(port) is not int or not 1 <= port <= 65535:
        raise ValueError("port: porta TCP efetiva (1–65535)")
    app = FastAPI(title="NeuroPilot — Dashboard local (somente leitura)", version=current_version(),
                  docs_url=None, redoc_url=None, swagger_ui_oauth2_redirect_url=None,  # No CDN-based pages.
                  openapi_url="/api/v1/openapi.json")
    max_bytes = service.limits.max_response_bytes

    def read_route(path: str, **options: Any) -> Callable[[Callable[..., Response]], Callable[..., Response]]:
        """GET documented in OpenAPI plus HEAD on the same handler (kept out of the schema: unique ids)."""
        def register(handler: Callable[..., Response]) -> Callable[..., Response]:
            app.get(path, **options)(handler)
            app.head(path, include_in_schema=False)(handler)
            return handler
        return register

    def typed(model: type[BaseModel], data: dict[str, Any]) -> Response:
        body = model.model_validate(data).model_dump_json().encode()
        if len(body) > max_bytes:
            raise DashboardError("response_too_large", "Resposta excede o limite configurado "
                                 "(response_limits.max_response_bytes).", 500)
        return Response(body, media_type="application/json")

    @app.exception_handler(DashboardError)
    async def dashboard_error(request: Request, exc: DashboardError) -> Response:
        return error_response(exc.code, exc.message, exc.http_status)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError) -> Response:
        return error_response("invalid_parameter", "Parâmetro de consulta inválido.", 400)

    @app.exception_handler(StarletteHTTPException)
    async def http_error(request: Request, exc: StarletteHTTPException) -> Response:
        if exc.status_code == 404:
            return error_response("not_found", "Recurso inexistente.", 404)
        if exc.status_code == 405:
            return error_response("method_not_allowed", "Método não permitido.", 405, {"Allow": "GET, HEAD"})
        return error_response("internal_error", "Erro interno do servidor local.", 500)

    @app.exception_handler(Exception)
    async def unexpected_error(request: Request, exc: Exception) -> Response:
        return error_response("internal_error", "Erro interno do servidor local; detalhes não são expostos.", 500)

    @read_route("/", include_in_schema=False)
    def index() -> Response:
        return Response(INDEX_HTML, media_type="text/html; charset=utf-8")

    @read_route("/api/v1/health", response_model=schemas.Health)
    def health() -> Response:
        return typed(schemas.Health, service.health())

    @read_route("/api/v1/about", response_model=schemas.About)
    def about() -> Response:
        return typed(schemas.About, service.about())

    @read_route("/api/v1/overview", response_model=schemas.Overview)
    def overview() -> Response:
        return typed(schemas.Overview, service.overview())

    @read_route("/api/v1/sessions", response_model=schemas.SessionPage)
    def sessions(request: Request, state: str | None = Query(None), report_status: str | None = Query(None),
                 search: str | None = Query(None, max_length=36), limit: str | None = Query(None),
                 offset: str | None = Query(None)) -> Response:
        invalid = DashboardError("invalid_parameter", "Parâmetro de consulta inválido.", 400)
        keys = [key for key, _ in request.query_params.multi_items()]
        if len(keys) != len(set(keys)) or not set(keys) <= {"state", "report_status", "search", "limit", "offset"}:
            raise invalid

        def number(value: str | None) -> int | None:
            if value is None:
                return None
            if not value.isascii() or not value.isdigit() or len(value) > 9:
                raise invalid
            return int(value)

        return typed(schemas.SessionPage, service.sessions(
            state=state, report_status=report_status, search=search, limit=number(limit),
            offset=number(offset) or 0))

    @read_route("/api/v1/sessions/{session_id}", response_model=schemas.SessionDetail)
    def session_detail(session_id: str) -> Response:
        return typed(schemas.SessionDetail, service.session_detail(session_id))

    @read_route("/api/v1/sessions/{session_id}/media", response_class=StreamingResponse)
    def media(session_id: str, request: Request) -> Response:
        handle = service.open_media(session_id)
        try:
            selected = parse_range(request.headers.get("range"), handle.size)
        except DashboardError as exc:
            handle.close()
            return error_response(exc.code, exc.message, exc.http_status,
                                  {"Content-Range": f"bytes */{handle.size}"})
        start, end = selected if selected is not None else (0, handle.size - 1)
        filename = handle.filename if SAFE_FILENAME.fullmatch(handle.filename) else "video"
        headers = {"Accept-Ranges": "bytes", "Content-Length": str(end - start + 1),
                   "Content-Disposition": f'inline; filename="{filename}"'}
        if selected is not None:
            headers["Content-Range"] = f"bytes {start}-{end}/{handle.size}"
        status = 206 if selected is not None else 200
        if request.method == "HEAD":
            handle.close()
            return Response(status_code=status, headers=headers, media_type=handle.media_type)
        return StreamingResponse(_stream(handle, start, end), status_code=status, headers=headers,
                                 media_type=handle.media_type)

    return LocalSecurityMiddleware(app, port=port, host=host)


def _stream(handle: MediaFile, start: int, end: int) -> Iterator[bytes]:
    """Bounded chunks straight from the descriptor; closed when exhausted or abandoned."""
    try:
        yield from handle.iter_range(start, end)
    finally:
        handle.close()


__all__ = ["create_app", "error_response", "LocalSecurityMiddleware"]
