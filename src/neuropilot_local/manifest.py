"""Version-one administrative manifests: created records only."""

import platform
from datetime import datetime, timedelta, timezone
from pathlib import Path, PurePosixPath
from typing import Any
from uuid import UUID, uuid4

from . import __version__
from .config import Configuration, object_fields, text, validate_config
from .errors import ValidationError


def validate_session_id(value: Any) -> str:
    try:
        parsed = UUID(value) if isinstance(value, str) else None
    except ValueError:
        parsed = None
    if parsed is None or parsed.version != 4 or str(parsed) != value:
        raise ValidationError("session_id: UUID v4 canônico obrigatório.")
    return value


def validate_reference(value: Any) -> str:
    reference = text(value, "artefato")
    path = PurePosixPath(reference)
    if (path.is_absolute() or "\\" in reference
            or any(part in ("", ".", "..") for part in reference.split("/"))):
        raise ValidationError("artefato: referência relativa confinada à sessão obrigatória.")
    return reference


def new_manifest(config: Configuration) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "session_id": str(uuid4()),
        "created_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "state": "created",
        "configuration": config.to_dict(),
        "artifacts": {},
        "versions": {
            "application": __version__, "python": platform.python_version(),
            "ffmpeg": None, "ffprobe": None, "git_revision": None,
        },
    }


def validate_manifest(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict) or type(value.get("schema_version")) is not int:
        raise ValidationError("manifesto: schema_version inteiro obrigatório.")
    if value["schema_version"] != 1:
        raise ValidationError("manifesto: versão de esquema desconhecida; arquivo preservado.")
    data = object_fields(value, {
        "schema_version", "session_id", "created_at", "state", "configuration", "artifacts", "versions"
    }, "manifesto")
    validate_session_id(data["session_id"])
    try:
        timestamp = datetime.fromisoformat(text(data["created_at"], "created_at"))
    except ValueError as exc:
        raise ValidationError("created_at: timestamp UTC inválido.") from exc
    if timestamp.tzinfo is None or timestamp.utcoffset() != timedelta(0):
        raise ValidationError("created_at: timestamp deve incluir fuso UTC.")
    if data["state"] != "created":
        raise ValidationError("state: I1 suporta somente registros created.")
    configuration = data["configuration"]
    if (not isinstance(configuration, dict)
            or not isinstance(configuration.get("sessions_root"), str)
            or not Path(configuration["sessions_root"]).is_absolute()
            or "global_region" not in configuration):
        raise ValidationError("manifesto: configuração efetiva absoluta obrigatória.")
    effective = validate_config(configuration, base_dir=Path("/"))
    if configuration["sessions_root"] != str(effective.sessions_root):
        raise ValidationError("manifesto: sessions_root deve ser absoluto e normalizado lexicalmente.")
    if not isinstance(data["artifacts"], dict):
        raise ValidationError("artifacts: objeto obrigatório.")
    for key, reference in data["artifacts"].items():
        text(key, "artifacts.nome")
        validate_reference(reference)
    versions = object_fields(
        data["versions"], {"application", "python", "ffmpeg", "ffprobe", "git_revision"}, "versions"
    )
    for key in ("application", "python"):
        text(versions[key], f"versions.{key}")
    for key in ("ffmpeg", "ffprobe", "git_revision"):
        if versions[key] is not None:
            text(versions[key], f"versions.{key}")
    return data
