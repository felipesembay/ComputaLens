"""Administrative v1, recording v2 and monitored recording v3 manifests, without implicit migration."""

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


MONITORING_RESOURCE_STATUS = ("not_started", "running", "complete", "partial", "failed", "incomplete")
GUARD_STATUS = ("pending", "active", "stopped", "unresponsive")
GUARD_TRIGGERS = ("storage", "guard_unavailable")


def new_manifest(config: Configuration, *, recording: bool = False, schema_version: int = 2) -> dict[str, Any]:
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
        if schema_version not in (2, 3):
            raise ValidationError("manifesto: gravação usa schema v2 (I2) ou v3 (I3).")
        data["schema_version"] = schema_version
        data["recording"] = {
            "started_at": None, "ended_at": None, "elapsed_seconds": None,
            "stop_reason": None, "returncode": None, "forced": False, "shutdown_seconds": None,
            "inspection": None, "error": None,
        }
        if schema_version == 3:
            storage = config.to_dict()["storage"]
            data["recording"].update(stop_requested=False, experimental_evaluation="not_evaluated")
            data["monitoring"] = {
                "preflight_free_bytes": None,
                "resources": {"status": "not_started", "samples": 0, "expected_samples": None,
                              "attempted_samples": 0, "written_samples": 0, "missed": 0,
                              "coverage": None, "temporal_coverage": None,
                              "valid_samples_by_metric": {}, "availability_by_metric": {},
                              "effective_coverage_by_metric": {}, "collector_errors": 0, "error": None},
                "storage_guard": {"status": "pending", "degraded": False, "failed_checks": 0,
                                  "longest_gap_seconds": None, "min_free_bytes_observed": None,
                                  "reserve_bytes": storage["reserve_bytes"], "trigger": None, "last_error": None},
                "budget": {"video_budget_bytes": storage["video_budget_bytes"], "final_video_bytes": None,
                           "exceeded": None},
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


def _optional_count(value: Any, label: str) -> None:
    if value is not None:
        integer(value, label, 0)


def _optional_seconds(value: Any, label: str) -> None:
    if value is None:
        return
    try:
        valid = type(value) in (int, float) and math.isfinite(value) and value >= 0
    except OverflowError:
        valid = False
    if not valid:
        raise ValidationError(f"{label}: número não negativo finito obrigatório.")


def _optional_fraction(value: Any, label: str) -> None:
    if value is not None and (type(value) not in (int, float) or not math.isfinite(value) or not 0 <= value <= 1):
        raise ValidationError(f"{label}: fração entre 0 e 1 ou null.")


def _metric_fractions(value: Any, expected_keys: set[str], label: str, *, require_null: bool) -> None:
    if not isinstance(value, dict) or set(value) != expected_keys:
        raise ValidationError(f"{label}: mapa deve corresponder exatamente às métricas registradas.")
    for key, item in value.items():
        text(key, f"{label}.métrica")
        _optional_fraction(item, f"{label}.{key}")
        if require_null and item is not None:
            raise ValidationError(f"{label}.{key}: denominador zero exige null.")
        if not require_null and item is None:
            raise ValidationError(f"{label}.{key}: denominador positivo exige fração numérica.")


def validate_monitoring(data: dict[str, Any]) -> None:
    """v3 only: resource telemetry, storage guard and budget, kept apart from technical integrity."""
    monitoring = object_fields(data["monitoring"], {"preflight_free_bytes", "resources", "storage_guard", "budget"},
                               "monitoring")
    _optional_count(monitoring["preflight_free_bytes"], "monitoring.preflight_free_bytes")
    resources = object_fields(monitoring["resources"], {
        "status", "samples", "expected_samples", "attempted_samples", "written_samples", "missed",
        "coverage", "temporal_coverage", "valid_samples_by_metric", "availability_by_metric",
        "effective_coverage_by_metric", "collector_errors", "error"}, "monitoring.resources")
    if resources["status"] not in MONITORING_RESOURCE_STATUS:
        raise ValidationError("monitoring.resources.status: valor inválido.")
    for key in ("samples", "attempted_samples", "written_samples", "missed", "collector_errors"):
        integer(resources[key], f"monitoring.resources.{key}", 0)
    if resources["written_samples"] != resources["samples"] or resources["written_samples"] > resources["attempted_samples"]:
        raise ValidationError("monitoring.resources: contagem de amostras escritas incoerente.")
    _optional_count(resources["expected_samples"], "monitoring.resources.expected_samples")
    expected = resources["expected_samples"]
    written = resources["written_samples"]
    _optional_fraction(resources["coverage"], "monitoring.resources.coverage")
    _optional_fraction(resources["temporal_coverage"], "monitoring.resources.temporal_coverage")
    if resources["temporal_coverage"] != resources["coverage"]:
        raise ValidationError("monitoring.resources.temporal_coverage: deve coincidir com coverage.")
    if expected in (None, 0) and resources["temporal_coverage"] is not None:
        raise ValidationError("monitoring.resources.temporal_coverage: denominador zero exige null.")
    if expected is not None and expected > 0 and resources["temporal_coverage"] is None:
        raise ValidationError("monitoring.resources.temporal_coverage: denominador positivo exige fração numérica.")
    valid_map = resources["valid_samples_by_metric"]
    if not isinstance(valid_map, dict):
        raise ValidationError("monitoring.resources.valid_samples_by_metric: objeto obrigatório.")
    for key, count in valid_map.items():
        text(key, "monitoring.resources.valid_samples_by_metric.métrica")
        if integer(count, f"monitoring.resources.valid_samples_by_metric.{key}", 0) > written:
            raise ValidationError("monitoring.resources.valid_samples_by_metric: excede amostras escritas.")
    metric_keys = set(valid_map)
    _metric_fractions(resources["availability_by_metric"], metric_keys,
                      "monitoring.resources.availability_by_metric", require_null=written == 0)
    _metric_fractions(resources["effective_coverage_by_metric"], metric_keys,
                      "monitoring.resources.effective_coverage_by_metric", require_null=expected in (None, 0))
    if resources["error"] is not None:
        text(resources["error"], "monitoring.resources.error")
    guard = object_fields(monitoring["storage_guard"], {
        "status", "degraded", "failed_checks", "longest_gap_seconds", "min_free_bytes_observed",
        "reserve_bytes", "trigger", "last_error"}, "monitoring.storage_guard")
    if guard["status"] not in GUARD_STATUS or type(guard["degraded"]) is not bool:
        raise ValidationError("monitoring.storage_guard: estado inválido.")
    integer(guard["failed_checks"], "monitoring.storage_guard.failed_checks", 0)
    if guard["degraded"] != (guard["failed_checks"] > 0):
        raise ValidationError("monitoring.storage_guard: degradação deve refletir verificações falhas.")
    _optional_seconds(guard["longest_gap_seconds"], "monitoring.storage_guard.longest_gap_seconds")
    _optional_count(guard["min_free_bytes_observed"], "monitoring.storage_guard.min_free_bytes_observed")
    if guard["trigger"] is not None and guard["trigger"] not in GUARD_TRIGGERS:
        raise ValidationError("monitoring.storage_guard.trigger: valor inválido.")
    if guard["last_error"] is not None:
        text(guard["last_error"], "monitoring.storage_guard.last_error")
    budget = object_fields(monitoring["budget"], {"video_budget_bytes", "final_video_bytes", "exceeded"},
                           "monitoring.budget")
    storage = data["configuration"]["storage"]
    if guard["reserve_bytes"] != storage["reserve_bytes"] or budget["video_budget_bytes"] != storage["video_budget_bytes"]:
        raise ValidationError("monitoring: reserva/orçamento divergem da configuração efetiva.")
    _optional_count(budget["final_video_bytes"], "monitoring.budget.final_video_bytes")
    expected_exceeded = None if budget["final_video_bytes"] is None else budget["final_video_bytes"] > budget["video_budget_bytes"]
    if expected_exceeded is None:
        valid_exceeded = budget["exceeded"] is None
    else:
        valid_exceeded = type(budget["exceeded"]) is bool and budget["exceeded"] == expected_exceeded
    if not valid_exceeded:
        raise ValidationError("monitoring.budget.exceeded: inconsistente com o tamanho final registrado.")
    state = data["state"]
    if state == "created" and (resources["status"] != "not_started" or guard["status"] != "pending"):
        raise ValidationError("monitoring: registro created não pode ter monitoramento iniciado.")
    if state in ("recording", "stopping", "completed") and monitoring["preflight_free_bytes"] is None:
        raise ValidationError("monitoring: gravação iniciada exige espaço livre medido no preflight.")
    reason = data["recording"]["stop_reason"]
    if reason in GUARD_TRIGGERS and guard["trigger"] != reason:
        raise ValidationError("monitoring: parada protetiva exige o gatilho correspondente da guarda.")
    if guard["trigger"] is not None and state in ("completed", "failed", "interrupted") and reason not in (
            guard["trigger"], "error", "watchdog"):
        raise ValidationError("monitoring: gatilho da guarda incompatível com o motivo de encerramento.")


def validate_recording(data: dict[str, Any]) -> None:
    version = data["schema_version"]
    keys = {
        "started_at", "ended_at", "elapsed_seconds", "shutdown_seconds", "stop_reason", "returncode", "forced", "inspection", "error"
    }
    if version == 3:
        keys |= {"stop_requested", "experimental_evaluation"}
    record = object_fields(data["recording"], keys, "recording")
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
    reasons = ("duration", "user", "watchdog", "error") + (GUARD_TRIGGERS if version == 3 else ())
    if record["stop_reason"] is not None and record["stop_reason"] not in reasons:
        raise ValidationError("recording.stop_reason: motivo inválido.")
    if version == 3:
        if type(record["stop_requested"]) is not bool or record["experimental_evaluation"] != "not_evaluated":
            raise ValidationError("recording: v3 exige stop_requested booleano e critérios experimentais não avaliados.")
        if data["state"] in ("created", "recording", "stopping") and record["stop_requested"]:
            raise ValidationError("recording: pedido de parada só é registrado no resultado final.")
    if record["error"] is not None:
        text(record["error"], "recording.error")
    lifecycle_flags = ("forced", "stop_requested", "experimental_evaluation")  # Validated separately.
    if state == "created" and (record["forced"] or any(
            value is not None for key, value in record.items() if key not in lifecycle_flags)):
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
    if state == "completed" and version == 2:
        expected_rc = (0, 255) if record["stop_reason"] == "user" else (0,)
        if (start is None or record["elapsed_seconds"] is None or record["shutdown_seconds"] is None
                or record["forced"] or record["error"] is not None
                or record["stop_reason"] not in ("duration", "user") or record["returncode"] not in expected_rc
                or inspection is None or data["artifacts"].get("video") != "recording.mkv"):
            raise ValidationError("recording: completed exige encerramento normal e inspeção básica válida.")
    if state == "completed" and version == 3:
        expected_rc = (0,) if record["stop_reason"] == "duration" else (0, 255)
        # C: shutdown_seconds measures a requested stop; it is null when FFmpeg ended by itself.
        if (start is None or record["elapsed_seconds"] is None
                or record["stop_requested"] != (record["shutdown_seconds"] is not None)
                or record["forced"] or record["error"] is not None
                or record["stop_reason"] not in ("duration", "user") + GUARD_TRIGGERS
                or record["returncode"] not in expected_rc
                or inspection is None or data["artifacts"].get("video") != "recording.mkv"):
            raise ValidationError("recording: completed exige encerramento normal e inspeção básica válida.")
    if state == "completed" and any(data["versions"][key] is None for key in ("ffmpeg", "ffprobe")):
        raise ValidationError("recording: completed exige versões reais de FFmpeg e FFprobe.")
    if state in ("failed", "interrupted") and record["error"] is None:
        raise ValidationError("recording: falha/interrupção exige diagnóstico.")


def validate_manifest(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict) or type(value.get("schema_version")) is not int:
        raise ValidationError("manifesto: schema_version inteiro obrigatório.")
    if value["schema_version"] not in (1, 2, 3):
        raise ValidationError("manifesto: versão de esquema desconhecida; arquivo preservado.")
    fields = {
        "schema_version", "session_id", "created_at", "state", "configuration", "artifacts", "versions"
    }
    if value["schema_version"] in (2, 3):
        fields.add("recording")
    if value["schema_version"] == 3:
        fields.add("monitoring")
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
    if data["schema_version"] in (2, 3):
        validate_recording(data)
    if data["schema_version"] == 3:
        validate_monitoring(data)
        if data["artifacts"].get("resources", "resources.jsonl") != "resources.jsonl":
            raise ValidationError("artifacts.resources: referência deve ser resources.jsonl.")
    return data
