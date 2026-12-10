"""Local JSON storage and read-only catalog, without an index or database."""

import json
import os
from pathlib import Path
import tempfile
from typing import Any

from .config import Configuration
from .errors import NeuroPilotError, ValidationError
from .json_io import read_json
from .manifest import new_manifest, validate_manifest, validate_reference, validate_session_id
from .paths import reject_symlinks, validate_root


def atomic_write_json(path: Path, value: dict[str, Any]) -> None:
    """Keep the previous file intact if serialization, writing or replace fails."""
    payload = json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    temporary: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, prefix=".manifest-", suffix=".tmp", delete=False
        ) as stream:
            temporary = Path(stream.name)
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


class SessionStorage:
    """A caller explicitly authorizes its root via configuration or CLI."""

    def __init__(self, root: Path):
        self.root = Path(os.path.abspath(root))
        validate_root(self.root)

    def _session_dir(self, session_id: str) -> Path:
        validate_session_id(session_id)
        path = self.root / session_id
        reject_symlinks(path)
        return path

    def _check_manifest(self, value: Any, session_dir: Path) -> dict[str, Any]:
        data = validate_manifest(value)
        if data["session_id"] != session_dir.name:
            raise ValidationError("manifesto: session_id não corresponde ao diretório.")
        if Path(data["configuration"]["sessions_root"]) != self.root:
            raise ValidationError("manifesto: raiz configurada difere do diretório autorizado.")
        for reference in data["artifacts"].values():
            target = session_dir / validate_reference(reference)
            reject_symlinks(target)
            if not target.resolve().is_relative_to(session_dir.resolve()):
                raise ValidationError("artefato: referência externa ao diretório autorizado.")
        return data

    def create(self, config: Configuration) -> dict[str, Any]:
        if config.sessions_root != self.root:
            raise ValidationError("configuração: raiz difere do diretório autorizado.")
        data = new_manifest(config)
        self._check_manifest(data, self._session_dir(data["session_id"]))
        reject_symlinks(self.root)
        self.root.mkdir(parents=True, exist_ok=True)
        session_dir = self._session_dir(data["session_id"])
        # Exclusive directory creation prevents a UUID collision from overwriting a session.
        session_dir.mkdir(mode=0o700, exist_ok=False)
        self.write_manifest(data)
        return data

    def write_manifest(self, value: dict[str, Any]) -> None:
        """Explicit replacement for an existing record; never invoked by readers."""
        data = validate_manifest(value)
        session_dir = self._session_dir(data["session_id"])
        self._check_manifest(data, session_dir)
        target = session_dir / "manifest.json"
        reject_symlinks(target)
        if target.exists():
            self.read(data["session_id"])  # Do not replace an invalid/unknown existing schema.
        atomic_write_json(target, data)

    def read(self, session_id: str) -> dict[str, Any]:
        session_dir = self._session_dir(session_id)
        target = session_dir / "manifest.json"
        reject_symlinks(target)
        if not target.is_file():
            raise ValidationError("sessão: manifest.json ausente ou não é arquivo regular.")
        return self._check_manifest(read_json(target), session_dir)

    def catalog(self) -> list[dict[str, Any]]:
        reject_symlinks(self.root)
        if not self.root.exists():
            return []  # A read operation must not create its root.
        if not self.root.is_dir():
            raise ValidationError("raiz de sessões não é um diretório.")
        entries: list[dict[str, Any]] = []
        for path in sorted(self.root.iterdir(), key=lambda item: item.name):
            if not path.is_symlink() and not path.is_dir():
                continue
            try:
                manifest = self.read(path.name)
                entries.append({
                    "session_id": path.name, "status": "valid", "state": manifest["state"],
                    "created_at": manifest["created_at"],
                })
            except (NeuroPilotError, OSError) as exc:
                entries.append({"session_id": path.name, "status": "invalid", "error": str(exc)})
        return entries
