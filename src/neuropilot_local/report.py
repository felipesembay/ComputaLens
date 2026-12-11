"""I4b — Report Builder: generic, offline consolidation of persisted technical evidence of one session.

Reads ``manifest.json`` (v1/v2/v3), ``quality.json`` (I4a, schema 1) and ``resources.jsonl`` (I3, schema 1) and
writes ``report.json`` (canonical) plus ``report.md`` (rendered exclusively from the JSON structure). It never runs
FFmpeg/FFprobe, nvidia-smi, psutil, MSS or disk queries, never reads the video and never modifies a source.

Contracts (decisions D1–D8 and adjustments A01–A06 of docs/I4B_AUTHORIZATION.md):

* Consolidation, not evaluation: ``experimental_evaluation`` is always ``"not_evaluated"``; quality verdicts are
  reproduced verbatim with provenance, never reinterpreted; absent values stay ``null`` with a reason.
* Optional artifacts that are absent, invalid, of unknown schema or inconsistent are reported with their status and
  reason and are never promoted to trusted evidence. Security violations (symlinks, non-regular files), read-limit
  violations and I/O errors abort generation before any replacement, preserving earlier reports.
* Privacy: explicit allowlists of copied fields; every copied text is sanitized (paths, credentials).
* Persistence: both temporaries are written and fsynced first, then ``report.md`` and finally ``report.json`` are
  replaced. There is no joint atomic transaction: the canonical JSON is preserved when its own replacement fails, but
  the Markdown may then be desynchronized. ``verify_report_pair`` detects that, read-only, without repairing.
"""

from __future__ import annotations

import errno
import hashlib
import json
import math
import os
import platform
import re
import stat
import tempfile
import time
from collections.abc import Iterable, Iterator
from contextlib import ExitStack
from dataclasses import asdict, dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any

from . import __version__
from .errors import NeuroPilotError, ValidationError
from .json_io import _constant, _object
from .paths import normalize_root, reject_symlinks
from .quality import QUALITY_FILE, QUALITY_SCHEMA, analysis_digest, describe
from .quality import REPORT_KIND as QUALITY_KIND
from .resources import RESOURCES_FILE, RESOURCES_SCHEMA
from .session import recording_lock, utc_now
from .storage import SessionStorage

MIB = 1024**2
REPORT_SCHEMA = 1
REPORT_KIND = "neuropilot.session_report"
REPORT_JSON = "report.json"
REPORT_MD = "report.md"
MANIFEST_FILE = "manifest.json"
MANIFEST_READ_LIMIT = 64 * MIB  # Fixed cap for hashing the (already validated) manifest; not configurable.
READ_CHUNK = 64 * 1024
DETAIL_LIMIT = 240
FINAL_STATES = ("completed", "failed", "interrupted")
VERDICTS = ("passed", "failed", "inconclusive")
# verify_report_pair states, in decision order (A05).
PAIR_STATES = ("absent", "missing_json", "missing_markdown", "invalid_json", "invalid_markdown", "mismatch",
               "consistent")
MARKER = re.compile(r"<!-- neuropilot-report-meta: schema=(\d+) session=(\S+) digest=(sha256:[0-9a-f]+) -->")
SHA256_ROLE = "identificação do conteúdo consolidado; não prova integridade, completude ou conformidade"

# Allowed computational metrics (D6). Anything else is ignored and only counted, never copied (A03).
METRIC_GROUPS = (
    ("host_global", re.compile(
        r"^(cpu\.global\.percent_total|mem\.global\.(total_bytes|available_bytes|used_percent)"
        r"|gpu\d{1,3}\.(util_percent|mem_used_bytes|mem_total_bytes|temp_c|encoder\.util_percent"
        r"|encoder\.sessions|encoder\.average_fps)|disk\.(free_bytes|total_bytes))$")),
    ("neuropilot_tree", re.compile(
        r"^(cpu\.(tree|ffmpeg)\.(percent_one_cpu|percent_total)|mem\.(tree|ffmpeg)\.rss_bytes)$")),
    ("video_growth", re.compile(r"^video\.size_bytes$")),
)
GROUP_REASON_KEYS = {"cpu_memory": ("cpu.", "mem."), "gpu": ("gpu",)}  # Whole-source unavailability markers.
SUMMARY_FIELDS = ("status", "samples", "expected_samples", "attempted_samples", "written_samples", "missed",
                  "coverage", "temporal_coverage", "valid_samples_by_metric", "availability_by_metric",
                  "effective_coverage_by_metric", "collector_errors", "error")
STATS_KEYS = ("n", "min", "p5", "p50", "p95", "p99", "max", "mean", "stdev")

FIXED_WARNINGS = (
    "Este relatório consolida evidências previamente persistidas e não executa nova decodificação, análise ou "
    "medição.",
    "Avaliação experimental de critérios CA-01 a CA-09 não é realizada pelo Report Builder "
    "(experimental_evaluation = 'not_evaluated').",
    "A geração do relatório (código de saída 0) não aprova a integridade das origens, não indica disponibilidade "
    "integral das informações e não valida desempenho operacional.",
    "Vereditos de quality.json são reproduzidos sem reinterpretação; 'passed' técnico não equivale a aprovação de "
    "critério experimental.",
    "Estatísticas descritivas somente sobre amostras periódicas (trigger 'tick'): percentis por interpolação linear "
    "entre postos (posição (n − 1)·q), desvio padrão populacional, aritmética exata (Fraction) arredondada a 6 casas; "
    "a amostra final é apresentada separadamente e valores ausentes permanecem null, nunca zero.",
    "Métricas globais da máquina incluem outros processos (por exemplo, o simulador); a soma de RSS da árvore "
    "de processos pode contar memória compartilhada mais de uma vez.",
)


# --------------------------------------------------------------------------- options and injection seams

@dataclass(frozen=True)
class ReportOptions:
    """Read limits (A04). File-size limits bound what is read and parsed; they are not process memory limits."""
    max_quality_bytes: int = 64 * MIB
    max_resources_bytes: int = 128 * MIB
    max_resources_lines: int = 200_000
    max_line_bytes: int = 1 * MIB
    max_previous_report_bytes: int = 64 * MIB

    def __post_init__(self) -> None:
        for name, value in asdict(self).items():
            if type(value) is not int or value < 1:
                raise ValidationError(f"Parâmetro {name}: inteiro ≥ 1.")

    def limits(self) -> dict[str, int]:
        return asdict(self)


class ReportInterrupted(KeyboardInterrupt):
    """Ctrl+C classified by persistence phase (A01); still a KeyboardInterrupt (exit code 130)."""

    def __init__(self, phase: str) -> None:
        super().__init__(phase)
        self.phase = phase
        self.previous_preserved = phase == "before_persistence"


def _fsync(descriptor: int) -> None:
    os.fsync(descriptor)


def _replace_file(source: Path, target: Path) -> None:
    os.replace(source, target)


def _unlink(path: Path) -> None:
    path.unlink(missing_ok=True)


def _checkpoint(name: str) -> None:
    """No-op between persistence steps; tests inject signals here."""


# --------------------------------------------------------------------------- sanitization (A03)

_REDACTIONS = (
    (re.compile(r"(?i)\bbearer\s+\S+"), "Bearer <redigido>"),
    (re.compile(r"(?i)\b([a-z][a-z0-9+.-]*://)[^\s/@]+@"), r"\1<redigido>@"),
    (re.compile(r"(?i)\b(password|passwd|pwd|senha|secret|token|api[_-]?key|access[_-]?key|authorization"
                r"|credentials?)(\s*[:=]\s*)(\S+)"), r"\1\2<redigido>"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "<redigido>"),
    (re.compile(r"~/\S+"), "<caminho>"),
    (re.compile(r"(?<![\w.~<>/])/[^\s\"'<>|,;:()\[\]{}]+"), "<caminho>"),
)


def sanitize_text(value: str, private: tuple[str, ...] = ()) -> str:
    """Remove known private roots, absolute paths and credential-looking values; bounded length."""
    text = value
    for name in sorted(private, key=len, reverse=True):
        if name:
            text = text.replace(name, "<raiz>")
    for pattern, replacement in _REDACTIONS:
        text = pattern.sub(replacement, text)
    return text[:DETAIL_LIMIT]


def _is_number(value: Any) -> bool:
    return type(value) in (int, float) and math.isfinite(value)


def _same(left: Any, right: Any) -> bool:
    """Type-aware JSON equality: booleans never equal 0/1 (I4B-03); int/float still compare numerically."""
    if type(left) is bool or type(right) is bool:
        return type(left) is type(right) and left == right
    if isinstance(left, dict) and isinstance(right, dict):
        return left.keys() == right.keys() and all(_same(left[key], right[key]) for key in left)
    if isinstance(left, list) and isinstance(right, list):
        return len(left) == len(right) and all(_same(a, b) for a, b in zip(left, right))
    return left == right


def _is_schema(value: Any, expected: int) -> bool:
    return type(value) is int and value == expected


# --------------------------------------------------------------------------- bounded, non-following reads (A04)

def _read_capped(descriptor: int, limit: int, label: str) -> bytes:
    """Read at most ``limit`` bytes; the cap holds on the bytes actually read, whatever stat said before."""
    chunks: list[bytes] = []
    total = 0
    while chunk := os.read(descriptor, min(READ_CHUNK, limit + 1 - total)):
        total += len(chunk)
        if total > limit:
            raise NeuroPilotError(f"{label}: excede o limite de leitura de {limit} bytes.")
        chunks.append(chunk)
    return b"".join(chunks)


def _open_regular(path: Path, label: str) -> int | None:
    """Open read-only without following links; ``None`` when absent. O_NONBLOCK: a FIFO never blocks the open."""
    reject_symlinks(path)
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK)
    except FileNotFoundError:
        return None
    except OSError as exc:
        if exc.errno == errno.ELOOP:
            raise ValidationError(f"{label}: link simbólico recusado.") from exc
        raise NeuroPilotError(f"{label}: leitura impossível ({exc.strerror}).") from exc
    try:
        if not stat.S_ISREG(os.fstat(descriptor).st_mode):
            raise ValidationError(f"{label}: não é arquivo regular; leitura recusada.")
    except BaseException:
        os.close(descriptor)
        raise
    return descriptor


def _read_file(path: Path, limit: int, label: str) -> bytes | None:
    descriptor = _open_regular(path, label)
    if descriptor is None:
        return None
    try:
        if os.fstat(descriptor).st_size > limit:
            raise NeuroPilotError(f"{label}: excede o limite de leitura de {limit} bytes.")
        return _read_capped(descriptor, limit, label)
    finally:
        os.close(descriptor)


def _parse_json(data: bytes) -> Any:
    """Strict JSON (no duplicate keys, no NaN/Infinity); raises ValueError on anything else."""
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=_object, parse_constant=_constant)
    except (NeuroPilotError, RecursionError) as exc:
        raise ValueError(str(exc)) from exc


def _sha256(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


class _JsonlReader:
    """Stream lines of resources.jsonl with total-size, line-count and per-line limits applied while reading."""

    def __init__(self, descriptor: int, options: ReportOptions) -> None:
        self.descriptor, self.options = descriptor, options
        self.digest = hashlib.sha256()
        self.size = 0
        self.lines = 0

    def _count(self, length: int) -> None:
        """``length`` includes the line terminator when there is one."""
        self.lines += 1
        if self.lines > self.options.max_resources_lines:
            raise NeuroPilotError(f"resources.jsonl: excede o limite de {self.options.max_resources_lines} linhas.")
        if length > self.options.max_line_bytes:
            raise NeuroPilotError(f"resources.jsonl: linha {self.lines} excede o limite de "
                                  f"{self.options.max_line_bytes} bytes.")

    def __iter__(self) -> Iterator[tuple[int, bytes]]:
        pending = b""
        while True:
            chunk = os.read(self.descriptor, READ_CHUNK)
            if chunk:
                self.size += len(chunk)
                if self.size > self.options.max_resources_bytes:
                    raise NeuroPilotError(f"resources.jsonl: excede o limite de leitura de "
                                          f"{self.options.max_resources_bytes} bytes.")
                self.digest.update(chunk)
                pending += chunk
                *complete, pending = pending.split(b"\n")
                for line in complete:
                    self._count(len(line) + 1)  # Terminated line: its size counts the terminator.
                    yield self.lines, line
                if len(pending) > self.options.max_line_bytes:  # Even unterminated it would exceed.
                    raise NeuroPilotError(f"resources.jsonl: linha {self.lines + 1} excede o limite de "
                                          f"{self.options.max_line_bytes} bytes.")
                continue
            if pending:  # Unterminated last line (possibly truncated).
                self._count(len(pending))
                yield self.lines, pending
            return


# --------------------------------------------------------------------------- report construction

class _Builder:
    def __init__(self, storage: SessionStorage, manifest: dict[str, Any], directory: Path,
                 options: ReportOptions) -> None:
        self.manifest, self.directory, self.options = manifest, directory, options
        self.schema = manifest["schema_version"]
        self.private = (str(storage.root), str(directory), str(directory.resolve()), str(storage.root.resolve()))
        self.missing: list[dict[str, Any]] = []
        self.inconsistencies: list[dict[str, Any]] = []
        self.warnings: list[str] = list(FIXED_WARNINGS)

    # -- small helpers ---------------------------------------------------------------------------
    def text(self, value: Any) -> str | None:
        return sanitize_text(value, self.private) if isinstance(value, str) else None

    def scalar(self, value: Any) -> Any:
        if value is None or type(value) is bool or type(value) is int:
            return value
        if type(value) is float:
            return value if math.isfinite(value) else None
        if isinstance(value, str):
            return self.text(value)
        if isinstance(value, list) and all(item is None or type(item) in (bool, int, float, str) for item in value):
            return [self.scalar(item) for item in value]
        return None

    def pick(self, source: Any, keys: tuple[str, ...]) -> dict[str, Any] | None:
        if not isinstance(source, dict):
            return None
        return {key: self.scalar(source.get(key)) for key in keys}

    def _counts(self, items: Iterable[tuple[Any, int]]) -> dict[str, int]:
        """Sanitize keys first, then add: distinct raw texts may collapse to one redacted key (I4B-04)."""
        totals: dict[str, int] = {}
        for raw, count in items:
            key = self.text(raw) if isinstance(raw, str) else None
            if key is not None:
                totals[key] = totals.get(key, 0) + count
        return dict(sorted(totals.items()))

    def need(self, area: str, field: str, reason: str) -> None:
        self.missing.append({"area": area, "field": field, "reason": reason})

    def inconsistent(self, code: str, sources: list[str], detail: str) -> None:
        self.inconsistencies.append({"code": code, "sources": sources, "detail": sanitize_text(detail, self.private)})

    # -- session ---------------------------------------------------------------------------------
    def session(self) -> dict[str, Any]:
        manifest = self.manifest
        configuration = manifest["configuration"]
        region_keys = ("left", "top", "width", "height")
        selected = {  # Explicit allowlist: sessions_root (absolute host path) is never copied (D5).
            "display": self.text(configuration.get("display")),
            "monitor": self.pick(configuration.get("monitor"), ("name", "mss_index", *region_keys)),
            "region": self.pick(configuration.get("region"), region_keys),
            "global_region": self.pick(configuration.get("global_region"), region_keys),
            "video": self.pick(configuration.get("video"), ("fps", "duration_seconds", "encoder", "preset", "cq")),
            "resources": self.pick(configuration.get("resources"), ("sample_interval_seconds",)),
            "storage": self.pick(configuration.get("storage"),
                                 ("min_free_bytes", "reserve_bytes", "video_budget_bytes")),
        }
        recording = None
        if self.schema == 1:
            self.need("recording", "recording", "manifesto v1 administrativo, sem gravação")
        else:
            keys = ("started_at", "ended_at", "elapsed_seconds", "shutdown_seconds", "stop_reason", "returncode",
                    "forced", "error")
            if self.schema == 3:
                keys += ("stop_requested", "experimental_evaluation")
            source = manifest["recording"]
            recording = self.pick(source, keys)
            recording["inspection"] = self.pick(source.get("inspection"),
                                                ("codec", "width", "height", "duration_seconds", "decode_checked"))
        return {"session_id": manifest["session_id"], "manifest_schema_version": self.schema,
                "state": manifest["state"], "created_at": manifest["created_at"], "configuration": selected,
                "versions": self.pick(manifest["versions"],
                                      ("application", "python", "ffmpeg", "ffprobe", "git_revision")),
                "recording": recording}

    # -- quality.json ---------------------------------------------------------------------------------
    def quality(self) -> tuple[dict[str, Any], dict[str, Any] | None, dict[str, Any]]:
        """Returns (artifact status, provenance, quality block); raises only on security/limit/I-O errors."""
        empty = {"origin": None, "checks": None, "summary": None}
        data = _read_file(self.directory / QUALITY_FILE, self.options.max_quality_bytes, QUALITY_FILE)
        if data is None:
            return self._quality_unusable("absent", "quality.json inexistente", None), None, empty
        provenance: dict[str, Any] = {"file": QUALITY_FILE, "schema_version": None, "size_bytes": len(data),
                                      "sha256": _sha256(data), "origin_digest": None}
        if not data:
            return self._quality_unusable("invalid", "arquivo vazio", provenance), provenance, empty
        try:
            document = _parse_json(data)
        except ValueError:
            return self._quality_unusable("invalid", "JSON inválido, não UTF-8 ou com valores não finitos/duplicados",
                                          provenance), provenance, empty
        if not isinstance(document, dict):
            return self._quality_unusable("invalid", "conteúdo não é objeto JSON", provenance), provenance, empty
        if type(document.get("schema_version")) is int:
            provenance["schema_version"] = document["schema_version"]
        if not _is_schema(document.get("schema_version"), QUALITY_SCHEMA) or document.get("kind") != QUALITY_KIND:
            return self._quality_unusable("unknown_schema", "schema_version ou kind não suportados; conteúdo não "
                                          "interpretado", provenance), provenance, empty
        analysis, digest = document.get("analysis"), document.get("analysis_digest")
        if not isinstance(analysis, dict) or not isinstance(digest, str):
            return self._quality_unusable("invalid", "estrutura incompleta (analysis/analysis_digest)",
                                          provenance), provenance, empty
        provenance["origin_digest"] = self.text(digest)
        try:
            recomputed = analysis_digest(analysis)
        except (TypeError, ValueError):
            return self._quality_unusable("invalid", "analysis não serializável", provenance), provenance, empty
        if recomputed != digest:
            self.inconsistent("quality_digest_mismatch", [QUALITY_FILE],
                              "analysis_digest armazenado difere do recalculado sobre analysis")
            return self._quality_unusable("digest_mismatch", "analysis_digest não corresponde a analysis",
                                          provenance), provenance, empty
        checks = analysis.get("checks")
        reproducibility = document.get("reproducibility")
        well_formed = isinstance(checks, dict) and isinstance(reproducibility, dict) and all(
            isinstance(checks.get(name), dict) and checks[name].get("status") in VERDICTS
            for name in ("integrity", "completeness", "conformance")) and reproducibility.get("status") in VERDICTS
        if not well_formed:
            return self._quality_unusable("invalid", "estrutura incompleta (checks/reproducibility)",
                                          provenance), provenance, empty
        recording = self.manifest.get("recording") or {}
        expected = {"session_id": self.manifest["session_id"], "manifest_schema_version": self.schema,
                    "state": self.manifest["state"], "stop_reason": recording.get("stop_reason"),
                    "video_artifact": self.manifest["artifacts"].get("video")}
        context = analysis.get("context") if isinstance(analysis.get("context"), dict) else {}
        divergent = [key for key, value in expected.items() if not _same(context.get(key), value)]
        source = analysis.get("source") if isinstance(analysis.get("source"), dict) else {}
        if expected["video_artifact"] is None or source.get("name") != Path(expected["video_artifact"]).name:
            divergent.append("source.name")
        if divergent:
            self.inconsistent("quality_context_mismatch", [QUALITY_FILE, MANIFEST_FILE],
                              "campos divergentes: " + ", ".join(divergent))
            return self._quality_unusable("inconsistent", "contexto de quality.json diverge do manifesto",
                                          provenance), provenance, empty
        block = {
            "origin": {"file": QUALITY_FILE, "schema_version": QUALITY_SCHEMA, "analysis_digest": self.text(digest),
                       "reproduced_without_reinterpretation": True,
                       "note": "Vereditos técnicos do Quality Analyzer (I4a) reproduzidos sem reinterpretação; não "
                               "equivalem a aprovação de critérios CA-*."},
            "checks": self._checks(checks, reproducibility),
            "summary": self._quality_summary(analysis),
        }
        return {"status": "present_valid", "reason": None}, provenance, block

    def _quality_unusable(self, status: str, reason: str, provenance: dict[str, Any] | None) -> dict[str, Any]:
        self.need("quality", QUALITY_FILE, reason if status == "absent" else f"{status}: {reason}")
        return {"status": status, "reason": reason}

    def _reasons(self, value: Any) -> list[str]:
        return [self.text(item) for item in value if isinstance(item, str)] if isinstance(value, list) else []

    def _checks(self, checks: dict[str, Any], reproducibility: dict[str, Any]) -> dict[str, Any]:
        integrity, completeness, conformance = checks["integrity"], checks["completeness"], checks["conformance"]
        items: dict[str, Any] = {}
        source_items = conformance.get("items") if isinstance(conformance.get("items"), dict) else {}
        for name in ("codec", "resolution", "duration"):
            if isinstance(source_items.get(name), dict):
                items[name] = self.pick(source_items[name],
                                        ("status", "expected", "observed", "reason", "tolerance_seconds"))
        return {
            "integrity": {"status": integrity["status"], "reasons": self._reasons(integrity.get("reasons"))},
            "completeness": {"status": completeness["status"], "reasons": self._reasons(completeness.get("reasons")),
                             "tolerance_seconds": self.scalar(completeness.get("tolerance_seconds")),
                             "shortfall_seconds": self.scalar(completeness.get("shortfall_seconds")),
                             "notes": self._reasons(completeness.get("notes"))},
            "conformance": {"status": conformance["status"], "reasons": self._reasons(conformance.get("reasons")),
                            "items": items},
            "reproducibility": self.pick(reproducibility, ("status", "reason", "previous_digest", "source_changed")),
        }

    def _quality_summary(self, analysis: dict[str, Any]) -> dict[str, Any]:
        def messages(section: Any) -> int | None:
            if isinstance(section, dict) and isinstance(section.get("messages"), dict):
                count = section["messages"].get("count")
                return count if type(count) is int else None
            return None

        temporal = analysis.get("temporal") if isinstance(analysis.get("temporal"), dict) else {}
        packets, decode = analysis.get("packets"), analysis.get("decode")
        packets_block = self.pick(packets, ("status", "count", "keyframes", "total_bytes", "pts_missing",
                                            "dts_missing", "pts_out_of_file_order"))
        decode_block = self.pick(decode, ("status", "returncode", "frames", "time_base", "threads"))
        for block, section in ((packets_block, packets), (decode_block, decode)):
            if block is not None:
                block["messages_count"] = messages(section)  # Counts only: tool diagnostics are not copied (A03).
        return {
            "source": self.pick(analysis.get("source"), ("name", "size_bytes", "sha256")),
            "container": self.pick(analysis.get("container"), (
                "readable", "unavailable_reason", "format_name", "duration_seconds", "duration_source",
                "start_seconds", "stream_count", "video_stream_count")),
            "video_stream": self.pick(analysis.get("video_stream"), (
                "codec_name", "width", "height", "pix_fmt", "time_base", "r_frame_rate", "avg_frame_rate",
                "declared_frames")),
            "packets": packets_block,
            "decode": decode_block,
            "presentation": self.pick(analysis.get("presentation"), (
                "frames", "first_pts_seconds", "end_seconds", "span_seconds", "pts_backwards", "pts_repeated",
                "identical_consecutive_frames")),
            "temporal": None if not temporal else {
                **self.pick(temporal, ("nominal_fps", "nominal_fps_source", "intervals_over_100ms",  # type: ignore[dict-item]
                                       "nominal_slots_without_frame", "mean_presentation_rate_fps",
                                       "unavailable_reason")),
                "intervals_ms": self.pick(temporal.get("intervals_ms"), STATS_KEYS),
                "histogram": self.pick(temporal.get("histogram"),
                                       ("lt_0_5T", "0_5T_to_1_5T", "1_5T_to_2_5T", "ge_2_5T", "T_ms")),
                "frames_vs_container_duration": self.pick(temporal.get("frames_vs_container_duration"),
                                                          ("expected_at_nominal", "difference", "deviation_percent")),
            },
            "tools": self.pick(analysis.get("tools"), ("ffmpeg", "ffprobe")),
        }

    # -- resources.jsonl ------------------------------------------------------------------------------
    def resources(self) -> tuple[dict[str, Any], dict[str, Any] | None, dict[str, Any]]:
        reference = self.manifest["artifacts"].get("resources")
        block: dict[str, Any] = {"origin": None, "sampling": None, "host": None, "gpu": None, "metrics": None,
                                 "final_sample": None}
        if reference is None:
            if os.path.lexists(self.directory / RESOURCES_FILE):
                self.inconsistent("resources_unreferenced", [RESOURCES_FILE, MANIFEST_FILE],
                                  "resources.jsonl presente na pasta, mas não referenciado pelo manifesto; não lido")
            reason = {1: "manifesto v1 sem monitoramento de recursos",
                      2: "manifesto v2 sem monitoramento de recursos"}.get(
                          self.schema, "manifesto v3 sem referência a resources.jsonl")
            self.need("resources", RESOURCES_FILE, reason)
            return {"status": "absent", "reason": reason}, None, block
        monitoring = self.manifest["monitoring"]["resources"]
        # Attributed to resources.jsonl only once the file is consolidated (I4B-01).
        block["origin"] = {"manifest_monitoring": True, "jsonl_file": None, "jsonl_schema_version": None}
        block["sampling"] = {
            "status": monitoring["status"],
            "interval_seconds": self.manifest["configuration"]["resources"]["sample_interval_seconds"],
            **{key: monitoring[key] for key in ("expected_samples", "attempted_samples", "written_samples",
                                                 "missed", "temporal_coverage", "collector_errors")},
            "error": self.text(monitoring["error"]), "final_samples": None, "errors_by_source": None,
        }
        descriptor = _open_regular(self.directory / reference, RESOURCES_FILE)
        if descriptor is None:
            self.inconsistent("resources_missing_referenced", [MANIFEST_FILE, RESOURCES_FILE],
                              "manifesto referencia resources.jsonl, arquivo inexistente")
            self.need("resources", RESOURCES_FILE, "referenciado pelo manifesto e inexistente")
            return {"status": "missing_referenced", "reason": "arquivo referenciado inexistente"}, None, block
        parser = _ResourcesParser(self, monitoring)
        try:
            status, reason, reader = parser.parse(_JsonlReader(descriptor, self.options))
        finally:
            os.close(descriptor)
        provenance = {"file": RESOURCES_FILE, "schema_version": parser.observed_schema,  # Only what was read.
                      "size_bytes": reader.size, "sha256": "sha256:" + reader.digest.hexdigest(),
                      "records_read": reader.lines}
        if status not in ("present_valid", "incomplete"):
            self.need("resources", RESOURCES_FILE, f"{status}: {reason}")
            return {"status": status, "reason": reason}, provenance, block
        if status == "incomplete":
            self.need("resources", "summary", reason)
        assert parser.parsed is not None  # Set whenever the structure is valid.
        block["origin"].update(jsonl_file=RESOURCES_FILE, jsonl_schema_version=parser.observed_schema)
        self._resource_details(block, parser.parsed)
        return {"status": status, "reason": reason}, provenance, block

    def _resource_details(self, block: dict[str, Any], parsed_data: dict[str, Any]) -> None:
        header, ticks, finals, summary = (parsed_data["header"], parsed_data["ticks"], parsed_data["finals"],
                                          parsed_data["summary"])
        if summary is not None:
            block["sampling"]["final_samples"] = summary.get("final_samples") if type(
                summary.get("final_samples")) is int else None
            errors = summary.get("errors_by_source")
            block["sampling"]["errors_by_source"] = self._counts(
                (k, v) for k, v in errors.items() if type(v) is int) if isinstance(errors, dict) else None
        host = header.get("host") if isinstance(header.get("host"), dict) else {}
        cpus = host.get("logical_cpus")
        block["host"] = {"logical_cpus": cpus if type(cpus) is int and cpus > 0 else None,
                         "host_unavailable": self.text(header.get("host_unavailable"))}
        summary = summary or {}
        block["gpu"] = {"fields": self.scalar(header.get("gpu_fields")),
                        "unsupported_fields": self.scalar(header.get("gpu_unsupported_fields")),
                        "unavailable_reason": self.text(header.get("gpu_unavailable")),
                        "returncode": self.scalar(summary.get("gpu_returncode")),
                        "start_error": self.text(summary.get("gpu_start_error")),
                        "stop_error": self.text(summary.get("gpu_stop_error"))}
        units = header.get("units") if isinstance(header.get("units"), dict) else {}
        names: set[str] = set()
        unknown: set[str] = set()
        for record in ticks + finals:
            for key in list(record["metrics"]) + list(record["unavailable"]):
                if _group(key) is not None:
                    names.add(key)
                elif key not in GROUP_REASON_KEYS:
                    unknown.add(key)
        if unknown:
            self.warnings.append(f"{len(unknown)} métrica(s) não reconhecida(s) ignorada(s); nomes não copiados "
                                 "para o relatório.")
        written = len(ticks)
        expected = self.manifest["monitoring"]["resources"]["expected_samples"]
        groups: dict[str, dict[str, Any]] = {name: {} for name, _ in METRIC_GROUPS}
        for name in sorted(names):
            values: list[Fraction] = []
            reasons: dict[str, int] = {}
            for tick in ticks:
                value = tick["metrics"].get(name)
                if _is_number(value):
                    values.append(Fraction(value))
                    continue
                reason = _reason_for(name, tick["unavailable"])
                reasons[reason] = reasons.get(reason, 0) + 1
            valid = len(values)
            entry = {
                "unit": self.text(units.get(re.sub(r"^gpu\d+\.", "gpu<N>.", name))),
                "valid_samples": valid, "missing_samples": written - valid,
                "unavailable_reasons": self._counts(reasons.items()),
                "availability": None if written == 0 else round(float(Fraction(valid, written)), 6),
                "effective_coverage": None if not expected else round(float(min(Fraction(1),
                                                                                 Fraction(valid, expected))), 6),
                "stats": describe(values),
            }
            if valid == 0:
                self.need("resources", name, "nenhuma amostra periódica válida")
            groups[_group(name)][name] = entry  # type: ignore[index]
        block["metrics"] = groups
        if finals:
            final = finals[-1]
            block["final_sample"] = {
                "present": True, "seq": final["seq"], "elapsed_s": self.scalar(final.get("elapsed_s")),
                "metrics": {k: self.scalar(v) for k, v in sorted(final["metrics"].items()) if _group(k)},
                "unavailable": {k: self.text(v) for k, v in sorted(final["unavailable"].items())
                                if _group(k) or k in GROUP_REASON_KEYS},
                "errors": [{"source": self.text(e.get("source")), "code": self.text(e.get("code"))}
                           for e in final["errors"] if isinstance(e, dict)],
            }
        else:
            block["final_sample"] = {"present": False, "seq": None, "elapsed_s": None, "metrics": None,
                                     "unavailable": None, "errors": None}
            self.need("resources", "final_sample", "amostra final ausente")

    # -- storage ---------------------------------------------------------------------------------
    def storage(self) -> dict[str, Any]:
        configured = self.pick(self.manifest["configuration"]["storage"],
                               ("min_free_bytes", "reserve_bytes", "video_budget_bytes"))
        observed: dict[str, Any] = {"preflight_free_bytes": None, "storage_guard": None, "budget": None}
        if self.schema != 3:
            self.need("storage", "monitoring", f"manifesto v{self.schema} sem monitoramento de armazenamento")
            return {"configured": configured, "observed": observed}
        monitoring = self.manifest["monitoring"]
        observed["preflight_free_bytes"] = monitoring["preflight_free_bytes"]
        observed["storage_guard"] = self.pick(monitoring["storage_guard"], (
            "status", "degraded", "failed_checks", "longest_gap_seconds", "min_free_bytes_observed",
            "reserve_bytes", "trigger", "last_error"))
        observed["budget"] = self.pick(monitoring["budget"], ("video_budget_bytes", "final_video_bytes", "exceeded"))
        for field, value in (("preflight_free_bytes", observed["preflight_free_bytes"]),
                             ("storage_guard.min_free_bytes_observed",
                              observed["storage_guard"]["min_free_bytes_observed"]),
                             ("budget.final_video_bytes", observed["budget"]["final_video_bytes"])):
            if value is None:
                self.need("storage", field, "não registrado no manifesto")
        return {"configured": configured, "observed": observed}

    # -- assembly ---------------------------------------------------------------------------------
    def build(self, manifest_bytes: bytes) -> dict[str, Any]:
        session = self.session()
        quality_artifact, quality_provenance, quality_block = self.quality()
        resources_artifact, resources_provenance, resources_block = self.resources()
        storage = self.storage()
        return {
            "report_id": self.manifest["session_id"],
            "session": session,
            "provenance": {
                "manifest": {"file": MANIFEST_FILE, "schema_version": self.schema, "size_bytes": len(manifest_bytes),
                             "sha256": _sha256(manifest_bytes), "sha256_role": SHA256_ROLE},
                "quality": quality_provenance,
                "resources": resources_provenance,
            },
            "artifacts": {"manifest": {"status": "present_valid", "reason": None}, "quality": quality_artifact,
                          "resources": resources_artifact},
            "quality": quality_block,
            "resources": resources_block,
            "storage": storage,
            "missing_information": self.missing,
            "inconsistencies": self.inconsistencies,
            "warnings_and_limitations": self.warnings,
            "experimental_evaluation": "not_evaluated",
        }


def _group(name: str) -> str | None:
    for group, pattern in METRIC_GROUPS:
        if pattern.match(name):
            return group
    return None


def _reason_for(name: str, unavailable: dict[str, Any]) -> str:
    reason = unavailable.get(name)
    if isinstance(reason, str):
        return reason
    for marker, prefixes in GROUP_REASON_KEYS.items():
        if name.startswith(prefixes) and isinstance(unavailable.get(marker), str):
            return unavailable[marker]
    return "ausente no registro"


class _ResourcesParser:
    """Structural validation of resources.jsonl and cross-checks against the manifest (never trusted blindly)."""

    def __init__(self, builder: _Builder, monitoring: dict[str, Any]) -> None:
        self.builder, self.monitoring = builder, monitoring
        self.parsed: dict[str, Any] | None = None  # Records of a structurally valid file, per instance.
        self.observed_schema: int | None = None  # Header schema_version actually read (I4B-01).

    def parse(self, reader: _JsonlReader) -> tuple[str, str | None, _JsonlReader]:
        header: dict[str, Any] | None = None
        ticks: list[dict[str, Any]] = []
        finals: list[dict[str, Any]] = []
        summary: dict[str, Any] | None = None
        after_summary = 0
        failure: str | None = None
        unknown_schema = False
        for number, raw in reader:  # Limits are enforced for the whole file even after a structural failure.
            if failure is not None:
                continue
            try:
                record = _parse_json(raw)
            except ValueError:
                failure = f"linha {number}: JSON inválido, truncado ou com valor não finito"
                continue
            if not isinstance(record, dict):
                failure = f"linha {number}: registro não é objeto JSON"
                continue
            if number == 1:
                if record.get("kind") != "header":
                    failure = "linha 1: cabeçalho ausente"
                    continue
                if type(record.get("schema_version")) is int:
                    self.observed_schema = record["schema_version"]
                if not _is_schema(record.get("schema_version"), RESOURCES_SCHEMA):
                    failure, unknown_schema = "linha 1: schema_version do cabeçalho não suportado", True
                else:
                    header = record
                continue
            if summary is not None:
                after_summary += 1
                continue
            failure = self._record_problem(record, number, len(ticks) + len(finals) + 1, bool(finals))
            if failure is not None:
                continue
            if record["kind"] == "summary":
                summary = record
            elif record["trigger"] == "tick":
                ticks.append(record)
            else:
                finals.append(record)
        if reader.lines == 0:
            failure = "arquivo vazio"
        if failure is not None:
            return ("unknown_schema" if unknown_schema else "invalid"), failure, reader
        assert header is not None
        self.parsed = {"header": header, "ticks": ticks, "finals": finals, "summary": summary}
        before = len(self.builder.inconsistencies)
        self._cross_check(header, ticks, finals, summary, after_summary)
        if len(self.builder.inconsistencies) > before:
            return "inconsistent", "resources.jsonl diverge do manifesto ou de si mesmo", reader
        if summary is None:
            reason = f"linha summary ausente (status do monitor: {self.monitoring['status']})"
            self.builder.warnings.append(f"resources.jsonl sem linha summary; status do monitor "
                                         f"'{self.monitoring['status']}' torna a ausência coerente.")
            return "incomplete", reason, reader
        return "present_valid", None, reader

    @staticmethod
    def _record_problem(record: dict[str, Any], number: int, expected_seq: int, after_final: bool) -> str | None:
        if not _is_schema(record.get("schema_version"), RESOURCES_SCHEMA):
            return f"linha {number}: schema_version inesperado"
        kind = record.get("kind")
        if kind == "summary":
            return None
        if kind != "sample":
            return f"linha {number}: kind inesperado"
        if type(record.get("seq")) is not int or record["seq"] != expected_seq:
            return f"linha {number}: seq não contínuo (esperado {expected_seq})"
        if record.get("trigger") not in ("tick", "final"):
            return f"linha {number}: trigger inválido"
        if record["trigger"] == "tick" and after_final:
            return f"linha {number}: amostra periódica após a amostra final"
        metrics, unavailable, errors = record.get("metrics"), record.get("unavailable"), record.get("errors")
        if not isinstance(metrics, dict) or not isinstance(unavailable, dict) or not isinstance(errors, list):
            return f"linha {number}: metrics/unavailable/errors com tipo inválido"
        if not all(value is None or _is_number(value) for value in metrics.values()):
            return f"linha {number}: valor de métrica não numérico"
        if not all(isinstance(value, str) for value in unavailable.values()):
            return f"linha {number}: motivo de indisponibilidade não textual"
        return None

    def _cross_check(self, header: dict[str, Any], ticks: list[dict[str, Any]], finals: list[dict[str, Any]],
                     summary: dict[str, Any] | None, after_summary: int) -> None:
        builder, manifest, monitoring = self.builder, self.builder.manifest, self.monitoring
        both = [RESOURCES_FILE, MANIFEST_FILE]
        if header.get("session_id") != manifest["session_id"]:
            builder.inconsistent("resources_session_mismatch", both, "header.session_id difere do manifesto")
        interval = manifest["configuration"]["resources"]["sample_interval_seconds"]
        if not _is_number(header.get("interval_s")) or float(header["interval_s"]) != float(interval):
            builder.inconsistent("resources_interval_mismatch", both,
                                 "header.interval_s difere de configuration.resources.sample_interval_seconds")
        if len(ticks) != monitoring["written_samples"]:
            builder.inconsistent("resources_tick_count_mismatch", both,
                                 f"{len(ticks)} amostra(s) periódica(s) no arquivo; manifesto registra "
                                 f"{monitoring['written_samples']}")
        expected_valid = monitoring["valid_samples_by_metric"]
        observed_keys = {key for tick in ticks for key in tick["metrics"]}
        for key in sorted(set(expected_valid) | observed_keys):
            counted = sum(1 for tick in ticks if _is_number(tick["metrics"].get(key)))
            if not _same(expected_valid.get(key), counted):
                name = key if _group(key) is not None or key in GROUP_REASON_KEYS else "não reconhecida"  # I4B-05
                builder.inconsistent("resources_valid_count_mismatch", both,
                                     f"métrica {name}: {counted} válida(s) no arquivo; manifesto registra "
                                     f"{_cell(expected_valid.get(key))}")
        if summary is None:
            if monitoring["status"] == "complete":
                builder.inconsistent("resources_summary_missing", both,
                                     "manifesto registra status complete, mas o arquivo não tem linha summary")
        else:
            for field in SUMMARY_FIELDS:
                if not _same(summary.get(field), monitoring[field]):
                    builder.inconsistent("resources_summary_mismatch", both,
                                         f"campo {field} do summary difere de monitoring.resources")
            if not _same(summary.get("final_samples"), len(finals)):
                builder.inconsistent("resources_final_count_mismatch", [RESOURCES_FILE],
                                     "summary.final_samples difere das amostras finais do arquivo")
        if after_summary:
            builder.inconsistent("resources_records_after_summary", [RESOURCES_FILE],
                                 f"{after_summary} registro(s) após a linha summary")


# --------------------------------------------------------------------------- Markdown derivation

def _cell(value: Any) -> str:
    if isinstance(value, str):
        text = value
    elif value is None:
        text = "null"
    else:
        text = json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)
    return text.replace("\\", "\\\\").replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def _inline(value: Any) -> str:
    return "`" + _cell(value).replace("`", "'") + "`"


def _table(headers: tuple[str, ...], rows: list[tuple[Any, ...]]) -> list[str]:
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join(_cell(item) for item in row) + " |" for row in rows]
    return lines


GROUP_TITLES = {"host_global": "Máquina (global; inclui outros processos)",
                "neuropilot_tree": "Árvore de processos NeuroPilot (FFmpeg incluído)",
                "video_growth": "Crescimento do arquivo de vídeo"}


def render_markdown(document: dict[str, Any]) -> str:
    """Pure function of schema_version, kind, report and report_digest; ``execution`` is never read."""
    if (not isinstance(document, dict) or not _is_schema(document.get("schema_version"), REPORT_SCHEMA)
            or document.get("kind") != REPORT_KIND or not isinstance(document.get("report"), dict)
            or not isinstance(document.get("report_digest"), str)):
        raise ValueError("documento não é um relatório de sessão de schema 1")
    report, digest = document["report"], document["report_digest"]
    session = report["session"]
    lines = [
        f"# Relatório técnico da sessão {session['session_id']}", "",
        f"<!-- neuropilot-report-meta: schema={REPORT_SCHEMA} session={report['report_id']} digest={digest} -->", "",
        f"- Esquema do relatório: {REPORT_SCHEMA} (`{REPORT_KIND}`)",
        f"- report_digest: `{digest}`",
        f"- experimental_evaluation: `{report['experimental_evaluation']}`",
        "", "> Derivado exclusivamente de report.json (fonte canônica). Consolidação offline de evidências "
        "persistidas; não é avaliação de critérios CA-* nem aprovação de integridade.", "",
        "## 1. Proveniência e disponibilidade dos artefatos", "",
    ]
    rows = []
    for name in ("manifest", "quality", "resources"):
        artifact, provenance = report["artifacts"][name], report["provenance"][name] or {}
        rows.append((name, artifact["status"], artifact["reason"], provenance.get("size_bytes"),
                     provenance.get("sha256")))
    lines += _table(("Artefato", "Estado", "Motivo", "Bytes", "SHA-256"), rows)
    lines += ["", "## 2. Sessão e gravação", ""]
    for key in ("session_id", "manifest_schema_version", "state", "created_at"):
        lines.append(f"- {key}: {_inline(session[key])}")
    for key, value in session["configuration"].items():
        lines.append(f"- configuration.{key}: {_inline(value)}")
    for key, value in (session["versions"] or {}).items():
        lines.append(f"- versions.{key}: {_inline(value)}")
    recording = session["recording"]
    lines.append("")
    if recording is None:
        lines.append("Gravação: ausente (manifesto administrativo).")
    else:
        lines += _table(("Campo de recording", "Valor"), list(recording.items()))
    quality = report["quality"]
    lines += ["", "## 3. Integridade técnica reproduzida de quality.json", ""]
    if quality["checks"] is None:
        artifact = report["artifacts"]["quality"]
        lines.append(f"Indisponível: {_inline(artifact['status'])} — {_cell(artifact['reason'])}. Nenhum veredito "
                     "foi promovido.")
    else:
        lines += [f"> Origem: quality.json, analysis_digest {_inline(quality['origin']['analysis_digest'])}. "
                  "Vereditos reproduzidos sem reinterpretação; não equivalem a aprovação de critérios CA-*.", ""]
        checks = quality["checks"]
        rows = [(name, checks[name]["status"], "; ".join(checks[name]["reasons"]))
                for name in ("integrity", "completeness", "conformance")]
        reproducibility = checks["reproducibility"] or {}
        rows.append(("reproducibility", reproducibility.get("status"), reproducibility.get("reason")))
        lines += _table(("Verificação", "Estado", "Justificativas"), rows)
        items = checks["conformance"]["items"]
        if items:
            lines += [""] + _table(("Item de conformidade", "Estado", "Esperado", "Observado", "Motivo"), [
                (name, item["status"], item["expected"], item["observed"], item["reason"])
                for name, item in items.items()])
        lines.append("")
        for key, value in quality["summary"].items():
            lines.append(f"- summary.{key}: {_inline(value)}")
    resources = report["resources"]
    lines += ["", "## 4. Recursos computacionais (descritivo)", ""]
    if resources["sampling"] is None:
        lines.append(f"Indisponível: {_cell(report['artifacts']['resources']['reason'])}.")
    else:
        for key, value in resources["sampling"].items():
            lines.append(f"- sampling.{key}: {_inline(value)}")
        for key in ("host", "gpu"):
            lines.append(f"- {key}: {_inline(resources[key])}")
    if resources["metrics"] is None:
        artifact = report["artifacts"]["resources"]
        lines += ["", f"Estatísticas não promovidas: {_inline(artifact['status'])} — {_cell(artifact['reason'])}."]
    else:
        for group, title in GROUP_TITLES.items():
            lines += ["", f"### {title}", ""]
            rows = []
            for name, entry in resources["metrics"][group].items():
                stats = entry["stats"] or {}
                rows.append((name, entry["unit"], entry["valid_samples"], entry["missing_samples"],
                             entry["availability"], entry["effective_coverage"], stats.get("min"), stats.get("p50"),
                             stats.get("p95"), stats.get("max"), entry["unavailable_reasons"]))
            lines += _table(("Métrica", "Unidade", "Válidas", "Ausentes", "Disponibilidade", "Cobertura efetiva",
                             "min", "p50", "p95", "max", "Motivos de ausência"), rows)
        lines += ["", f"- final_sample (fora das estatísticas): {_inline(resources['final_sample'])}"]
    storage = report["storage"]
    lines += ["", "## 5. Armazenamento", "", f"- configured: {_inline(storage['configured'])}"]
    for key, value in storage["observed"].items():
        lines.append(f"- observed.{key}: {_inline(value)}")
    lines += ["", "## 6. Informações ausentes", ""]
    lines += _table(("Área", "Campo", "Motivo"), [(i["area"], i["field"], i["reason"])
                                                   for i in report["missing_information"]]) \
        if report["missing_information"] else ["Nenhuma."]
    lines += ["", "## 7. Inconsistências identificadas", ""]
    lines += _table(("Código", "Fontes", "Detalhe"), [(i["code"], ", ".join(i["sources"]), i["detail"])
                                                       for i in report["inconsistencies"]]) \
        if report["inconsistencies"] else ["Nenhuma."]
    lines += ["", "## 8. Advertências e limitações", ""]
    lines += [f"- {_cell(text)}" for text in report["warnings_and_limitations"]]
    return "\n".join(lines) + "\n"


# --------------------------------------------------------------------------- pair verification (A05)

def _valid_document(data: bytes) -> tuple[dict[str, Any] | None, str | None]:
    try:
        document = _parse_json(data)
    except ValueError:
        return None, "JSON inválido"
    if (not isinstance(document, dict) or not _is_schema(document.get("schema_version"), REPORT_SCHEMA)
            or document.get("kind") != REPORT_KIND or not isinstance(document.get("report"), dict)
            or not isinstance(document.get("report_digest"), str)):
        return None, "estrutura ou esquema não suportados"
    try:
        if analysis_digest(document["report"]) != document["report_digest"]:
            return None, "report_digest não corresponde ao conteúdo"
    except (TypeError, ValueError):
        return None, "report não serializável"
    outputs = document.get("execution", {}).get("outputs") if isinstance(document.get("execution"), dict) else None
    if not isinstance(outputs, dict) or not isinstance(outputs.get("markdown_sha256"), str):
        return None, "execution.outputs.markdown_sha256 ausente"
    try:  # The body must be re-derivable: a digest over an incomplete body is not a valid report (I4B-07).
        render_markdown(document)
    except (KeyError, TypeError, ValueError, AttributeError, IndexError):
        return None, "corpo de report incompleto; Markdown não rederivável"
    return document, None


def _inspect(path: Path, limit: int) -> tuple[str, bytes | None, str | None]:
    """('absent' | 'invalid' | 'present', bytes, reason) — never follows links, never writes."""
    try:
        data = _read_file(path, limit, path.name)
    except (NeuroPilotError, OSError) as exc:
        return "invalid", None, sanitize_text(str(exc))
    return ("absent", None, None) if data is None else ("present", data, None)


def verify_report_pair(session_dir: str | Path, *, options: ReportOptions = ReportOptions()) -> dict[str, Any]:
    """Classify the report.json/report.md pair on disk (states in PAIR_STATES); read-only, no repair."""
    if not isinstance(options, ReportOptions):
        raise ValidationError("Opções: instância de ReportOptions.")
    directory = normalize_root(session_dir)  # Anchors relative paths and checks the original components.
    limit = options.max_previous_report_bytes
    json_state, json_data, json_reason = _inspect(directory / REPORT_JSON, limit)
    md_state, md_data, md_reason = _inspect(directory / REPORT_MD, limit)

    def result(status: str, reason: str | None) -> dict[str, Any]:
        return {"status": status, "reason": reason}

    if json_state == "absent" and md_state == "absent":
        return result("absent", "nenhum relatório presente")
    if json_state == "absent":
        return result("missing_json", "report.md sem report.json (órfão)")
    if json_state == "invalid":
        return result("invalid_json", json_reason)
    document, problem = _valid_document(json_data)  # type: ignore[arg-type]
    if document is None:
        return result("invalid_json", problem)
    if md_state == "absent":
        return result("missing_markdown", "report.json sem report.md")
    if md_state == "invalid":
        return result("invalid_markdown", md_reason)
    try:
        text = md_data.decode("utf-8")  # type: ignore[union-attr]
    except UnicodeError:
        return result("invalid_markdown", "report.md não é UTF-8")
    marker = MARKER.search(text)
    if marker is None:
        return result("invalid_markdown", "marcador neuropilot-report-meta ausente")
    if marker.group(3) != document["report_digest"] or marker.group(2) != document["report"].get("report_id"):
        return result("mismatch", "marcador de report.md diverge de report.json")
    if _sha256(md_data) != document["execution"]["outputs"]["markdown_sha256"]:  # type: ignore[arg-type]
        return result("mismatch", "SHA-256 de report.md difere do registrado em report.json")
    try:
        rendered = render_markdown(document)
    except (KeyError, TypeError, ValueError):
        return result("mismatch", "report.json não permite rederivar o Markdown")
    if rendered != text:
        return result("mismatch", "report.md difere do Markdown rederivado de report.json")
    return result("consistent", None)


# --------------------------------------------------------------------------- session wrapper and persistence

class _Phase:
    def __init__(self) -> None:
        self.name = "before_persistence"


def _check_targets(targets: tuple[Path, Path], replace: bool) -> None:
    for target in targets:
        reject_symlinks(target)  # Includes dangling links: refused before any read or replacement.
        if os.path.lexists(target):
            if not replace:
                raise NeuroPilotError(f"Já existe relatório ({REPORT_JSON}/{REPORT_MD}); use --replace para "
                                      "substituir.")
            if not target.is_file():
                raise ValidationError(f"{target.name} existente não é arquivo regular.")


def _no_previous() -> dict[str, Any]:
    return {"present": False, "valid": None, "previous_digest": None, "identical_to_previous": None}


def _previous(target: Path, options: ReportOptions) -> dict[str, Any]:
    data = _read_file(target, options.max_previous_report_bytes, f"{REPORT_JSON} anterior")
    if data is None:
        return _no_previous()
    document, _ = _valid_document(data)
    if document is None:
        return {"present": True, "valid": False, "previous_digest": None, "identical_to_previous": None}
    return {"present": True, "valid": True, "previous_digest": document["report_digest"],
            "identical_to_previous": None}


def _write_temporary(directory: Path, prefix: str, data: bytes, temporaries: list[Path]) -> Path:
    descriptor, name = tempfile.mkstemp(dir=directory, prefix=prefix, suffix=".tmp")
    path = Path(name)
    temporaries.append(path)  # Registered before writing: any failure cleans it.
    try:
        view = memoryview(data)
        while view:
            view = view[os.write(descriptor, view):]
        _fsync(descriptor)
    finally:
        os.close(descriptor)
    return path


def _persist(directory: Path, json_bytes: bytes, md_bytes: bytes, phase: _Phase, had_json: bool) -> None:
    """Prepare and fsync both temporaries, then replace report.md and finally the canonical report.json (D4/A02)."""
    temporaries: list[Path] = []
    try:
        md_temp = _write_temporary(directory, ".report-md-", md_bytes, temporaries)
        json_temp = _write_temporary(directory, ".report-json-", json_bytes, temporaries)
        phase.name = "replacing_markdown"
        _replace_file(md_temp, directory / REPORT_MD)
        temporaries.remove(md_temp)
        phase.name = "markdown_replaced"
        _checkpoint("markdown_replaced")
        phase.name = "replacing_json"
        try:
            _replace_file(json_temp, directory / REPORT_JSON)
        except OSError as exc:
            kept = ("o report.json anterior (fonte canônica) foi preservado, mas report.md pode estar dessincronizado"
                    if had_json else "report.json não existia e não foi criado; report.md ficou sem fonte canônica "
                    "(dessincronizado)")
            raise NeuroPilotError(f"Falha ao substituir report.json após substituir report.md: {kept}; nenhum "
                                  "reparo automático foi feito. Reexecute com --replace.") from exc
        temporaries.remove(json_temp)
        phase.name = "completed"
        _checkpoint("completed")
    except BaseException as error:
        for path in temporaries:
            try:
                _unlink(path)
            except OSError as cleanup_error:  # The original exception always wins (A02); no host path in note (A03).
                error.add_note(f"Falha ao limpar temporário {path.name}: {type(cleanup_error).__name__} "
                               f"({cleanup_error.strerror or 'sem detalhe'}).")
        raise


def _bounded_manifest(storage: SessionStorage, session_id: str) -> None:
    """Read manifest.json with MANIFEST_READ_LIMIT before SessionStorage.read, which has no size limit.

    Uses the same confinement as SessionStorage (UUID session id, no symlinks); absence is left to
    SessionStorage.read for its usual message. A swap between this read and SessionStorage.read is caught
    afterwards by the byte comparison under the lock, but that later read itself remains unbounded.
    """
    session_dir = storage._session_dir(session_id)  # Validates the id and rejects symlinks; never creates.
    _read_file(session_dir / MANIFEST_FILE, MANIFEST_READ_LIMIT, MANIFEST_FILE)  # Raises above the limit.


def _check_state(manifest: dict[str, Any]) -> None:
    if manifest["schema_version"] in (2, 3) and manifest["state"] not in FINAL_STATES:
        raise NeuroPilotError(f"Sessão em estado {manifest['state']}; o relatório exige gravação encerrada "
                              "(completed, failed ou interrupted).")


def report_session(root: str | Path, session_id: str, *, replace: bool = False,
                   options: ReportOptions = ReportOptions()) -> dict[str, Any]:
    """Consolidate one session into report.json + report.md; sources are only read."""
    if not isinstance(options, ReportOptions):
        raise ValidationError("Opções: instância de ReportOptions.")
    if type(replace) is not bool:
        raise ValidationError("Parâmetro replace: booleano.")
    phase = _Phase()
    try:
        return _generate(SessionStorage(root), session_id, replace, options, phase)
    except ReportInterrupted:
        raise
    except KeyboardInterrupt as exc:
        raise ReportInterrupted(phase.name) from exc


def _generate(storage: SessionStorage, session_id: str, replace: bool, options: ReportOptions,
              phase: _Phase) -> dict[str, Any]:
    _bounded_manifest(storage, session_id)  # Size cap before the unbounded validated read (I4B-06).
    manifest = storage.read(session_id)  # Validated, confined, no symlinks; before the lock (never creates root).
    _check_state(manifest)
    directory = storage.root / session_id
    targets = (directory / REPORT_JSON, directory / REPORT_MD)
    _check_targets(targets, replace)
    with ExitStack() as stack:
        try:
            stack.enter_context(recording_lock(storage.root))
        except NeuroPilotError as exc:
            if not isinstance(exc.__cause__, BlockingIOError):
                raise  # Security errors (e.g. symlinked lock) are never reported as concurrency.
            raise NeuroPilotError("Raiz de sessões ocupada por gravação, análise ou outro relatório; relatório não "
                                  "gerado.") from exc
        if storage.read(session_id) != manifest:
            raise NeuroPilotError("manifest.json alterado antes da geração; relatório não gerado.")
        _check_targets(targets, replace)
        previous = _previous(targets[0], options) if replace else _no_previous()
        started_at, started = utc_now(), time.monotonic()
        manifest_bytes = _read_file(directory / MANIFEST_FILE, MANIFEST_READ_LIMIT, MANIFEST_FILE)
        try:
            same = manifest_bytes is not None and _parse_json(manifest_bytes) == manifest
        except ValueError:
            same = False
        if not same:
            raise NeuroPilotError("manifest.json alterado durante a geração; relatório não gerado.")
        body = _Builder(storage, manifest, directory, options).build(manifest_bytes)  # type: ignore[arg-type]
        document: dict[str, Any] = {"schema_version": REPORT_SCHEMA, "kind": REPORT_KIND, "report": body,
                                    "report_digest": analysis_digest(body)}
        md_bytes = render_markdown(document).encode("utf-8")
        if previous["valid"]:
            previous["identical_to_previous"] = previous["previous_digest"] == document["report_digest"]
        document["execution"] = {
            "generator_version": __version__, "python": platform.python_version(),
            "started_at": started_at, "finished_at": utc_now(), "elapsed_seconds": round(time.monotonic() - started, 3),
            "limits": options.limits(),
            "outputs": {"json_file": REPORT_JSON, "markdown_file": REPORT_MD, "markdown_sha256": _sha256(md_bytes)},
            "previous_report": previous,
        }
        json_bytes = (json.dumps(document, ensure_ascii=True, indent=2, allow_nan=False) + "\n").encode("ascii")
        _check_targets(targets, replace)  # Immediately before replacing.
        _persist(directory, json_bytes, md_bytes, phase, had_json=bool(previous["present"]))
        return document
