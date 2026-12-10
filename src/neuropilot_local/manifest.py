"""Administrative v1 and recording v2 manifests, without implicit migration."""

import math
import platform
from datetime import datetime, timedelta, timezone
from pathlib import Path, PurePosixPath
from typing import Any
from uuid import UUID, uuid4

from . import __version__
from .config import Configuration, integer, object_fields, positive_number, text, validate_config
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


def new_manifest(config: Configuration, *, recording: bool = False) -> dict[str, Any]:
    data = {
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
    if recording:
        data["schema_version"] = 2
        data["recording"] = {
            "started_at": None, "ended_at": None, "elapsed_seconds": None,
            "stop_reason": None, "returncode": None, "forced": False, "shutdown_seconds": None,
            "inspection": None, "error": None,
        }
    return data


def utc_timestamp(value: Any, label: str) -> datetime:
    try:
        timestamp = datetime.fromisoformat(text(value, label))
    except ValueError as exc:
        raise ValidationError(f"{label}: timestamp UTC inválido.") from exc
    if timestamp.tzinfo is None or timestamp.utcoffset() != timedelta(0):
        raise ValidationError(f"{label}: timestamp deve incluir fuso UTC.")
    return timestamp


def validate_recording(data: dict[str, Any]) -> None:
    record = object_fields(data["recording"], {
        "started_at", "ended_at", "elapsed_seconds", "shutdown_seconds", "stop_reason", "returncode", "forced", "inspection", "error"
    }, "recording")
    state = data["state"]
    if state not in ("created", "recording", "stopping", "completed", "failed", "interrupted"):
        raise ValidationError("state: estado de gravação inválido.")
    start = utc_timestamp(record["started_at"], "recording.started_at") if record["started_at"] is not None else None
    end = utc_timestamp(record["ended_at"], "recording.ended_at") if record["ended_at"] is not None else None
    if end is not None and start is not None and end < start:
        raise ValidationError("recording: término anterior ao início.")
    for field in ("elapsed_seconds", "shutdown_seconds"):
        if record[field] is None:
            continue
        elapsed = record[field]
        try:
            valid = type(elapsed) in (int, float) and math.isfinite(elapsed) and elapsed >= 0
        except OverflowError:
            valid = False
        if not valid:
            raise ValidationError(f"recording.{field}: número não negativo finito obrigatório.")
    if type(record["forced"]) is not bool:
        raise ValidationError("recording.forced: booleano obrigatório.")
    if record["returncode"] is not None:
        integer(record["returncode"], "recording.returncode")
    if record["stop_reason"] is not None and record["stop_reason"] not in ("duration", "user", "watchdog", "error"):
        raise ValidationError("recording.stop_reason: motivo inválido.")
    if record["error"] is not None:
        text(record["error"], "recording.error")
    if state == "created" and (record["forced"] or any(value is not None for key, value in record.items() if key != "forced")):
        raise ValidationError("recording: registro created deve estar sem resultados.")
    if state in ("recording", "stopping") and (start is None or end is not None):
        raise ValidationError("recording: estado ativo exige início e ausência de término.")
    if state in ("recording", "stopping") and (record["forced"] or any(record[key] is not None for key in (
            "elapsed_seconds", "shutdown_seconds", "stop_reason", "returncode", "inspection", "error"))):
        raise ValidationError("recording: estado ativo não pode conter resultados finais.")
    if state in ("completed", "failed", "interrupted") and (end is None or record["stop_reason"] is None):
        raise ValidationError("recording: estado final exige término e motivo.")
    inspection = record["inspection"]
    if inspection is not None:
        object_fields(inspection, {"codec", "width", "height", "duration_seconds", "decode_checked"}, "inspection")
        if inspection["codec"] != "h264" or inspection["decode_checked"] is not False:
            raise ValidationError("inspection: inspeção básica H.264 obrigatória, sem alegar decode completo.")
        region = data["configuration"]["global_region"]
        for dimension in ("width", "height"):
            if integer(inspection[dimension], f"inspection.{dimension}", 1) != region[dimension]:
                raise ValidationError("inspection: dimensões divergentes da região.")
        positive_number(inspection["duration_seconds"], "inspection.duration_seconds")
    if state == "completed":
        expected_rc = (0, 255) if record["stop_reason"] == "user" else (0,)
        if (start is None or record["elapsed_seconds"] is None or record["shutdown_seconds"] is None
                or record["forced"] or record["error"] is not None
                or record["stop_reason"] not in ("duration", "user") or record["returncode"] not in expected_rc
                or inspection is None or data["artifacts"].get("video") != "recording.mkv"):
            raise ValidationError("recording: completed exige encerramento normal e inspeção básica válida.")
        if any(data["versions"][key] is None for key in ("ffmpeg", "ffprobe")):
            raise ValidationError("recording: completed exige versões reais de FFmpeg e FFprobe.")
    if state in ("failed", "interrupted") and record["error"] is None:
        raise ValidationError("recording: falha/interrupção exige diagnóstico.")


def validate_manifest(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict) or type(value.get("schema_version")) is not int:
        raise ValidationError("manifesto: schema_version inteiro obrigatório.")
    if value["schema_version"] not in (1, 2):
        raise ValidationError("manifesto: versão de esquema desconhecida; arquivo preservado.")
    fields = {
        "schema_version", "session_id", "created_at", "state", "configuration", "artifacts", "versions"
    }
    if value["schema_version"] == 2:
        fields.add("recording")
    data = object_fields(value, fields, "manifesto")
    validate_session_id(data["session_id"])
    utc_timestamp(data["created_at"], "created_at")
    if data["schema_version"] == 1 and data["state"] != "created":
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
    if data["schema_version"] == 2:
        validate_recording(data)
    return data
