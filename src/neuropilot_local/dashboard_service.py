"""I5a — read-only query layer of the local dashboard.

Presents only what already exists on disk under one explicitly authorized sessions root: the catalog, a safe
projection of each validated ``manifest.json``, the state of the ``report.json``/``report.md`` pair
(``verify_report_pair``) and an allowlisted, sanitized projection of a consistent ``report.json`` (canonical
source, Q3). It never reads ``quality.json`` or ``resources.jsonl`` (Q4/A03: only their presence is checked with
``lstat``), never runs tools, never takes the recorder lock and never creates, repairs, edits or removes files.

Report content is untrusted (A02): a valid digest proves only self-consistency, so every field is copied through
an explicit allowlist mirroring the Report Builder output, and every text is sanitized. This module is plain
Python (no FastAPI/Pydantic) so that importing it never requires the optional dashboard dependencies (A01).
"""

import math
import os
import platform
import re
import stat
from collections.abc import Iterator
from dataclasses import asdict, dataclass
from importlib import import_module
from pathlib import Path, PurePosixPath
from typing import Any

from .errors import NeuroPilotError, ValidationError
from .manifest import validate_session_id
from .quality import QUALITY_FILE, QUALITY_SCHEMA
from .report import (
    _REDACTIONS, FINAL_STATES, GROUP_REASON_KEYS, MANIFEST_FILE, METRIC_GROUPS, PAIR_STATES, REPORT_JSON,
    REPORT_SCHEMA, STATS_KEYS, VERDICTS, ReportOptions, _open_regular, _read_file, _valid_document,
    verify_report_pair,
)
from .resources import RESOURCES_FILE, RESOURCES_SCHEMA
from .storage import SessionStorage

MIB = 1024**2
NOT_EVALUATED = "not_evaluated"
SESSION_STATES = ("created", "recording", "stopping", "completed", "failed", "interrupted")
ACTIVE_STATES = ("recording", "stopping")
CHECK_NAMES = ("integrity", "completeness", "conformance", "reproducibility")
TEXT_LIMIT = 1024  # Per sanitized text; longer texts are cut (fixed report warnings fit).
KEY_LIMIT = 128
SCALAR_LIST_LIMIT = 64
MEDIA_TYPES = {".mkv": "video/x-matroska", ".mp4": "video/mp4", ".webm": "video/webm"}
MEDIA_CHUNK = 128 * 1024
SEARCH = re.compile(r"[0-9a-f-]{1,36}")
CONTROL = re.compile(r"[\x00-\x1f\x7f]")
COMPATIBILITY_NOTE = ("Reprodução manual e somente leitura, sem transcodificação nem remux; a compatibilidade do "
                      "contêiner/codec (por exemplo, MKV/H.264) depende do navegador e não é garantida.")
FALLBACK_NOTE = ("report.json ausente, inválido ou inconsistente: apenas metadados administrativos seguros e "
                 "estados de disponibilidade são apresentados. Para consolidar, execute o comando CLI "
                 "`report --root <raiz> <session_id>` (com --replace para regenerar).")

KNOWN_LIMITATIONS = (
    "I4B-06 (limitação aceita, herdada): SessionStorage.read não tem limite próprio de leitura; o dashboard faz "
    "uma leitura prévia limitada de manifest.json (read_limits.manifest_json_bytes) antes da leitura validada, e "
    "permanece uma janela residual entre as duas leituras.",
    "Sem transação conjunta entre report.json e report.md: o par é classificado por verify_report_pair e "
    "report.json é relido e revalidado em seguida; uma substituição concorrente entre essas leituras não é "
    "excluída.",
    "Reprodução de mídia: compatibilidade de MKV/H.264 com navegadores não é garantida; não há transcodificação, "
    "remux ou processamento de vídeo.",
    "A enumeração dos nomes do diretório raiz não é limitada; catalog_limits.max_catalog_entries limita apenas as "
    "entradas inspecionadas (manifestos e pares de relatório lidos) por consulta.",
    "O dashboard não detém o lock do gravador: processos locais concorrentes podem alterar arquivos durante uma "
    "consulta, e não há proteção absoluta contra eles nem contra limitações do sistema de arquivos.",
    "Os limites de leitura e de resposta limitam bytes lidos e serializados; não são limites de memória do "
    "processo.",
)
WARNINGS = (
    "Dashboard local estritamente somente leitura: não cria, repara, edita ou remove arquivos da raiz de sessões "
    "e não executa gravação, análise, relatório ou ferramentas externas.",
    "Vereditos técnicos (passed/failed/inconclusive) reproduzidos de report.json não equivalem a avaliação de "
    "critérios CA-*; experimental_evaluation = not_evaluated.",
    "Valores indisponíveis permanecem null (nunca zero), com motivo quando registrado.",
)


class DashboardError(NeuroPilotError):
    """Expected, presentable refusal: stable ``code``, HTTP status and a sanitized message."""

    def __init__(self, code: str, message: str, http_status: int) -> None:
        super().__init__(message)
        self.code, self.message, self.http_status = code, message, http_status


@dataclass(frozen=True)
class DashboardLimits:
    """Distinct limit categories (A06): bytes read per file, entries inspected, response size, pagination."""

    manifest_read_bytes: int = 64 * MIB
    report_read_bytes: int = ReportOptions().max_previous_report_bytes
    max_catalog_entries: int = 2000
    max_response_bytes: int = 16 * MIB
    default_limit: int = 50
    max_limit: int = 200

    def __post_init__(self) -> None:
        for name, value in asdict(self).items():
            if type(value) is not int or value < 1:
                raise ValidationError(f"Limite {name}: inteiro ≥ 1.")
        if self.default_limit > self.max_limit:
            raise ValidationError("Limite default_limit não pode exceder max_limit.")


def current_version() -> str:
    """Queried at call time (A05): never a copy frozen at import."""
    return str(import_module(__package__).__version__)


def clean(value: str, private: tuple[str, ...] = (), limit: int = TEXT_LIMIT) -> str:
    """Same redactions as the Report Builder (sanitize_text), with an explicit length bound."""
    text = CONTROL.sub(" ", value)
    for name in sorted(private, key=len, reverse=True):
        if name:
            text = text.replace(name, "<raiz>")
    for pattern, replacement in _REDACTIONS:
        text = pattern.sub(replacement, text)
    return text[:limit]


# --------------------------------------------------------------------------- allowlisted projection (A02)

SCALAR, TEXT = "scalar", "text"


@dataclass(frozen=True)
class _Map:
    """Object with dynamic keys: keys must match ``keys`` (or be any short text when None)."""
    value: Any
    keys: re.Pattern[str] | None = None
    max_items: int = 512


@dataclass(frozen=True)
class _List:
    item: Any
    max_items: int = 1000


def _fields(*names: str) -> dict[str, str]:
    return {name: SCALAR for name in names}


_STATUS = _fields("status", "reason")
_REGION = ("left", "top", "width", "height")
_METRIC = re.compile("|".join(f"(?:{pattern.pattern})" for _, pattern in METRIC_GROUPS))
_UNAVAILABLE_KEY = re.compile(f"(?:{_METRIC.pattern})|(?:{'|'.join(GROUP_REASON_KEYS)})")
_METRIC_ENTRY = {**_fields("unit", "valid_samples", "missing_samples", "availability", "effective_coverage"),
                 "unavailable_reasons": _Map(SCALAR), "stats": _fields(*STATS_KEYS)}

# Mirrors report._Builder.build(); anything else in report.json is counted and dropped, never copied.
REPORT_SPEC: dict[str, Any] = {
    "provenance": {
        "manifest": _fields("file", "schema_version", "size_bytes", "sha256", "sha256_role"),
        "quality": _fields("file", "schema_version", "size_bytes", "sha256", "origin_digest"),
        "resources": _fields("file", "schema_version", "size_bytes", "sha256", "records_read"),
    },
    "artifacts": {"manifest": _STATUS, "quality": _STATUS, "resources": _STATUS},
    "quality": {
        "origin": _fields("file", "schema_version", "analysis_digest", "reproduced_without_reinterpretation", "note"),
        "checks": {
            "integrity": {"status": SCALAR, "reasons": _List(TEXT)},
            "completeness": {**_fields("status", "tolerance_seconds", "shortfall_seconds"), "reasons": _List(TEXT),
                             "notes": _List(TEXT)},
            "conformance": {"status": SCALAR, "reasons": _List(TEXT), "items": _Map(
                _fields("status", "expected", "observed", "reason", "tolerance_seconds"),
                re.compile("codec|resolution|duration"))},
            "reproducibility": _fields("status", "reason", "previous_digest", "source_changed"),
        },
        "summary": {
            "source": _fields("name", "size_bytes", "sha256"),
            "container": _fields("readable", "unavailable_reason", "format_name", "duration_seconds",
                                 "duration_source", "start_seconds", "stream_count", "video_stream_count"),
            "video_stream": _fields("codec_name", "width", "height", "pix_fmt", "time_base", "r_frame_rate",
                                    "avg_frame_rate", "declared_frames"),
            "packets": _fields("status", "count", "keyframes", "total_bytes", "pts_missing", "dts_missing",
                               "pts_out_of_file_order", "messages_count"),
            "decode": _fields("status", "returncode", "frames", "time_base", "threads", "messages_count"),
            "presentation": _fields("frames", "first_pts_seconds", "end_seconds", "span_seconds", "pts_backwards",
                                    "pts_repeated", "identical_consecutive_frames"),
            "temporal": {
                **_fields("nominal_fps", "nominal_fps_source", "intervals_over_100ms", "nominal_slots_without_frame",
                          "mean_presentation_rate_fps", "unavailable_reason"),
                "intervals_ms": _fields(*STATS_KEYS),
                "histogram": _fields("lt_0_5T", "0_5T_to_1_5T", "1_5T_to_2_5T", "ge_2_5T", "T_ms"),
                "frames_vs_container_duration": _fields("expected_at_nominal", "difference", "deviation_percent"),
            },
            "tools": _fields("ffmpeg", "ffprobe"),
        },
    },
    "resources": {
        "origin": _fields("manifest_monitoring", "jsonl_file", "jsonl_schema_version"),
        "sampling": {**_fields("status", "interval_seconds", "expected_samples", "attempted_samples",
                               "written_samples", "missed", "temporal_coverage", "collector_errors", "error",
                               "final_samples"),
                     "errors_by_source": _Map(SCALAR)},
        "host": _fields("logical_cpus", "host_unavailable"),
        "gpu": _fields("fields", "unsupported_fields", "unavailable_reason", "returncode", "start_error",
                       "stop_error"),
        "metrics": {name: _Map(_METRIC_ENTRY, pattern) for name, pattern in METRIC_GROUPS},
        "final_sample": {**_fields("present", "seq", "elapsed_s"), "metrics": _Map(SCALAR, _METRIC),
                         "unavailable": _Map(SCALAR, _UNAVAILABLE_KEY),
                         "errors": _List(_fields("source", "code"))},
    },
    "storage": {
        "configured": _fields("min_free_bytes", "reserve_bytes", "video_budget_bytes"),
        "observed": {"preflight_free_bytes": SCALAR,
                     "storage_guard": _fields("status", "degraded", "failed_checks", "longest_gap_seconds",
                                              "min_free_bytes_observed", "reserve_bytes", "trigger", "last_error"),
                     "budget": _fields("video_budget_bytes", "final_video_bytes", "exceeded")},
    },
    "missing_information": _List(_fields("area", "field", "reason")),
    "inconsistencies": _List({"code": SCALAR, "sources": _List(TEXT), "detail": SCALAR}),
    "warnings_and_limitations": _List(TEXT),
}
REPORT_LIST_SECTIONS = ("missing_information", "inconsistencies", "warnings_and_limitations")
REPORT_KNOWN_KEYS = set(REPORT_SPEC) | {"report_id", "session", "experimental_evaluation"}
EXECUTION_SPEC = _fields("generator_version", "python", "started_at", "finished_at", "elapsed_seconds")

MANIFEST_SPEC: dict[str, Any] = {
    "configuration": {
        "display": SCALAR, "monitor": _fields("name", "mss_index", *_REGION), "region": _fields(*_REGION),
        "global_region": _fields(*_REGION),
        "video": _fields("fps", "duration_seconds", "encoder", "preset", "cq"),
        "resources": _fields("sample_interval_seconds"),
        "storage": _fields("min_free_bytes", "reserve_bytes", "video_budget_bytes"),
    },  # sessions_root (absolute host path) is never copied.
    "versions": _fields("application", "python", "ffmpeg", "ffprobe", "git_revision"),
    "recording": {**_fields("started_at", "ended_at", "elapsed_seconds", "shutdown_seconds", "stop_reason",
                            "returncode", "forced", "error", "stop_requested", "experimental_evaluation"),
                  "inspection": _fields("codec", "width", "height", "duration_seconds", "decode_checked")},
    "monitoring": {
        "preflight_free_bytes": SCALAR,
        "resources": _fields("status", "samples", "expected_samples", "attempted_samples", "written_samples",
                             "missed", "coverage", "temporal_coverage", "collector_errors", "error"),
        "storage_guard": _fields("status", "degraded", "failed_checks", "longest_gap_seconds",
                                 "min_free_bytes_observed", "reserve_bytes", "trigger", "last_error"),
        "budget": _fields("video_budget_bytes", "final_video_bytes", "exceeded"),
    },
}


class _Projector:
    """Copies only allowlisted fields; counts (never copies) what was ignored or cut."""

    def __init__(self, private: tuple[str, ...]) -> None:
        self.private = private
        self.ignored = 0
        self.truncated = 0

    def scalar(self, value: Any) -> Any:
        if value is None or type(value) in (bool, int):
            return value
        if type(value) is float:
            return value if math.isfinite(value) else None
        if isinstance(value, str):
            return clean(value, self.private)
        if (isinstance(value, list) and len(value) <= SCALAR_LIST_LIMIT
                and all(item is None or type(item) in (bool, int, float, str) for item in value)):
            return [self.scalar(item) for item in value]
        self.ignored += 1
        return None

    def project(self, value: Any, spec: Any) -> Any:
        if spec == SCALAR:
            return self.scalar(value)
        if spec == TEXT:
            if isinstance(value, str):
                return clean(value, self.private)
            self.ignored += value is not None
            return None
        if value is None:
            return None
        if isinstance(spec, dict):
            if not isinstance(value, dict):
                self.ignored += 1
                return None
            self.ignored += sum(1 for key in value if key not in spec)
            return {key: self.project(value.get(key), sub) for key, sub in spec.items()}
        if isinstance(spec, _Map):
            if not isinstance(value, dict):
                self.ignored += 1
                return None
            result: dict[str, Any] = {}
            for key, item in value.items():
                if (not isinstance(key, str) or len(key) > KEY_LIMIT
                        or (spec.keys is not None and not spec.keys.fullmatch(key))):
                    self.ignored += 1
                    continue
                name = clean(key, self.private, KEY_LIMIT)
                if name in result:  # Distinct raw keys may collapse to one redacted key: keep the first.
                    self.ignored += 1
                elif len(result) >= spec.max_items:
                    self.truncated += 1
                else:
                    result[name] = self.project(item, spec.value)
            return result
        if not isinstance(value, list):
            self.ignored += 1
            return None
        self.truncated += max(0, len(value) - spec.max_items)
        items = [self.project(item, spec.item) for item in value[:spec.max_items]]
        if spec.item == SCALAR:
            return items
        kept = [item for item in items if item is not None]  # Malformed entries are dropped, never promoted.
        self.ignored += len(items) - len(kept)
        return kept


# --------------------------------------------------------------------------- media

class MediaFile:
    """An open, regular, read-only video descriptor; always close it (context manager)."""

    def __init__(self, descriptor: int, size: int, media_type: str, filename: str) -> None:
        self.descriptor, self.size, self.media_type, self.filename = descriptor, size, media_type, filename

    def iter_range(self, start: int, end: int) -> Iterator[bytes]:
        """Bytes start..end inclusive, in bounded chunks; stops early if the file shrank."""
        position = start
        while position <= end:
            chunk = os.pread(self.descriptor, min(MEDIA_CHUNK, end + 1 - position), position)
            if not chunk:
                return
            position += len(chunk)
            yield chunk

    def close(self) -> None:
        if self.descriptor >= 0:
            os.close(self.descriptor)
            self.descriptor = -1

    def __enter__(self) -> "MediaFile":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()


RANGE = re.compile(r"bytes=(\d{0,19})-(\d{0,19})")


def parse_range(header: str | None, size: int) -> tuple[int, int] | None:
    """One ``bytes=`` range (RFC 9110) clipped to the file; None means the whole file. Anything else: 416."""
    if header is None:
        return None
    match = RANGE.fullmatch(header.strip())
    unsatisfiable = DashboardError("range_not_satisfiable", "Intervalo de bytes inválido ou não satisfazível.", 416)
    if match is None or not (match[1] or match[2]) or size < 1:
        raise unsatisfiable
    if match[1]:
        start = int(match[1])
        end = int(match[2]) if match[2] else size - 1
        if start >= size or end < start:
            raise unsatisfiable
        return start, min(end, size - 1)
    suffix = int(match[2])
    if suffix == 0:
        raise unsatisfiable
    return max(0, size - suffix), size - 1


# --------------------------------------------------------------------------- service

class DashboardService:
    """Read-only queries over one explicitly authorized, existing sessions root."""

    def __init__(self, root: str | Path, limits: DashboardLimits = DashboardLimits()) -> None:
        if not isinstance(limits, DashboardLimits):
            raise ValidationError("Limites: instância de DashboardLimits.")
        self.storage = SessionStorage(root)  # normalize_root: lexical, refuses symlinks; never creates.
        self.root = self.storage.root
        if not self.root.is_dir():
            raise ValidationError("raiz de sessões inexistente ou não é diretório; o dashboard não a cria.")
        self.limits = limits
        self.report_options = ReportOptions(max_previous_report_bytes=limits.report_read_bytes)
        self.private = (str(self.root), str(self.root.resolve()))

    # -- helpers -----------------------------------------------------------------------------------
    def _clean(self, value: str, limit: int = TEXT_LIMIT) -> str:
        return clean(value, self.private, limit)

    def _names(self) -> tuple[list[str], bool]:
        """Sorted directory (or link) names, cut at max_catalog_entries; the listing itself is not bounded."""
        if self.root.is_symlink() or not self.root.is_dir():
            raise DashboardError("artifact_unreadable", "Raiz de sessões indisponível.", 503)
        try:
            with os.scandir(self.root) as entries:
                names = sorted(entry.name for entry in entries
                               if entry.is_symlink() or entry.is_dir(follow_symlinks=False))
        except OSError as exc:
            raise DashboardError("artifact_unreadable", "Raiz de sessões ilegível.", 503) from exc
        limit = self.limits.max_catalog_entries
        return names[:limit], len(names) > limit

    def _load(self, name: str) -> tuple[dict[str, Any] | None, str | None]:
        """Validated manifest, after a bounded pre-read (I4B-06); errors become sanitized text."""
        try:
            session_dir = self.storage._session_dir(name)  # UUID v4 + no symlinks; never creates.
            _read_file(session_dir / MANIFEST_FILE, self.limits.manifest_read_bytes, MANIFEST_FILE)
            return self.storage.read(name), None
        except (NeuroPilotError, OSError) as exc:
            return None, self._clean(str(exc)) or type(exc).__name__

    def _pair(self, session_dir: Path) -> dict[str, Any]:
        try:
            pair = verify_report_pair(session_dir, options=self.report_options)
        except (NeuroPilotError, OSError) as exc:
            return {"status": "invalid_json", "reason": self._clean(str(exc))}
        reason = pair["reason"]
        return {"status": pair["status"], "reason": self._clean(reason) if isinstance(reason, str) else None}

    def _report(self, session_dir: Path, session_id: str) -> tuple[dict[str, Any] | None, dict[str, Any],
                                                                    str | None]:
        """(projection | None, pair state, reason it is unavailable)."""
        pair = self._pair(session_dir)
        if pair["status"] != "consistent":
            return None, pair, f"par de relatórios em estado {pair['status']}; report.json não é apresentado"
        try:  # Re-read and re-validate: verify_report_pair does not return the document (no joint transaction).
            data = _read_file(session_dir / REPORT_JSON, self.limits.report_read_bytes, REPORT_JSON)
        except (NeuroPilotError, OSError):
            data = None
        document = _valid_document(data)[0] if data is not None else None
        if document is None:
            return None, pair, "report.json alterado ou ilegível durante a consulta; não apresentado"
        body = document["report"]
        session = body.get("session")
        if body.get("report_id") != session_id or not isinstance(session, dict) or \
                session.get("session_id") != session_id:
            return None, pair, "report.json pertence a outra sessão; não apresentado"
        return self._project_report(document), pair, None

    def _project_report(self, document: dict[str, Any]) -> dict[str, Any]:
        body = document["report"]
        projector = _Projector(self.private)
        projector.ignored += sum(1 for key in body if key not in REPORT_KNOWN_KEYS)
        sections = {name: projector.project(body.get(name), spec) for name, spec in REPORT_SPEC.items()}
        for name in REPORT_LIST_SECTIONS:
            sections[name] = sections[name] or []
        execution = _Projector(self.private).project(document.get("execution"), EXECUTION_SPEC) or {}
        notes = []
        if projector.ignored:
            notes.append(f"{projector.ignored} campo(s) de report.json fora da allowlist ou de tipo inesperado "
                         "ignorado(s); conteúdo não copiado.")
        if projector.truncated:
            notes.append(f"{projector.truncated} item(ns) além dos limites de apresentação omitido(s).")
        return {"report_schema_version": document["schema_version"],
                "report_digest": self._clean(document["report_digest"], KEY_LIMIT),
                "generator_version": execution.get("generator_version"), **sections,
                "projection_notes": notes, "execution": execution, "experimental_evaluation": NOT_EVALUATED}

    def _availability(self, session_dir: Path, reference: str | None, *, referenced: bool = True) -> dict[str, Any]:
        """Presence by lstat only: content is never read and links are never followed."""
        if reference is None:
            return {"status": "absent", "reason": "não referenciado pelo manifesto"}
        try:
            info = os.lstat(session_dir / reference)
        except FileNotFoundError:
            return {"status": "absent", "reason": "inexistente" if referenced else None}
        except OSError as exc:
            return {"status": "unknown", "reason": self._clean(exc.strerror or type(exc).__name__)}
        if stat.S_ISLNK(info.st_mode):
            return {"status": "unsafe", "reason": "link simbólico recusado"}
        if not stat.S_ISREG(info.st_mode):
            return {"status": "unsafe", "reason": "não é arquivo regular"}
        return {"status": "present", "reason": None if referenced else "presente, mas não referenciado pelo manifesto"}

    def _artifacts(self, session_dir: Path, manifest: dict[str, Any]) -> dict[str, Any]:
        references = manifest["artifacts"]
        resources = references.get("resources")
        return {
            "manifest": {"status": "present", "reason": None},
            "quality": self._availability(session_dir, QUALITY_FILE, referenced=False),
            "resources": (self._availability(session_dir, resources) if resources is not None
                          else self._availability(session_dir, RESOURCES_FILE, referenced=False)),
            "video": self._availability(session_dir, references.get("video")),
        }

    def _media_info(self, manifest: dict[str, Any], video: dict[str, Any], session_dir: Path) -> dict[str, Any]:
        reference = manifest["artifacts"].get("video")
        name = self._clean(PurePosixPath(reference).name, KEY_LIMIT) if reference else None
        media_type = MEDIA_TYPES.get(PurePosixPath(reference).suffix.lower()) if reference else None
        size = None
        if video["status"] == "present":
            try:
                size = os.lstat(session_dir / reference).st_size  # type: ignore[operator]
            except OSError:
                size = None
        if manifest["schema_version"] == 1 or reference is None:
            blocked = "sessão sem vídeo registrado"
        elif manifest["state"] not in FINAL_STATES:
            blocked = f"sessão em estado {manifest['state']}; reprodução apenas após o encerramento"
        elif video["status"] != "present":
            blocked = f"vídeo indisponível ({video['status']})"
        elif media_type is None:
            blocked = "contêiner não suportado para reprodução manual"
        else:
            blocked = None
        return {"present": video["status"] == "present", "artifact_name": name, "size_bytes": size,
                "media_type": media_type, "playable_allowed": blocked is None, "blocked_reason": blocked,
                "compatibility_note": COMPATIBILITY_NOTE}

    def _manifest_projection(self, manifest: dict[str, Any]) -> dict[str, Any]:
        projector = _Projector(self.private)
        projected = {key: projector.project(manifest.get(key), spec) for key, spec in MANIFEST_SPEC.items()}
        return {"session_id": manifest["session_id"], "manifest_schema_version": manifest["schema_version"],
                "state": manifest["state"], "created_at": self._clean(manifest["created_at"], KEY_LIMIT),
                "configuration": projected["configuration"] or {}, "versions": projected["versions"] or {},
                "recording": projected["recording"], "monitoring": projected["monitoring"]}

    def _item(self, name: str) -> tuple[dict[str, Any], dict[str, Any] | None]:
        manifest, error = self._load(name)
        if manifest is None:
            return {"session_id": self._clean(name, KEY_LIMIT), "status": "invalid", "state": None,
                    "manifest_schema_version": None, "created_at": None, "stop_reason": None,
                    "report_pair_status": None, "error": error}, None
        recording = manifest.get("recording") or {}
        pair = self._pair(self.root / name)
        stop_reason = recording.get("stop_reason")
        return {"session_id": name, "status": "valid", "state": manifest["state"],
                "manifest_schema_version": manifest["schema_version"],
                "created_at": self._clean(manifest["created_at"], KEY_LIMIT),
                "stop_reason": self._clean(stop_reason, KEY_LIMIT) if isinstance(stop_reason, str) else None,
                "report_pair_status": pair["status"], "error": None}, manifest

    def _validate_id(self, session_id: Any) -> str:
        try:
            return validate_session_id(session_id)
        except ValidationError as exc:
            raise DashboardError("invalid_session_id", "Identificador de sessão inválido (UUID v4 canônico).",
                                 400) from exc

    def _existing(self, session_id: Any) -> Path:
        session_id = self._validate_id(session_id)
        session_dir = self.root / session_id
        if not os.path.lexists(session_dir):
            raise DashboardError("session_not_found", "Sessão inexistente na raiz autorizada.", 404)
        return session_dir

    # -- public queries ------------------------------------------------------------------------------
    def health(self) -> dict[str, Any]:
        return {"status": "ok", "read_only": True, "version": current_version(),
                "experimental_evaluation": NOT_EVALUATED}

    def about(self) -> dict[str, Any]:
        limits = self.limits
        return {
            "version": current_version(), "python": platform.python_version(), "read_only": True,
            "schemas": {"manifest": [1, 2, 3], "quality": QUALITY_SCHEMA, "resources": RESOURCES_SCHEMA,
                        "report": REPORT_SCHEMA},
            "limits": {
                "read_limits": {"manifest_json_bytes": limits.manifest_read_bytes,
                                "report_json_bytes": limits.report_read_bytes,
                                "report_markdown_bytes": limits.report_read_bytes},
                "catalog_limits": {"max_catalog_entries": limits.max_catalog_entries},
                "response_limits": {"max_response_bytes": limits.max_response_bytes,
                                    "applies_to": "corpo JSON serializado de cada resposta da API; não se aplica ao "
                                                  "streaming de mídia (servido em blocos) nem limita a memória."},
                "pagination": {"default_limit": limits.default_limit, "max_limit": limits.max_limit,
                               "note": "A paginação apenas fatia a resposta de /api/v1/sessions; não limita a "
                                       "leitura: cada consulta inspeciona até max_catalog_entries entradas."},
            },
            "known_limitations": list(KNOWN_LIMITATIONS), "warnings_and_limitations": list(WARNINGS),
            "experimental_evaluation": NOT_EVALUATED,
        }

    def sessions(self, *, state: str | None = None, report_status: str | None = None, search: str | None = None,
                 limit: int | None = None, offset: int = 0) -> dict[str, Any]:
        limit = self.limits.default_limit if limit is None else limit
        invalid = DashboardError("invalid_parameter", "Parâmetro de consulta inválido.", 400)
        if type(limit) is not int or not 1 <= limit <= self.limits.max_limit or type(offset) is not int \
                or offset < 0:
            raise invalid
        if state is not None and state not in (*SESSION_STATES, "invalid"):
            raise invalid
        if report_status is not None and report_status not in PAIR_STATES:
            raise invalid
        if search is not None and not SEARCH.fullmatch(search):
            raise invalid
        names, truncated = self._names()
        items = []
        for name in names:
            if search is not None and not name.startswith(search):
                continue
            item = self._item(name)[0]
            if state is not None and (item["state"] or "invalid") != state:
                continue
            if report_status is not None and item["report_pair_status"] != report_status:
                continue
            items.append(item)
        page = items[offset:offset + limit]
        return {"items": page, "total": len(items), "limit": limit, "offset": offset,
                "has_more": offset + len(page) < len(items), "catalog_truncated": truncated,
                "experimental_evaluation": NOT_EVALUATED}

    def overview(self) -> dict[str, Any]:
        names, truncated = self._names()
        by_state = {name: 0 for name in (*SESSION_STATES, "invalid")}
        pairs = {name: 0 for name in PAIR_STATES}
        verdicts = {name: {**{verdict: 0 for verdict in VERDICTS}, "unavailable": 0} for name in CHECK_NAMES}
        valid = considered = inconsistencies = 0
        for name in names:
            item, manifest = self._item(name)
            by_state[item["state"] or "invalid"] += 1
            if manifest is None:
                continue
            valid += 1
            pairs[item["report_pair_status"]] += 1
            if item["report_pair_status"] != "consistent":
                continue
            projection = self._report(self.root / name, name)[0]
            if projection is None:
                continue
            considered += 1
            inconsistencies += len(projection["inconsistencies"])
            checks = (projection["quality"] or {}).get("checks") or {}
            for check in CHECK_NAMES:
                status = (checks.get(check) or {}).get("status")
                verdicts[check][status if status in VERDICTS else "unavailable"] += 1
        return {"total_entries": len(names), "valid_entries": valid, "invalid_entries": len(names) - valid,
                "catalog_truncated": truncated, "max_catalog_entries": self.limits.max_catalog_entries,
                "by_state": by_state, "report_pair": pairs, "reports_considered": considered,
                "inconsistencies_total": inconsistencies, "technical_integrity_only": True,
                "technical_verdicts": verdicts,
                "note": "Vereditos técnicos reproduzidos de report.json consistentes; não representam avaliação de "
                        "critérios CA-* nem aprovação operacional.",
                "experimental_evaluation": NOT_EVALUATED}

    def session_detail(self, session_id: Any) -> dict[str, Any]:
        session_dir = self._existing(session_id)
        manifest, error = self._load(session_id)
        result: dict[str, Any] = {"session_id": session_id, "status": "invalid", "error": error, "manifest": None,
                                  "artifacts_availability": None, "report_pair": None, "report_projection": None,
                                  "report_unavailable_reason": None, "fallback_note": None, "media_info": None,
                                  "experimental_evaluation": NOT_EVALUATED}
        if manifest is None:
            return result
        projection, pair, reason = self._report(session_dir, session_id)
        artifacts = self._artifacts(session_dir, manifest)
        result.update(status="valid", manifest=self._manifest_projection(manifest), artifacts_availability=artifacts,
                      report_pair=pair, report_projection=projection, report_unavailable_reason=reason,
                      fallback_note=None if projection is not None else FALLBACK_NOTE,
                      media_info=self._media_info(manifest, artifacts["video"], session_dir))
        return result

    def open_media(self, session_id: Any) -> MediaFile:
        """Open the session video read-only for manual playback (A04); the caller must close it."""
        session_dir = self._existing(session_id)
        manifest, _ = self._load(session_id)
        unavailable = DashboardError("media_not_available", "Mídia indisponível para reprodução manual.", 404)
        if manifest is None:
            raise unavailable
        if manifest["state"] in ACTIVE_STATES:
            raise DashboardError("session_active", "Sessão em gravação; reprodução apenas após o encerramento.", 409)
        info = self._media_info(manifest, self._artifacts(session_dir, manifest)["video"], session_dir)
        if not info["playable_allowed"]:
            raise unavailable
        try:
            descriptor = _open_regular(session_dir / manifest["artifacts"]["video"], "vídeo")
        except (NeuroPilotError, OSError) as exc:
            raise unavailable from exc
        if descriptor is None:
            raise unavailable
        return MediaFile(descriptor, os.fstat(descriptor).st_size, info["media_type"], info["artifact_name"])
