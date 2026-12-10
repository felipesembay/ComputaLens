"""I4a — offline technical integrity analysis of a video file (Quality Analyzer), hardened in I4a.1.

Generic core (``analyze_video``) plus a session wrapper (``analyze_session``) that derives expectations from an
immutable manifest and writes ``quality.json`` beside it. Four concepts are kept apart:

* integrity: the file is readable and decodes completely by CPU without decoder messages, with strictly
  increasing presentation timestamps (SHA-256 only identifies the content; it proves nothing about integrity);
* completeness: the presented frames cover the duration the container header declares;
* conformance: codec, resolution and duration match explicit expectations;
* reproducibility: a repeated analysis of the same content with the same tools yields the same digest.

Absence of evidence (missing metadata, tool that could not run, was killed, timed out or produced
uninterpretable output) is ``inconclusive``, never ``failed`` or ``passed``. Packets (decode/file order) and
decoded frames (presentation order) are reported separately and never equated. Missing measurements are ``null``
with a reason, never zero. Timestamp gaps and identical frames are described, never classified as dropped or
duplicated frames. No experimental criterion (CA-*) is judged here. Tools run with memory, output and core-dump
limits, a sanitized environment and no stdin; variable diagnostics live in ``execution``, outside the digest.
"""

from __future__ import annotations

import errno
import hashlib
import json
import math
import os
import platform
import re
import resource
import shutil
import stat
import subprocess
import tempfile
import time
from collections.abc import Callable
from contextlib import ExitStack
from dataclasses import asdict, dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any, NamedTuple

from . import __version__
from .errors import NeuroPilotError, ValidationError
from .json_io import read_json
from .paths import path_argument, reject_symlinks
from .session import recording_lock, utc_now
from .storage import SessionStorage, atomic_write_json

KIB, MIB, GIB = 1024, 1024**2, 1024**3
QUALITY_SCHEMA = 1
QUALITY_FILE = "quality.json"
REPORT_KIND = "neuropilot.video_quality"
STATUSES = ("passed", "failed", "inconclusive")
ERROR_SAMPLE_LIMIT = 20
DETAIL_LIMIT = 240
PREVIOUS_REPORT_LIMIT = 64 * MIB
DEFAULT_DECODE_TIMEOUT_MAX = 3600.0  # Absolute cap on decode timeout, independent of container metadata.
PACKET_ENTRIES = "packet=pts,dts,duration,size,flags"
# Formats whose duration is written in the header, so a truncated file still declares the full duration.
HEADER_DURATION_FORMATS = frozenset({"matroska", "webm", "mov", "mp4", "m4a", "3gp", "3g2", "mj2"})
TOOL_FAILURES = ("timeout", "killed", "resource_limit", "tool_error", "unparseable")
OUT_OF_MEMORY_MARKERS = ("Cannot allocate memory", "Out of memory", "failed to map segment")
LOADER_MARKERS = ("error while loading shared libraries",)
CANNOT_EXECUTE_CODES = (126, 127)  # Shell/loader conventions: not executable / not found or not loadable.
TOOL_ENV_DROP_PREFIXES = ("FFREPORT", "AV_LOG_")
SHA256_ROLE = "identificação do conteúdo analisado; não prova integridade, completude ou conformidade"
CODEC_BY_ENCODER = {"h264_nvenc": "h264"}
INTERPRETATION = (
    "Intervalos derivados dos timestamps de apresentação. 'nominal_slots_without_frame' conta posições da grade "
    "nominal sem quadro apresentado; o analisador não classifica quadros como descartados ou duplicados, pois "
    "os timestamps não identificam a causa (gravador, codificador ou conteúdo)."
)
IDENTICAL_NOTE = (
    "Quadros decodificados consecutivos com o mesmo hash MD5 de conteúdo; podem indicar cena estática ou "
    "repetição, sem evidência suficiente para classificá-los como duplicados."
)
ORDER_NOTE = (
    "Pacotes na ordem do arquivo (ordem de decodificação); a ordem de apresentação vem dos quadros decodificados. "
    "Contêineres como Matroska não armazenam DTS, por isso 'dts_missing' é informativo e não reprova a integridade."
)
TIMESTAMP_NOTE = (
    "A completude mede o intervalo coberto entre o primeiro e o último quadro apresentado frente à duração declarada "
    "no cabeçalho; 'start_seconds' do contêiner é apenas informativo."
)


class Packet(NamedTuple):
    pts: int | None
    dts: int | None
    size: int | None
    key: bool


class Frame(NamedTuple):
    pts: int
    duration: int
    digest: str


# --------------------------------------------------------------------------- parameter validation

def _is_int(value: Any) -> bool:
    return type(value) is int


def _is_real(value: Any) -> bool:
    return type(value) in (int, float) and math.isfinite(value)


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValidationError(message)


@dataclass(frozen=True)
class Expectations:
    """What the file should be; ``None`` means "no expectation" and yields an inconclusive item."""
    codec: str | None = None
    width: int | None = None
    height: int | None = None
    fps: int | None = None
    duration_seconds: float | None = None
    duration_not_applicable: str | None = None
    duration_tolerance_seconds: float = 1.0

    def __post_init__(self) -> None:
        for name in ("codec", "duration_not_applicable"):
            value = getattr(self, name)
            _require(value is None or (isinstance(value, str) and value.strip() != ""),
                     f"Expectativa {name}: texto não vazio ou null.")
        for name in ("width", "height", "fps"):
            value = getattr(self, name)
            _require(value is None or (_is_int(value) and value >= 1), f"Expectativa {name}: inteiro ≥ 1 ou null.")
        _require(self.duration_seconds is None or (_is_real(self.duration_seconds) and self.duration_seconds > 0),
                 "Expectativa duration_seconds: número finito > 0 ou null.")
        _require(_is_real(self.duration_tolerance_seconds) and self.duration_tolerance_seconds >= 0,
                 "Expectativa duration_tolerance_seconds: número finito ≥ 0.")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class QualityDeps:
    """Injectable tools and limits; callables are resolved at call time so test barriers are honored."""
    run: Callable[..., Any] | None = None
    which: Callable[[str], str | None] | None = None
    threads: int = 1  # Single-threaded decoding keeps decoder messages deterministic.
    probe_timeout: float = 120.0
    decode_timeout_base: float = 120.0
    decode_timeout_factor: float = 4.0
    decode_timeout_max: float = DEFAULT_DECODE_TIMEOUT_MAX
    chunk_bytes: int = 1 * MIB
    memory_bytes: int = 4 * GIB      # RLIMIT_AS of each tool process.
    output_bytes: int = 512 * MIB    # RLIMIT_FSIZE: caps captured stdout/stderr files of each tool process.
    stderr_bytes: int = 4 * MIB      # Diagnostics read back from stderr; the rest is flagged as truncated.

    def __post_init__(self) -> None:
        _require(_is_int(self.threads) and self.threads >= 1, "Parâmetro threads: inteiro ≥ 1.")
        _require(_is_real(self.probe_timeout) and self.probe_timeout > 0,
                 "Parâmetro probe_timeout: número finito > 0.")
        _require(_is_real(self.decode_timeout_base) and self.decode_timeout_base > 0,
                 "Parâmetro decode_timeout_base: número finito > 0.")
        _require(_is_real(self.decode_timeout_factor) and self.decode_timeout_factor >= 0,
                 "Parâmetro decode_timeout_factor: número finito ≥ 0.")
        _require(_is_real(self.decode_timeout_max) and self.decode_timeout_max > 0,
                 "Parâmetro decode_timeout_max: número finito > 0.")
        _require(self.decode_timeout_max >= self.decode_timeout_base,
                 "Parâmetro decode_timeout_max: deve ser ≥ decode_timeout_base.")
        _require(_is_int(self.chunk_bytes) and self.chunk_bytes >= 1, "Parâmetro chunk_bytes: inteiro ≥ 1.")
        _require(_is_int(self.memory_bytes) and self.memory_bytes >= 256 * MIB,
                 "Parâmetro memory_bytes: inteiro ≥ 256 MiB.")
        _require(_is_int(self.output_bytes) and self.output_bytes >= MIB, "Parâmetro output_bytes: inteiro ≥ 1 MiB.")
        _require(_is_int(self.stderr_bytes) and self.stderr_bytes >= KIB, "Parâmetro stderr_bytes: inteiro ≥ 1 KiB.")

    def runner(self) -> Callable[..., Any]:
        return self.run or limited_run

    def lookup(self, name: str) -> str | None:
        return (self.which or shutil.which)(name)

    def limits(self) -> dict[str, int]:
        return {"memory_bytes": self.memory_bytes, "output_bytes": self.output_bytes,
                "stderr_bytes": self.stderr_bytes}


# --------------------------------------------------------------------------- pure helpers

def _round(value: Fraction | float, digits: int = 6) -> float:
    return round(float(value), digits)


def percentile(values: list[Fraction], q: Fraction) -> Fraction:
    """Linear interpolation between closest ranks on sorted values (numpy's default 'linear' method)."""
    if not values:
        raise ValueError("percentil de amostra vazia")
    ordered = sorted(values)
    position = (len(ordered) - 1) * Fraction(q)
    lower = math.floor(position)
    upper = min(lower + 1, len(ordered) - 1)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def describe(values: list[Fraction]) -> dict[str, Any] | None:
    """Descriptive statistics; ``None`` for an empty sample (never zeros). Population standard deviation."""
    if not values:
        return None
    count = len(values)
    mean = sum(values, Fraction(0)) / count
    variance = sum(((value - mean) ** 2 for value in values), Fraction(0)) / count
    result: dict[str, Any] = {"n": count, "min": _round(min(values))}
    for label, q in (("p5", Fraction(5, 100)), ("p50", Fraction(1, 2)), ("p95", Fraction(95, 100)),
                     ("p99", Fraction(99, 100))):
        result[label] = _round(percentile(values, q))
    result.update(max=_round(max(values)), mean=_round(mean), stdev=_round(math.sqrt(variance)))
    return result


def _fraction(text: Any, *, positive: bool = True) -> Fraction | None:
    """Parse a finite rational from tool text; ``None`` when absent, invalid or (if ``positive``) not > 0."""
    if text is None or isinstance(text, bool):
        return None
    try:
        value = Fraction(str(text))
        if not math.isfinite(float(value)):
            return None
    except (ValueError, ZeroDivisionError, OverflowError):
        return None
    return None if positive and value <= 0 else value


def parse_framemd5(text: str) -> tuple[Fraction, list[Frame]]:
    """Parse FFmpeg framemd5 v2 output: ``stream, dts, pts, duration, size, hash`` in presentation order."""
    time_base: Fraction | None = None
    frames: list[Frame] = []
    for line in text.splitlines():
        if not line.strip():
            continue
        if line.startswith("#"):
            match = re.match(r"#tb 0: (\d+)/(\d+)\s*$", line)
            if match:
                numerator, denominator = int(match.group(1)), int(match.group(2))
                if numerator <= 0 or denominator <= 0:
                    raise ValueError("base de tempo inválida na saída do decodificador")
                time_base = Fraction(numerator, denominator)
            continue
        fields = [field.strip() for field in line.split(",")]
        if len(fields) != 6 or fields[0] != "0":
            raise ValueError("linha de quadro não interpretável")
        try:
            pts, duration = int(fields[2]), int(fields[3])
        except ValueError as exc:
            raise ValueError("timestamp de quadro não inteiro") from exc
        if time_base is None:
            raise ValueError("quadros sem base de tempo declarada")
        frames.append(Frame(pts, duration, fields[5]))
    if time_base is None:
        raise ValueError("saída do decodificador sem base de tempo")
    return time_base, frames


def parse_packets(text: str) -> list[Packet]:
    data = json.loads(text)
    items = data.get("packets") if isinstance(data, dict) else None
    if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
        raise ValueError("lista de pacotes inválida")

    def number(value: Any) -> int | None:
        try:
            return None if value is None or isinstance(value, bool) else int(value)
        except (TypeError, ValueError):
            return None

    return [Packet(number(item.get("pts")), number(item.get("dts")), number(item.get("size")),
                   "K" in str(item.get("flags", ""))) for item in items]


def _path_names(path: Path) -> list[str]:
    names = {str(path), str(path.absolute()), os.path.abspath(path)}
    try:
        names.add(str(path.resolve()))
    except (OSError, RuntimeError):
        pass
    return sorted(names, key=len, reverse=True)


def normalize_messages(stderr: bytes, path: Path, *, truncated: bool = False) -> dict[str, Any]:
    """Count tool messages; keep a sorted, de-duplicated sample without paths or volatile addresses."""
    text = stderr.decode("utf-8", errors="replace")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    names = _path_names(path)
    sample: set[str] = set()
    for line in lines:
        for name in names:
            line = line.replace("file:" + name, path.name).replace(name, path.name)
        line = re.sub(r"0x[0-9a-fA-F]+", "0x?", line)
        sample.add(line[:DETAIL_LIMIT])
    return {"count": len(lines), "sample": sorted(sample)[:ERROR_SAMPLE_LIMIT], "truncated": truncated}


def analysis_digest(analysis: dict[str, Any]) -> str:
    canonical = json.dumps(analysis, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)
    return "sha256:" + hashlib.sha256(canonical.encode("ascii")).hexdigest()


def _open_source(path: Path) -> int:
    """Open read-only without following a final symlink; errors become clear NeuroPilotError messages."""
    try:
        return os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
    except FileNotFoundError as exc:
        raise NeuroPilotError("Vídeo de origem ausente.") from exc
    except PermissionError as exc:
        raise NeuroPilotError("Vídeo de origem sem permissão de leitura.") from exc
    except OSError as exc:
        if exc.errno == errno.ELOOP:
            raise ValidationError("Vídeo de origem é link simbólico; análise recusada.") from exc
        raise NeuroPilotError(f"Vídeo de origem inacessível ({exc.strerror}).") from exc


def _hash_descriptor(descriptor: int, chunk_bytes: int) -> str:
    digest = hashlib.sha256()
    os.lseek(descriptor, 0, os.SEEK_SET)
    while chunk := os.read(descriptor, chunk_bytes):
        digest.update(chunk)
    return digest.hexdigest()


def sha256_file(path: Path, *, chunk_bytes: int = 1 * MIB) -> str:
    """SHA-256 of a regular file read through a non-following, read-only descriptor."""
    _require(_is_int(chunk_bytes) and chunk_bytes >= 1, "Parâmetro chunk_bytes: inteiro ≥ 1.")
    descriptor = _open_source(Path(path))
    try:
        if not stat.S_ISREG(os.fstat(descriptor).st_mode):
            raise NeuroPilotError("Vídeo de origem não é arquivo regular.")
        return _hash_descriptor(descriptor, chunk_bytes)
    finally:
        os.close(descriptor)


def _verdict(failures: list[str], gaps: list[str], passes: list[str], **extra: Any) -> dict[str, Any]:
    if failures:
        status, reasons = "failed", failures + gaps
    elif gaps:
        status, reasons = "inconclusive", gaps
    else:
        status, reasons = "passed", passes
    return {"status": status, "reasons": reasons, **extra}


# --------------------------------------------------------------------------- tool execution

def _tool_environment() -> dict[str, str]:
    """Inherited environment minus variables that make FFmpeg write report files or alter its logging."""
    return {key: value for key, value in os.environ.items() if not key.startswith(TOOL_ENV_DROP_PREFIXES)}


def _child_limits(memory_bytes: int, output_bytes: int) -> Callable[[], None]:
    """Runs in the child before exec: no core dumps, bounded address space and bounded written files."""
    def apply() -> None:
        for kind, value in ((resource.RLIMIT_CORE, 0), (resource.RLIMIT_AS, memory_bytes),
                            (resource.RLIMIT_FSIZE, output_bytes)):
            hard = resource.getrlimit(kind)[1]
            limit = value if hard == resource.RLIM_INFINITY else min(value, hard)
            resource.setrlimit(kind, (limit, limit))
    return apply


def limited_run(command: list[str], *, timeout: float, memory_bytes: int, output_bytes: int,
                stderr_bytes: int) -> subprocess.CompletedProcess:
    """Default runner: no shell, no stdin, sanitized environment, rlimits and output spooled to private files.

    stdout/stderr go to anonymous temporary files (never the session directory) whose size the child cannot
    grow beyond ``output_bytes`` (RLIMIT_FSIZE → SIGXFSZ). On timeout ``subprocess.run`` kills the child and the
    partial stderr is attached to the re-raised ``TimeoutExpired``.
    """
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        try:
            completed = subprocess.run(
                command, stdin=subprocess.DEVNULL, stdout=out, stderr=err, timeout=timeout, check=False,
                env=_tool_environment(), close_fds=True, preexec_fn=_child_limits(memory_bytes, output_bytes))
        except subprocess.TimeoutExpired as exc:
            err.seek(0)
            exc.stderr = err.read(stderr_bytes)
            raise
        out.seek(0)
        err.seek(0)
        stdout = b"" if completed.returncode < 0 else out.read(output_bytes)
        stderr = err.read(stderr_bytes + 1)
    result = subprocess.CompletedProcess(command, completed.returncode, stdout, stderr[:stderr_bytes])
    result.stderr_truncated = len(stderr) > stderr_bytes  # type: ignore[attr-defined]
    return result


def _as_bytes(value: Any) -> bytes:
    if value is None:
        return b""
    if isinstance(value, (bytes, bytearray)):
        return bytes(value)
    if isinstance(value, str):
        return value.encode("utf-8", errors="replace")
    raise TypeError("saída de ferramenta com tipo inesperado")


class _Outcome(NamedTuple):
    phase: str
    status: str  # ok | error | signal | resource_limit | timeout | tool_error | not_run
    returncode: int | None
    stdout: bytes
    stderr: bytes
    truncated: bool
    elapsed: float | None
    partial: bytes  # stderr captured before a timeout; diagnostics only, never part of the digest.


def _not_run(phase: str) -> _Outcome:
    return _Outcome(phase, "not_run", None, b"", b"", False, None, b"")


def _execute(deps: QualityDeps, phase: str, command: list[str], timeout: float) -> _Outcome:
    started = time.monotonic()

    def outcome(status: str, returncode: int | None = None, stdout: bytes = b"", stderr: bytes = b"",
                truncated: bool = False, partial: bytes = b"") -> _Outcome:
        return _Outcome(phase, status, returncode, stdout, stderr, truncated,
                        round(time.monotonic() - started, 3), partial)

    try:
        result = deps.runner()(command, timeout=timeout, **deps.limits())
    except subprocess.TimeoutExpired as exc:
        try:
            partial = _as_bytes(exc.stderr)
        except TypeError:
            partial = b""
        return outcome("timeout", partial=partial)
    except (OSError, ValueError, subprocess.SubprocessError):
        return outcome("tool_error")
    try:
        returncode = result.returncode
        if not _is_int(returncode):
            raise TypeError("código de saída inválido")
        stdout, stderr = _as_bytes(result.stdout), _as_bytes(result.stderr)
    except (AttributeError, TypeError):
        return outcome("tool_error")
    truncated = getattr(result, "stderr_truncated", False) is True
    if returncode < 0:
        status = "signal"
    elif returncode > 0 and any(marker.encode() in stderr for marker in OUT_OF_MEMORY_MARKERS):
        status = "resource_limit"
    elif returncode in CANNOT_EXECUTE_CODES or any(marker.encode() in stderr for marker in LOADER_MARKERS):
        status = "tool_error"  # The tool never examined the file: no verdict about it.
    else:
        status = "ok" if returncode == 0 else "error"
    return outcome(status, returncode, stdout, stderr, truncated)


def discover_tools(deps: QualityDeps) -> dict[str, str]:
    tools: dict[str, str] = {}
    for name in ("ffprobe", "ffmpeg"):
        executable = deps.lookup(name)
        if executable is None:
            raise NeuroPilotError(f"Executável {name} não encontrado; instalação automática desabilitada.")
        version = _execute(deps, "version", [executable, "-version"], 10.0)
        lines = version.stdout.decode("utf-8", errors="replace").splitlines()
        if version.status != "ok" or not lines or not lines[0].startswith(name + " version "):
            raise NeuroPilotError(f"Versão de {name} não reconhecida ou não verificável.")
        tools[name], tools[name + "_version"] = executable, lines[0].strip()
    return tools


def _source_identity(info: os.stat_result) -> tuple[int, int, int, int, int, int]:
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns, stat.S_IFMT(info.st_mode)


def _check_source(path: Path) -> None:
    reject_symlinks(path)
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError as exc:
        raise NeuroPilotError("Vídeo de origem ausente.") from exc
    except OSError as exc:
        raise NeuroPilotError(f"Vídeo de origem inacessível ({exc.strerror}).") from exc
    if not stat.S_ISREG(mode):
        raise NeuroPilotError("Vídeo de origem não é arquivo regular.")


def _check_context(context: Any) -> None:
    if context is None:
        return
    _require(isinstance(context, dict), "Contexto da análise: objeto JSON ou null.")
    try:
        json.dumps(context, allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise ValidationError("Contexto da análise: somente valores JSON finitos.") from exc


# --------------------------------------------------------------------------- analysis sections

def _container(outcome: _Outcome, path: Path, empty: bool) -> tuple[dict[str, Any], dict[str, Any] | None, int, Fraction | None]:
    """Container summary with a stable shape, first video stream, video stream count and exact duration."""
    container: dict[str, Any] = {"readable": None, "unavailable_reason": None, "messages": None,
                                 "format_name": None, "duration_seconds": None, "duration_source": None,
                                 "start_seconds": None, "stream_count": None, "video_stream_count": None}
    if empty:
        return {**container, "readable": False, "unavailable_reason": "arquivo vazio"}, None, 0, None
    container["messages"] = normalize_messages(outcome.stderr, path, truncated=outcome.truncated)
    if outcome.status == "error":  # FFprobe ran and rejected the file: evidence about the file.
        rejected = {**container, "readable": False, "unavailable_reason": "FFprobe não conseguiu ler o contêiner"}
        return rejected, None, 0, None
    if outcome.status != "ok":     # Tool could not give an answer: absence of evidence.
        return {**container, "unavailable_reason": f"FFprobe não concluiu ({outcome.status})"}, None, 0, None
    try:
        data = json.loads(outcome.stdout.decode("utf-8"))
        streams = data["streams"]
        fmt = data.get("format", {})
        if not isinstance(streams, list) or not isinstance(fmt, dict):
            raise ValueError("estrutura inesperada")
    except (ValueError, KeyError, TypeError, UnicodeError, AttributeError, RecursionError):
        return {**container, "unavailable_reason": "saída do FFprobe não interpretável"}, None, 0, None
    duration = _fraction(fmt.get("duration"), positive=False)
    duration = duration if duration is not None and duration >= 0 else None
    start = _fraction(fmt.get("start_time"), positive=False)
    format_name = fmt.get("format_name") if isinstance(fmt.get("format_name"), str) else None
    tokens = set(format_name.split(",")) if format_name else set()
    videos = [s for s in streams if isinstance(s, dict) and s.get("codec_type") == "video"]
    container.update(readable=True, format_name=format_name, stream_count=len(streams),
                     video_stream_count=len(videos),
                     duration_seconds=None if duration is None else _round(duration),
                     duration_source=None if duration is None else (
                         "header" if tokens & HEADER_DURATION_FORMATS else "estimated"),
                     start_seconds=None if start is None else _round(start))
    if duration is None:
        container["unavailable_reason"] = "contêiner não declara duração"
    stream = None
    if videos:
        first = videos[0]

        def dimension(key: str) -> int | None:
            value = first.get(key)
            return value if _is_int(value) and value > 0 else None

        def text(key: str) -> str | None:
            value = first.get(key)
            return value if isinstance(value, str) and value else None

        declared = first.get("nb_frames")
        stream = {"index": first.get("index") if _is_int(first.get("index")) else None,
                  "codec_name": text("codec_name"), "width": dimension("width"), "height": dimension("height"),
                  "pix_fmt": text("pix_fmt"), "time_base": text("time_base"), "r_frame_rate": text("r_frame_rate"),
                  "avg_frame_rate": text("avg_frame_rate"),
                  "declared_frames": int(declared) if isinstance(declared, str) and declared.isdigit() else None}
    return container, stream, len(videos), duration


def _packets(outcome: _Outcome, path: Path) -> dict[str, Any]:
    empty = {"available": False, "status": "not_run", "returncode": None, "count": None, "keyframes": None,
             "total_bytes": None, "pts_missing": None, "dts_missing": None, "pts_out_of_file_order": None,
             "order_note": ORDER_NOTE, "messages": None}
    if outcome.status == "not_run":
        return {**empty, "reason": "não executado (contêiner ou stream de vídeo indisponível)"}
    messages = normalize_messages(outcome.stderr, path, truncated=outcome.truncated)
    if outcome.status != "ok":
        return {**empty, "status": DECODE_STATUS[outcome.status], "returncode": outcome.returncode,
                "messages": messages, "reason": f"listagem de pacotes não concluída ({outcome.status})"}
    try:
        items = parse_packets(outcome.stdout.decode("utf-8"))
    except (ValueError, UnicodeError, RecursionError):
        return {**empty, "status": "unparseable", "returncode": outcome.returncode,
                "messages": messages, "reason": "saída de pacotes não interpretável"}
    known = [p.pts for p in items if p.pts is not None]
    return {"available": True, "status": "completed", "returncode": outcome.returncode, "reason": None,
            "count": len(items), "keyframes": sum(p.key for p in items),
            "total_bytes": sum(p.size or 0 for p in items) if all(p.size is not None for p in items) else None,
            "pts_missing": sum(p.pts is None for p in items), "dts_missing": sum(p.dts is None for p in items),
            "pts_out_of_file_order": sum(1 for a, b in zip(known, known[1:]) if b < a),
            "order_note": ORDER_NOTE, "messages": messages}


DECODE_STATUS = {"error": "failed", "signal": "killed", "resource_limit": "resource_limit", "timeout": "timeout",
                 "tool_error": "tool_error"}


def _decode(outcome: _Outcome, path: Path,
            threads: int) -> tuple[dict[str, Any], Fraction | None, list[Frame] | None]:
    if outcome.status == "not_run":
        return {"status": "not_run", "returncode": None, "frames": None, "messages": None,
                "time_base": None, "threads": None}, None, None
    messages = normalize_messages(outcome.stderr, path, truncated=outcome.truncated)
    section = {"status": None, "returncode": outcome.returncode, "frames": None, "messages": messages,
               "time_base": None, "threads": threads}
    if outcome.status != "ok":
        return {**section, "status": DECODE_STATUS[outcome.status]}, None, None
    try:
        time_base, frames = parse_framemd5(outcome.stdout.decode("utf-8"))
    except (ValueError, UnicodeError):
        return {**section, "status": "unparseable"}, None, None
    section.update(status="completed", frames=len(frames), time_base=f"{time_base.numerator}/{time_base.denominator}")
    return section, time_base, frames


def _presentation(time_base: Fraction | None, frames: list[Frame] | None) -> dict[str, Any]:
    if time_base is None or frames is None or not frames:
        return {"frames": None if frames is None else 0, "first_pts_seconds": None, "end_seconds": None,
                "span_seconds": None, "pts_backwards": None, "pts_repeated": None,
                "identical_consecutive_frames": None, "identical_note": IDENTICAL_NOTE,
                "timestamp_note": TIMESTAMP_NOTE}
    pairs = list(zip(frames, frames[1:]))
    first, last = frames[0], frames[-1]
    return {
        "frames": len(frames),
        "first_pts_seconds": _round(first.pts * time_base),
        "end_seconds": _round((last.pts + last.duration) * time_base),
        "span_seconds": _round((last.pts - first.pts) * time_base),
        "pts_backwards": sum(1 for a, b in pairs if b.pts < a.pts),
        "pts_repeated": sum(1 for a, b in pairs if b.pts == a.pts),
        "identical_consecutive_frames": sum(1 for a, b in pairs if a.digest == b.digest),
        "identical_note": IDENTICAL_NOTE,
        "timestamp_note": TIMESTAMP_NOTE,
    }


def _nominal_rate(expectations: Expectations, stream: dict[str, Any] | None) -> tuple[Fraction | None, str | None]:
    if expectations.fps is not None:
        return Fraction(expectations.fps), "expectativa (configuração)"
    if stream is not None:
        rate = _fraction(stream.get("r_frame_rate"))
        if rate is not None:
            return rate, "metadados do stream (r_frame_rate)"
    return None, None


def _temporal(time_base: Fraction | None, frames: list[Frame] | None, nominal: Fraction | None,
              nominal_source: str | None, container_duration: float | None) -> dict[str, Any]:
    section: dict[str, Any] = {
        "nominal_fps": None if nominal is None else _round(nominal), "nominal_fps_source": nominal_source,
        "intervals_ms": None, "histogram": None, "intervals_over_100ms": None,
        "nominal_slots_without_frame": None, "mean_presentation_rate_fps": None,
        "frames_vs_container_duration": None, "unavailable_reason": None, "interpretation": INTERPRETATION,
    }
    if time_base is None or frames is None:
        section["unavailable_reason"] = "decodificação não concluída"
        return section
    intervals = [(b.pts - a.pts) * time_base for a, b in zip(frames, frames[1:])]
    section["intervals_ms"] = describe([value * 1000 for value in intervals])
    if intervals:
        section["intervals_over_100ms"] = sum(1 for value in intervals if value > Fraction(1, 10))
        span = (frames[-1].pts - frames[0].pts) * time_base
        if span > 0:
            section["mean_presentation_rate_fps"] = _round((len(frames) - 1) / span)
    if nominal is None:
        section["unavailable_reason"] = "taxa nominal desconhecida: histograma e grade nominal indisponíveis"
        return section
    period = 1 / nominal
    if intervals:
        bins = {"lt_0_5T": 0, "0_5T_to_1_5T": 0, "1_5T_to_2_5T": 0, "ge_2_5T": 0}
        slots = 0
        for value in intervals:
            ratio = value / period
            key = ("lt_0_5T" if ratio < Fraction(1, 2) else "0_5T_to_1_5T" if ratio < Fraction(3, 2)
                   else "1_5T_to_2_5T" if ratio < Fraction(5, 2) else "ge_2_5T")
            bins[key] += 1
            if ratio >= Fraction(3, 2):
                slots += max(0, round(ratio) - 1)
        section["histogram"] = {**bins, "T_ms": _round(period * 1000)}
        section["nominal_slots_without_frame"] = slots
    if container_duration is not None:
        expected = Fraction(str(container_duration)) * nominal
        difference = len(frames) - expected
        section["frames_vs_container_duration"] = {
            "expected_at_nominal": _round(expected), "difference": _round(difference),
            "deviation_percent": None if expected == 0 else _round(difference / expected * 100)}
    return section


def _integrity(empty: bool, container: dict[str, Any], video_streams: int, packets: dict[str, Any],
               decode: dict[str, Any], presentation: dict[str, Any]) -> dict[str, Any]:
    failures: list[str] = []
    gaps: list[str] = []
    if empty:
        return _verdict(["arquivo vazio"], [], [])
    if container["readable"] is None:
        gaps.append(container["unavailable_reason"] or "contêiner não verificado")
    elif container["readable"] is False:
        failures.append(container["unavailable_reason"] or "contêiner ilegível")
    else:
        if container["messages"]["count"]:
            failures.append(f"FFprobe relatou {container['messages']['count']} mensagem(ns) ao ler o contêiner")
        if video_streams == 0:
            failures.append("nenhum stream de vídeo")
    packet_status = packets["status"]
    if packet_status == "failed":
        failures.append(f"FFprobe rejeitou o stream ao listar pacotes (código {packets['returncode']})")
    elif packet_status in TOOL_FAILURES:
        gaps.append(f"listagem de pacotes sem resultado conclusivo ({packet_status})")
    if packet_status in ("completed", "failed") and packets["messages"] and packets["messages"]["count"]:
        failures.append(f"FFprobe relatou {packets['messages']['count']} mensagem(ns) ao listar pacotes")
    status = decode["status"]
    if status == "failed":
        failures.append(f"decodificação por CPU rejeitou o arquivo (código {decode['returncode']})")
    elif status in TOOL_FAILURES:
        gaps.append(f"decodificação sem resultado conclusivo ({status})")
    elif status == "not_run" and not failures and not gaps:
        gaps.append("decodificação não executada")
    # Decoder messages are file evidence only when the decoder ran to its own end (completed or rejected).
    if status in ("completed", "failed") and decode["messages"]["count"]:
        failures.append(f"decodificador relatou {decode['messages']['count']} mensagem(ns) de erro")
    if status == "completed":
        if decode["frames"] == 0:
            failures.append("nenhum quadro decodificado")
        elif presentation["pts_backwards"] or presentation["pts_repeated"]:
            failures.append(f"ordem de apresentação inválida: {presentation['pts_backwards']} retrocesso(s), "
                            f"{presentation['pts_repeated']} repetição(ões) de PTS")
    return _verdict(failures, gaps, [
        "contêiner legível com stream de vídeo, sem mensagens do FFprobe",
        f"decodificação completa por CPU de {decode['frames']} quadro(s) sem mensagens de erro",
        "timestamps de apresentação estritamente crescentes",
    ])


def _completeness(empty: bool, container: dict[str, Any], packets: dict[str, Any], decode: dict[str, Any],
                  presentation: dict[str, Any], nominal: Fraction | None, *,
                  declared_duration: Fraction | None = None, time_base: Fraction | None = None,
                  frames: list[Frame] | None = None) -> dict[str, Any]:
    tolerance = Fraction(2) / nominal if nominal is not None else Fraction(1, 10)
    notes: list[str] = []
    extra: dict[str, Any] = {"tolerance_seconds": _round(tolerance), "notes": notes}
    if empty:
        return _verdict(["arquivo vazio não contém quadros"], [], [], **extra)
    if decode["status"] != "completed":
        return _verdict([], ["decodificação não concluída; cobertura não verificável"], [], **extra)
    if not decode["frames"]:
        return _verdict(["nenhum quadro apresentado"], [], [], **extra)
    if packets["available"] and packets["count"] != decode["frames"]:
        notes.append(f"{packets['count']} pacotes e {decode['frames']} quadros decodificados: pacotes e quadros "
                     "não são equivalentes; diferença apenas informativa")
    if container["duration_seconds"] is None:
        return _verdict([], ["duração do contêiner ausente; cobertura não verificável"], [], **extra)
    if container["duration_source"] != "header":
        return _verdict([], ["duração estimada pelo FFprobe (formato sem duração no cabeçalho); truncamento não "
                             "verificável por comparação de duração"], [], **extra)
    declared = declared_duration if declared_duration is not None else Fraction(str(container["duration_seconds"]))
    if time_base is not None and frames:
        first_pts = frames[0].pts * time_base
        end = (frames[-1].pts + frames[-1].duration) * time_base
    else:
        first_pts = Fraction(str(presentation["first_pts_seconds"]))
        end = Fraction(str(presentation["end_seconds"]))
    covered = end - first_pts
    shortfall = declared - covered
    extra["shortfall_seconds"] = _round(shortfall)
    if abs(first_pts) > tolerance:
        notes.append(f"primeiro PTS apresentado em {_round(first_pts)} s (não inicia em zero); cobertura medida "
                     "entre o primeiro e o último quadro apresentado")
    if shortfall > tolerance:
        if first_pts > tolerance:
            return _verdict([f"quadros apresentados cobrem {_round(covered)} s (início em {_round(first_pts)} s), "
                             f"{_round(shortfall)} s abaixo da duração declarada ({_round(declared)} s)"],
                            [], [], **extra)
        return _verdict([f"apresentação termina {_round(shortfall)} s antes da duração declarada "
                         f"({_round(declared)} s)"], [], [], **extra)
    if -shortfall > tolerance:
        return _verdict([], [f"apresentação excede a duração declarada em {_round(-shortfall)} s; contêiner e "
                             "stream inconsistentes"], [], **extra)
    return _verdict([], [], ["quadros apresentados cobrem a duração declarada no cabeçalho do contêiner"], **extra)


def _conformance(expectations: Expectations, container: dict[str, Any],
                 stream: dict[str, Any] | None) -> dict[str, Any]:
    items: dict[str, dict[str, Any]] = {}

    def item(name: str, expected: Any, observed: Any, ok: bool | None, reason: str, **extra: Any) -> None:
        status = "inconclusive" if ok is None else ("passed" if ok else "failed")
        items[name] = {"status": status, "expected": expected, "observed": observed, "reason": reason, **extra}

    observed_codec = None if stream is None else stream["codec_name"]
    if expectations.codec is None:
        item("codec", None, observed_codec, None, "sem expectativa de codec")
    elif observed_codec is None:
        item("codec", expectations.codec, None, None, "codec indisponível nos metadados")
    else:
        item("codec", expectations.codec, observed_codec, observed_codec == expectations.codec, "comparação exata")
    expected_size = (None if expectations.width is None or expectations.height is None
                     else [expectations.width, expectations.height])
    observed_size = (None if stream is None or stream["width"] is None or stream["height"] is None
                     else [stream["width"], stream["height"]])
    if expected_size is None:
        item("resolution", None, observed_size, None, "sem expectativa de resolução")
    elif observed_size is None:
        item("resolution", expected_size, None, None, "resolução indisponível ou incompleta nos metadados")
    else:
        item("resolution", expected_size, observed_size, observed_size == expected_size, "comparação exata")
    tolerance = expectations.duration_tolerance_seconds
    declared = container["duration_seconds"]
    if expectations.duration_not_applicable is not None:
        item("duration", expectations.duration_seconds, declared, None,
             f"não aplicável: {expectations.duration_not_applicable}", tolerance_seconds=tolerance)
    elif expectations.duration_seconds is None:
        item("duration", None, declared, None, "sem expectativa de duração", tolerance_seconds=tolerance)
    elif declared is None:
        item("duration", expectations.duration_seconds, None, None, "duração do contêiner ausente",
             tolerance_seconds=tolerance)
    else:
        difference = abs(Fraction(str(declared)) - Fraction(str(expectations.duration_seconds)))
        item("duration", expectations.duration_seconds, declared, difference <= Fraction(str(tolerance)),
             f"|declarada − esperada| = {_round(difference)} s", tolerance_seconds=tolerance)
    statuses = {entry["status"] for entry in items.values()}
    status = "failed" if "failed" in statuses else "inconclusive" if "inconclusive" in statuses else "passed"
    reasons = [f"{name}: {entry['status']} ({entry['reason']})" for name, entry in items.items()]
    return {"status": status, "reasons": reasons, "items": items}


def _phase_record(outcome: _Outcome, path: Path) -> dict[str, Any]:
    return {"phase": outcome.phase, "status": outcome.status, "returncode": outcome.returncode,
            "elapsed_seconds": outcome.elapsed, "stderr_truncated": outcome.truncated,
            "partial_messages": normalize_messages(outcome.partial, path) if outcome.partial else None}


def tool_failures(analysis: dict[str, Any]) -> list[str]:
    """Phases whose missing evidence comes from the tools, not from the file."""
    failures = []
    container = analysis["container"]
    if container["readable"] is None:
        failures.append(f"metadados: {container['unavailable_reason']}")
    if analysis["packets"].get("status") in TOOL_FAILURES:
        failures.append(f"pacotes: {analysis['packets']['status']}")
    if analysis["decode"]["status"] in TOOL_FAILURES:
        failures.append(f"decodificação: {analysis['decode']['status']}")
    return failures


# --------------------------------------------------------------------------- public API

def analyze_video(path: str | Path, expectations: Expectations = Expectations(), *,
                  deps: QualityDeps = QualityDeps(), context: dict[str, Any] | None = None) -> dict[str, Any]:
    """Analyze one file without modifying it; raise if the source changes while it is analyzed."""
    path = path_argument(path)
    _require(isinstance(expectations, Expectations), "Expectativas: instância de Expectations.")
    _require(isinstance(deps, QualityDeps), "Dependências: instância de QualityDeps.")
    _check_context(context)
    _check_source(path)
    tools = discover_tools(deps)
    started_at, started = utc_now(), time.monotonic()
    descriptor = _open_source(path)
    try:
        opened = os.fstat(descriptor)
        if not stat.S_ISREG(opened.st_mode):
            raise NeuroPilotError("Vídeo de origem não é arquivo regular.")
        before = _source_identity(opened)
        sha256 = _hash_descriptor(descriptor, deps.chunk_bytes)
        size = opened.st_size
        source = str(path.absolute())
        metadata, packets_run, decode_run = _not_run("metadata"), _not_run("packets"), _not_run("decode")
        decode_timeout = None
        if size > 0:
            metadata = _execute(deps, "metadata", [
                tools["ffprobe"], "-v", "error", "-protocol_whitelist", "file", "-show_format", "-show_streams",
                "-of", "json", source], deps.probe_timeout)
        container, stream, video_streams, exact_duration = _container(metadata, path, size == 0)
        if container["readable"] and video_streams:
            packets_run = _execute(deps, "packets", [
                tools["ffprobe"], "-v", "error", "-protocol_whitelist", "file", "-select_streams", "v:0",
                "-show_entries", PACKET_ENTRIES, "-of", "json", source], deps.probe_timeout)
            declared = container["duration_seconds"] or 0.0
            decode_timeout = min(deps.decode_timeout_base + deps.decode_timeout_factor * declared,
                                 deps.decode_timeout_max)
            decode_run = _execute(deps, "decode", [
                tools["ffmpeg"], "-nostdin", "-hide_banner", "-v", "error", "-protocol_whitelist", "file",
                "-threads", str(deps.threads), "-i", source, "-map", "0:v:0", "-fps_mode", "passthrough",
                "-enc_time_base:v", "demux", "-f", "framemd5", "-"], decode_timeout)
        try:
            current = path.lstat()  # Not following links: a swap to a symlink is a change of source.
        except OSError:
            current = None
        changed = current is None or _source_identity(current) != before
        if changed or _source_identity(os.fstat(descriptor)) != before:
            raise NeuroPilotError("Vídeo de origem alterado durante a análise; nenhum relatório gravado.")
    finally:
        os.close(descriptor)
    packets = _packets(packets_run, path)
    decode, time_base, frames = _decode(decode_run, path, deps.threads)
    presentation = _presentation(time_base, frames)
    nominal, nominal_source = _nominal_rate(expectations, stream)
    temporal = _temporal(time_base, frames, nominal, nominal_source, container["duration_seconds"])
    analysis = {
        "source": {"name": path.name, "size_bytes": size, "sha256": sha256, "sha256_role": SHA256_ROLE},
        "expectations": expectations.to_dict(),
        "context": context,
        "tools": {"ffmpeg": tools["ffmpeg_version"], "ffprobe": tools["ffprobe_version"],
                  "decode": f"CPU (FFmpeg framemd5), -threads {deps.threads}, base de tempo do demuxer"},
        "container": container,
        "video_stream": stream,
        "packets": packets,
        "decode": decode,
        "presentation": presentation,
        "temporal": temporal,
        "checks": {
            "integrity": _integrity(size == 0, container, video_streams, packets, decode, presentation),
            "completeness": _completeness(size == 0, container, packets, decode, presentation, nominal,
                                          declared_duration=exact_duration, time_base=time_base, frames=frames),
            "conformance": _conformance(expectations, container, stream),
        },
    }
    report = {"schema_version": QUALITY_SCHEMA, "kind": REPORT_KIND, "analysis": analysis,
              "analysis_digest": analysis_digest(analysis), "reproducibility": None,
              "execution": {"analyzer_version": __version__, "python": platform.python_version(),
                            "started_at": started_at, "finished_at": utc_now(),
                            "elapsed_seconds": round(time.monotonic() - started, 3),
                            "limits": {"probe_timeout_seconds": deps.probe_timeout,
                                       "decode_timeout_seconds": decode_timeout,
                                       "decode_timeout_max_seconds": deps.decode_timeout_max, **deps.limits()},
                            "phases": [_phase_record(outcome, path)
                                       for outcome in (metadata, packets_run, decode_run)]}}
    report["reproducibility"] = compare_previous(report, None)
    return report


def _well_formed(previous: Any) -> bool:
    return (isinstance(previous, dict) and previous.get("schema_version") == QUALITY_SCHEMA
            and previous.get("kind") == REPORT_KIND and isinstance(previous.get("analysis"), dict)
            and isinstance(previous.get("analysis_digest"), str))


def _valid_previous(previous: Any) -> bool:
    """A well-formed earlier report whose analysis still matches its own digest."""
    if not _well_formed(previous):
        return False
    try:
        return analysis_digest(previous["analysis"]) == previous["analysis_digest"]
    except (TypeError, ValueError):
        return False


def compare_previous(report: dict[str, Any], previous: Any) -> dict[str, Any]:
    """Compare deterministic results with an earlier report of the same file (never trusts it blindly)."""
    def result(status: str, reason: str, **extra: Any) -> dict[str, Any]:
        return {"status": status, "reason": reason, "previous_digest": None, "source_changed": None, **extra}

    if previous is None:
        return result("inconclusive", "sem análise anterior para comparar")
    if not _well_formed(previous):
        return result("inconclusive", "análise anterior ilegível ou de esquema desconhecido")
    if not _valid_previous(previous):
        return result("inconclusive", "análise anterior inconsistente com o próprio digest")
    try:
        old_source, old_tools = previous["analysis"]["source"]["sha256"], previous["analysis"]["tools"]
    except (KeyError, TypeError):
        return result("inconclusive", "análise anterior incompleta")
    digest = previous["analysis_digest"]
    current = report["analysis"]
    if old_source != current["source"]["sha256"]:
        return result("inconclusive", "conteúdo de origem difere da análise anterior",
                      previous_digest=digest, source_changed=True)
    if old_tools != current["tools"]:
        return result("inconclusive", "ferramentas de análise diferentes da análise anterior",
                      previous_digest=digest, source_changed=False)
    if previous["analysis"].get("expectations") != current["expectations"]:
        return result("inconclusive", "expectativas diferem da análise anterior",
                      previous_digest=digest, source_changed=False)
    if previous["analysis"].get("context") != current["context"]:
        return result("inconclusive", "contexto difere da análise anterior",
                      previous_digest=digest, source_changed=False)
    if digest == report["analysis_digest"]:
        return result("passed", "análise repetida da mesma origem produziu resultado idêntico",
                      previous_digest=digest, source_changed=False)
    return result("failed", "mesma origem e ferramentas produziram resultado diferente",
                  previous_digest=digest, source_changed=False)


def expectations_from_manifest(manifest: dict[str, Any]) -> Expectations:
    configuration = manifest["configuration"]
    video, region = configuration["video"], configuration["global_region"]
    recording = manifest.get("recording") or {}
    not_applicable = None
    if manifest["state"] != "completed":
        not_applicable = f"sessão em estado {manifest['state']}"
    elif recording.get("stop_reason") != "duration":
        not_applicable = f"parada antecipada ({recording.get('stop_reason')})"
    return Expectations(codec=CODEC_BY_ENCODER.get(video["encoder"]), width=region["width"],
                        height=region["height"], fps=video["fps"], duration_seconds=float(video["duration_seconds"]),
                        duration_not_applicable=not_applicable)


def _previous_report(target: Path) -> Any:
    """Read an earlier report with a size cap; anything unusable is returned as the marker ``"unreadable"``."""
    try:
        if target.lstat().st_size > PREVIOUS_REPORT_LIMIT:
            return "unreadable"
        return read_json(target)
    except (NeuroPilotError, OSError):
        return "unreadable"


def analyze_session(root: str | Path, session_id: str, *, replace: bool = False,
                    deps: QualityDeps = QualityDeps()) -> dict[str, Any]:
    """Analyze a recorded session's video and write ``quality.json`` atomically; the manifest is only read."""
    storage = SessionStorage(root)
    manifest = storage.read(session_id)
    if manifest["schema_version"] == 1 or "recording" not in manifest:
        raise NeuroPilotError("Sessão administrativa sem gravação; nada a analisar.")
    if manifest["state"] in ("created", "recording", "stopping"):
        raise NeuroPilotError(f"Sessão em estado {manifest['state']}; a análise exige gravação encerrada.")
    video_name = manifest["artifacts"].get("video")
    if video_name is None:
        raise NeuroPilotError("Sessão sem artefato de vídeo; nada a analisar.")
    directory = storage.root / session_id
    target = directory / QUALITY_FILE
    reject_symlinks(target)
    if target.exists() and not replace:
        raise NeuroPilotError(f"O arquivo {QUALITY_FILE} já existe; use --replace para refazer a análise.")
    with ExitStack() as stack:
        try:
            stack.enter_context(recording_lock(storage.root))  # The recorder's lock: never analyze while recording.
        except NeuroPilotError as exc:
            if not isinstance(exc.__cause__, BlockingIOError):
                raise  # Security and path errors (e.g. symlinked lock) are never reported as concurrency.
            raise NeuroPilotError("Raiz de sessões ocupada por gravação ou outra análise; "
                                  "análise não iniciada.") from exc
        reject_symlinks(target)
        if target.exists() and not replace:  # Re-checked under the lock: a concurrent analysis may have written it.
            raise NeuroPilotError(f"O arquivo {QUALITY_FILE} já existe; use --replace para refazer a análise.")
        if target.exists() and not target.is_file():
            raise NeuroPilotError(f"O arquivo {QUALITY_FILE} existente não é arquivo regular.")
        previous = _previous_report(target) if target.exists() else None
        context = {"session_id": session_id, "manifest_schema_version": manifest["schema_version"],
                   "state": manifest["state"], "stop_reason": manifest["recording"].get("stop_reason"),
                   "video_artifact": video_name}
        report = analyze_video(directory / video_name, expectations_from_manifest(manifest), deps=deps,
                               context=context)
        if previous is not None:
            report["reproducibility"] = compare_previous(report, previous)
            failures = tool_failures(report["analysis"])
            if failures and _valid_previous(previous):
                raise NeuroPilotError("Reanálise sem evidência completa por falha de ferramenta ("
                                      + "; ".join(failures) + "); relatório anterior válido preservado.")
        reject_symlinks(target)
        if target.exists() and not target.is_file():
            raise NeuroPilotError(f"O arquivo {QUALITY_FILE} existente não é arquivo regular.")
        atomic_write_json(target, report, prefix=".quality-")
        return report
