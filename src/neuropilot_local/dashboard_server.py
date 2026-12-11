"""I5a — loopback-only foreground server of the local dashboard (Uvicorn, no extras).

The listening socket is created and bound here, on a validated loopback address, before Uvicorn starts, so the
application knows the bound address and effective port (port 0 for tests) and validates Host against them. No
browser is opened and nothing is compiled or installed; a static directory is served only when explicitly
configured (I5b), never discovered. SIGINT/SIGTERM stop the server in order (in-flight requests finish, the socket
is closed) and the process exits normally; Uvicorn's re-raising of the captured signal is deliberately not
reproduced. Imported only by the ``dashboard`` command (A01).
"""

import contextlib
import ipaddress
import signal
import socket
import threading
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import uvicorn

from .dashboard_api import create_app, validate_static_dir
from .dashboard_service import DashboardLimits, DashboardService
from .errors import ValidationError
from .paths import normalize_root

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8765
MIN_UNPRIVILEGED_PORT = 1024
SHUTDOWN_TIMEOUT_SECONDS = 5


@dataclass(frozen=True)
class ServerConfig:
    root: Path
    host: str
    port: int
    static_dir: Path | None = None


def validate_server_config(root: str | Path, host: str, port: int,
                           static_dir: str | Path | None = None) -> ServerConfig:
    """Explicit existing root, loopback-only IP host, port 0 (tests) or 1024–65535 and optional static directory."""
    if host == "localhost":
        host = "127.0.0.1"  # Resolved here, never through the system resolver.
    try:
        address = ipaddress.ip_address(host) if isinstance(host, str) else None
    except ValueError:
        address = None
    if address is None or not address.is_loopback:
        raise ValidationError("host: apenas endereços loopback (127.0.0.0/8, ::1 ou localhost) são permitidos.")
    if type(port) is not int or not (port == 0 or MIN_UNPRIVILEGED_PORT <= port <= 65535):
        raise ValidationError("porta: use 0 (efêmera, para testes) ou uma porta não privilegiada entre 1024 e "
                              "65535.")
    normalized = normalize_root(root)
    if not normalized.is_dir():
        raise ValidationError("raiz de sessões inexistente ou não é diretório; o dashboard não a cria.")
    return ServerConfig(root=normalized, host=str(address), port=port,
                        static_dir=None if static_dir is None else validate_static_dir(static_dir))


class _ForegroundServer(uvicorn.Server):
    """Signals request an orderly stop; unlike Uvicorn's default, they are not re-raised afterwards."""

    @contextlib.contextmanager
    def capture_signals(self) -> Iterator[None]:
        if threading.current_thread() is not threading.main_thread():
            yield
            return
        original = {sig: signal.signal(sig, self.handle_exit) for sig in (signal.SIGINT, signal.SIGTERM)}
        try:
            yield
        finally:
            for sig, handler in original.items():
                signal.signal(sig, handler)


class DashboardServer:
    """Binds on construction (errors surface before any announcement); ``serve`` blocks until stopped."""

    def __init__(self, config: ServerConfig, *, limits: DashboardLimits = DashboardLimits()) -> None:
        if not isinstance(config, ServerConfig):
            raise ValidationError("Configuração: instância de ServerConfig.")
        service = DashboardService(config.root, limits=limits)
        family = socket.AF_INET6 if ":" in config.host else socket.AF_INET
        self.socket = socket.socket(family, socket.SOCK_STREAM)
        try:
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.socket.bind((config.host, config.port))
            self.socket.listen(64)
            self.socket.set_inheritable(False)
            self.host, self.port = config.host, self.socket.getsockname()[1]
            app = create_app(service, port=self.port, host=self.host, static_dir=config.static_dir)
        except BaseException:
            self.socket.close()
            raise
        shown = f"[{self.host}]" if family == socket.AF_INET6 else self.host
        self.url = f"http://{shown}:{self.port}/"
        self._server = _ForegroundServer(uvicorn.Config(
            app, lifespan="off", log_level="warning", access_log=False, server_header=False, proxy_headers=False,
            timeout_graceful_shutdown=SHUTDOWN_TIMEOUT_SECONDS))

    @property
    def started(self) -> bool:
        return self._server.started

    def serve(self) -> None:
        try:
            self._server.run(sockets=[self.socket])
        finally:
            self.close()

    def stop(self) -> None:
        self._server.should_exit = True

    def close(self) -> None:
        self.socket.close()
