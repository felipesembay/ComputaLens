"""Local JSON storage and read-only catalog, without an index or database."""

import json
import logging
import os
import tempfile
from pathlib import Path
from typing import Any

from .config import Configuration
from .errors import NeuroPilotError, ValidationError
from .json_io import read_json
from .manifest import new_manifest, validate_manifest, validate_session_id
from .paths import normalize_root, reject_symlinks, validate_directory_ancestors

logger = logging.getLogger(__name__)


def atomic_write_json(path: Path, value: dict[str, Any], *, prefix: str = ".manifest-") -> None:
    """Keep the previous file intact if serialization, writing or replace fails."""
    payload = json.dumps(value, ensure_ascii=True, indent=2, allow_nan=False) + "\n"
    temporary: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, prefix=prefix, suffix=".tmp", delete=False
        ) as stream:
            temporary = Path(stream.name)
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    except BaseException as original_error:
        if temporary is not None:
            try:
                temporary.unlink(missing_ok=True)
            except OSError as cleanup_error:
                diagnostic = f"Falha ao limpar temporário {str(temporary)!r}: {cleanup_error!r}"
                original_error.add_note(diagnostic)
                try:
                    logger.warning("%s", diagnostic)
                except Exception as logging_error:
                    original_error.add_note(f"Falha no diagnóstico de limpeza: {logging_error!r}")
        raise


class SessionStorage:
    """A caller explicitly authorizes its root via configuration or CLI."""

    def __init__(self, root: str | Path) -> None:
        self.root = normalize_root(root)

    def _session_dir(self, session_id: str) -> Path:
        validate_session_id(session_id)
        path = self.root / session_id
        reject_symlinks(path)
        return path

    def _check_location(self, data: dict[str, Any], session_dir: Path) -> None:
        """Filesystem checks for a manifest whose schema was already validated."""
        if data["session_id"] != session_dir.name:
            raise ValidationError("manifesto: session_id não corresponde ao diretório.")
        if data["configuration"]["sessions_root"] != str(self.root):
            raise ValidationError("manifesto: raiz configurada difere do diretório autorizado.")
        for reference in data["artifacts"].values():
            target = session_dir / reference
            reject_symlinks(target)
            validate_directory_ancestors(target)
            if not target.resolve().is_relative_to(session_dir.resolve()):
                raise ValidationError("artefato: referência externa ao diretório autorizado.")

    def _persist_manifest(self, session_dir: Path, data: dict[str, Any]) -> None:
        """Persist a checked record; initial creation is reserved to create()."""
        target = session_dir / "manifest.json"
        reject_symlinks(target)
        atomic_write_json(target, data)

    def create(self, config: Configuration, *, recording: bool = False, schema_version: int = 2) -> dict[str, Any]:
        if config.sessions_root != self.root:
            raise ValidationError("configuração: raiz difere do diretório autorizado.")
        data = validate_manifest(new_manifest(config, recording=recording, schema_version=schema_version))
        session_dir = self._session_dir(data["session_id"])
        self._check_location(data, session_dir)
        reject_symlinks(self.root)
        self.root.mkdir(parents=True, exist_ok=True)
        # Exclusive directory creation prevents a UUID collision from overwriting a session.
        session_dir.mkdir(mode=0o700, exist_ok=False)
        self._persist_manifest(session_dir, data)
        return data

    def write_manifest(self, value: dict[str, Any]) -> None:
        """Explicit replacement for an existing record; never invoked by readers."""
        data = validate_manifest(value)
        session_dir = self._session_dir(data["session_id"])
        self._check_location(data, session_dir)
        if not session_dir.is_dir():
            raise ValidationError("sessão: atualização exige diretório existente e registro válido.")
        previous = self.read(data["session_id"])  # No implicit creation, repair or migration.
        if data["schema_version"] != previous["schema_version"]:
            raise ValidationError("manifesto: migração implícita de esquema não é permitida.")
        if data["schema_version"] in (2, 3):
            transitions = {
                "created": {"created", "recording", "failed", "interrupted"},
                "recording": {"recording", "stopping", "failed", "interrupted"},
                "stopping": {"stopping", "completed", "failed", "interrupted"},
                "completed": {"completed"}, "failed": {"failed"}, "interrupted": {"interrupted"},
            }
            if data["state"] not in transitions[previous["state"]]:
                raise ValidationError("manifesto: transição de estado inválida.")
            if previous["state"] in ("completed", "failed", "interrupted") and data != previous:
                raise ValidationError("manifesto: registro final de gravação é imutável.")
            if (previous["recording"]["started_at"] is not None
                    and data["recording"]["started_at"] != previous["recording"]["started_at"]):
                raise ValidationError("manifesto: início da gravação é imutável.")
            for key in ("created_at", "configuration"):
                if data[key] != previous[key]:
                    raise ValidationError("manifesto: configuração e criação são imutáveis na gravação.")
        self._persist_manifest(session_dir, data)

    def read(self, session_id: str) -> dict[str, Any]:
        session_dir = self._session_dir(session_id)
        target = session_dir / "manifest.json"
        reject_symlinks(target)
        if not target.is_file():
            raise ValidationError("sessão: manifest.json ausente ou não é arquivo regular.")
        data = validate_manifest(read_json(target))
        self._check_location(data, session_dir)
        return data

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
