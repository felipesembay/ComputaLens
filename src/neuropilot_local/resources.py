"""Local resource telemetry and storage guard for manual recordings.

Samples CPU/RAM (psutil), GPU (nvidia-smi) and disk while FFmpeg records. Telemetry is
best effort: a failed collector yields explicit ``null`` values with a reason, never zeros,
and never fails the recording. The storage guard is protective: low space or a persistently
unavailable measurement requests a graceful FFmpeg stop. Nothing here reads input devices,
emits commands or talks to a network.
"""

import importlib
import json
import math
import os
import re
import shutil
import subprocess
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .errors import NeuroPilotError

RESOURCES_SCHEMA = 1
RESOURCES_FILE = "resources.jsonl"
MIB = 1024 * 1024
DETAIL_LIMIT = 240
GPU_FIELDS = ("index", "utilization.gpu", "memory.used", "memory.total", "temperature.gpu",
              "utilization.encoder", "encoder.stats.sessionCount", "encoder.stats.averageFps")
GPU_METRICS = {  # nvidia-smi field -> (metric suffix, conversion)
    "utilization.gpu": ("util_percent", "float"),
    "memory.used": ("mem_used_bytes", "mib"),
    "memory.total": ("mem_total_bytes", "mib"),
    "temperature.gpu": ("temp_c", "float"),
    "utilization.encoder": ("encoder.util_percent", "float"),
    "encoder.stats.sessionCount": ("encoder.sessions", "int"),
    "encoder.stats.averageFps": ("encoder.average_fps", "float"),
}
UNITS = {
    "cpu.global.percent_total": "% da capacidade total da máquina (todas as CPUs lógicas)",
    "cpu.tree.percent_one_cpu": "% de uma CPU lógica; pode passar de 100",
    "cpu.tree.percent_total": "% da capacidade total da máquina",
    "cpu.ffmpeg.percent_one_cpu": "% de uma CPU lógica; pode passar de 100",
    "cpu.ffmpeg.percent_total": "% da capacidade total da máquina",
    "mem.global.total_bytes": "bytes", "mem.global.available_bytes": "bytes",
    "mem.global.used_percent": "% de (total - disponível) / total, conforme psutil",
    "mem.tree.rss_bytes": "bytes; soma de RSS, memória compartilhada pode ser contada mais de uma vez",
    "mem.ffmpeg.rss_bytes": "bytes",
    "gpu<N>.util_percent": "%", "gpu<N>.mem_used_bytes": "bytes (MiB × 1048576)",
    "gpu<N>.mem_total_bytes": "bytes (MiB × 1048576)", "gpu<N>.temp_c": "°C",
    "gpu<N>.encoder.util_percent": "%", "gpu<N>.encoder.sessions": "sessões",
    "gpu<N>.encoder.average_fps": "FPS informado pelo driver",
    "disk.free_bytes": "bytes disponíveis ao usuário no volume da sessão", "disk.total_bytes": "bytes",
    "video.size_bytes": "bytes",
}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _detail(exc: BaseException | str) -> str:
    text = exc if isinstance(exc, str) else f"{type(exc).__name__}: {exc}"
    return text[:DETAIL_LIMIT]


def _error(source: str, code: str, detail: BaseException | str) -> dict[str, str]:
    return {"source": source, "code": code, "detail": _detail(detail)}


@dataclass(frozen=True)
class MonitoringDeps:
    """Injectable collectors; ``None`` resolves the real module/function at call time."""
    psutil_module: Any = None
    disk_usage: Callable[[Any], Any] | None = None
    gpu_popen: Callable[..., Any] | None = None
    gpu_run: Callable[..., Any] | None = None
    which: Callable[[str], str | None] | None = None
    clock: Callable[[], float] = time.monotonic
    guard_poll_seconds: float = 0.5
    guard_grace_seconds: float = 5.0
    gpu_help_timeout: float = 5.0
    gpu_enabled: bool = True

    def usage(self, path: Path) -> Any:
        return (self.disk_usage or shutil.disk_usage)(path)

    def psutil(self) -> Any:
        return self.psutil_module if self.psutil_module is not None else importlib.import_module("psutil")


def check_free_space(root: Path, min_free_bytes: int, deps: MonitoringDeps) -> int:
    """CA-05 preflight: refuse before any session exists when space is short or unmeasurable."""
    try:
        free = int(deps.usage(root).free)
    except (OSError, AttributeError, TypeError, ValueError) as exc:
        raise NeuroPilotError(
            "Não foi possível medir o espaço livre da raiz de sessões; proteção de armazenamento "
            "indisponível, gravação recusada sem criar sessão.") from exc
    if free < min_free_bytes:
        raise NeuroPilotError(
            f"Espaço livre insuficiente: {free} bytes < min_free_bytes {min_free_bytes}; nenhuma sessão criada.")
    return free


# --------------------------------------------------------------------------- GPU (nvidia-smi)

@dataclass
class GpuPlan:
    executable: str | None
    fields: list[str] = field(default_factory=list)
    unsupported: list[str] = field(default_factory=list)
    unavailable_reason: str | None = None
    detail: str | None = None


def prepare_gpu(deps: MonitoringDeps) -> GpuPlan:
    """Ask nvidia-smi which query fields exist; unknown fields would make the whole query fail."""
    if not deps.gpu_enabled:
        return GpuPlan(None, unavailable_reason="disabled")
    executable = (deps.which or shutil.which)("nvidia-smi")
    if executable is None:
        return GpuPlan(None, unavailable_reason="not_found", detail="nvidia-smi não encontrado")
    run = deps.gpu_run or subprocess.run
    try:
        result = run([executable, "--help-query-gpu"], capture_output=True, text=True,
                     timeout=deps.gpu_help_timeout, check=True)
        listed = set(re.findall(r'^"([A-Za-z0-9_.]+)"', result.stdout, re.MULTILINE))
    except subprocess.TimeoutExpired as exc:
        return GpuPlan(None, unavailable_reason="timeout", detail=_detail(exc))
    except (OSError, subprocess.SubprocessError, UnicodeError, TypeError, AttributeError) as exc:
        return GpuPlan(None, unavailable_reason="error", detail=_detail(exc))
    if "index" not in listed:
        return GpuPlan(None, unavailable_reason="not_supported", detail="campo index ausente em --help-query-gpu")
    return GpuPlan(executable, [name for name in GPU_FIELDS if name in listed],
                   [name for name in GPU_FIELDS if name not in listed])


def _convert(raw: str, kind: str) -> tuple[Any, str | None]:
    text = raw.strip()
    if text in ("[N/A]", "N/A"):
        return None, "n/a"
    if text in ("[Not Supported]", "Not Supported"):
        return None, "not_supported"
    try:
        number = float(text)
    except ValueError:
        return None, "parse_error"
    if not math.isfinite(number) or number < 0:
        return None, "parse_error"
    if kind == "mib":
        return int(round(number * MIB)), None
    if kind == "int":
        return int(number), None
    return number, None


class GpuStream:
    """One long-lived ``nvidia-smi -lms`` child; the newest line per GPU is sampled."""

    def __init__(self, plan: GpuPlan, interval: float, deps: MonitoringDeps) -> None:
        self.plan, self.interval, self.deps = plan, interval, deps
        self.stale_after = 2 * interval + 1.0
        self.process: Any = None
        self._reader: threading.Thread | None = None
        self._lock = threading.Lock()
        self._latest: dict[int, tuple[float, dict[str, str]]] = {}
        self.parse_errors = 0
        self.last_parse_error: str | None = None
        self.start_error: str | None = None
        self.stop_error: str | None = None

    def command(self) -> list[str]:
        assert self.plan.executable is not None
        period = max(100, int(round(self.interval * 1000)))
        return [self.plan.executable, f"--query-gpu={','.join(self.plan.fields)}",
                "--format=csv,noheader,nounits", "-lms", str(period)]

    def start(self) -> None:
        if self.plan.executable is None:
            return
        popen = self.deps.gpu_popen or subprocess.Popen
        try:
            self.process = popen(self.command(), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, text=True, bufsize=1, start_new_session=True)
            self._reader = threading.Thread(target=self._read, name="nvidia-smi-reader", daemon=True)
            self._reader.start()
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
            self.start_error = _detail(exc)

    def _read(self) -> None:
        try:
            for line in self.process.stdout:
                self.ingest(line)
        except (OSError, ValueError, UnicodeError):
            pass  # Pipe closed during shutdown; staleness is reported by sample().

    def ingest(self, line: str) -> None:
        parts = [part.strip() for part in line.strip().split(",")]
        if len(parts) != len(self.plan.fields):
            with self._lock:
                self.parse_errors += 1
                self.last_parse_error = _detail(line.strip() or "linha vazia")
            return
        values = dict(zip(self.plan.fields, parts))
        try:
            index = int(values["index"])
        except ValueError:
            with self._lock:
                self.parse_errors += 1
                self.last_parse_error = _detail(line.strip())
            return
        with self._lock:
            self._latest[index] = (self.deps.clock(), values)

    def _whole_reason(self) -> str:
        if self.plan.executable is None:
            return self.plan.unavailable_reason or "error"
        if self.start_error is not None:
            return "error"
        if self.process is not None and self.process.poll() is not None:
            return "source_exited"
        return "warming_up"

    def sample(self, metrics: dict[str, Any], unavailable: dict[str, str], errors: list[dict[str, str]]) -> None:
        now = self.deps.clock()
        with self._lock:
            latest = dict(self._latest)
            parse_errors, self.parse_errors = self.parse_errors, 0
            last_parse_error = self.last_parse_error
        if parse_errors:
            errors.append(_error("nvidia-smi", "parse_error", f"{parse_errors} linha(s): {last_parse_error}"))
        if not latest:
            unavailable["gpu"] = self._whole_reason()
            return
        exited = self.process is not None and self.process.poll() is not None
        for index, (received, values) in sorted(latest.items()):
            stale = now - received > self.stale_after
            for name, (suffix, kind) in GPU_METRICS.items():
                key = f"gpu{index}.{suffix}"
                if name in self.plan.unsupported:
                    metrics[key], unavailable[key] = None, "not_supported"
                elif name not in values:
                    metrics[key], unavailable[key] = None, "not_queried"
                elif stale:
                    metrics[key], unavailable[key] = None, "source_exited" if exited else "stale"
                else:
                    metrics[key], reason = _convert(values[name], kind)
                    if reason is not None:
                        unavailable[key] = reason

    def stop(self) -> None:
        """Bounded: SIGTERM, then SIGKILL; never waits more than ~3 s for the child."""
        if self.process is None:
            return
        try:
            if self.process.poll() is None:
                self.process.terminate()
                try:
                    self.process.wait(timeout=2.0)
                except subprocess.TimeoutExpired:
                    self.process.kill()
                    try:
                        self.process.wait(timeout=1.0)
                    except subprocess.TimeoutExpired:
                        self.stop_error = "nvidia-smi não confirmou encerramento após SIGKILL"
        except (OSError, ProcessLookupError) as exc:
            self.stop_error = _detail(exc)
        if self._reader is not None and self._reader.ident is not None:
            self._reader.join(timeout=1.0)
        try:
            if self.process.stdout is not None:
                self.process.stdout.close()
        except OSError:
            pass


# --------------------------------------------------------------------------- CPU / RAM (psutil)

class HostCollector:
    """Global CPU/RAM plus the ComputaLens process tree (this process, FFmpeg, nvidia-smi)."""

    def __init__(self, psutil_module: Any, root_pid: int, ffmpeg_pid: int) -> None:
        self.ps, self.root_pid, self.ffmpeg_pid = psutil_module, root_pid, ffmpeg_pid
        self.logical_cpus = psutil_module.cpu_count(logical=True)
        self._known: dict[int, Any] = {}
        psutil_module.cpu_percent(interval=None)  # First call only establishes the baseline.
        self.root = psutil_module.Process(root_pid)
        try:  # Baseline per process so the first sample is already meaningful.
            for proc in [self.root, *self.root.children(recursive=True)]:
                self._known[proc.pid] = proc
                proc.cpu_percent(interval=None)
        except Exception:  # noqa: BLE001 - a missing baseline only yields warming_up later.
            pass

    def sample(self, metrics: dict[str, Any], unavailable: dict[str, str], errors: list[dict[str, str]]) -> None:
        ps = self.ps
        try:
            metrics["cpu.global.percent_total"] = float(ps.cpu_percent(interval=None))
        except Exception as exc:  # noqa: BLE001 - collector failures become explicit unavailability.
            metrics["cpu.global.percent_total"], unavailable["cpu.global.percent_total"] = None, "error"
            errors.append(_error("psutil", "cpu_global", exc))
        try:
            memory = ps.virtual_memory()
            metrics.update({"mem.global.total_bytes": int(memory.total),
                            "mem.global.available_bytes": int(memory.available),
                            "mem.global.used_percent": float(memory.percent)})
        except Exception as exc:  # noqa: BLE001
            for key in ("mem.global.total_bytes", "mem.global.available_bytes", "mem.global.used_percent"):
                metrics[key], unavailable[key] = None, "error"
            errors.append(_error("psutil", "memory_global", exc))
        self._tree(metrics, unavailable, errors)

    def _tree(self, metrics: dict[str, Any], unavailable: dict[str, str], errors: list[dict[str, str]]) -> None:
        tree_keys = ("cpu.tree.percent_one_cpu", "cpu.tree.percent_total", "mem.tree.rss_bytes")
        ffmpeg_keys = ("cpu.ffmpeg.percent_one_cpu", "cpu.ffmpeg.percent_total", "mem.ffmpeg.rss_bytes")
        try:
            members = [self.root, *self.root.children(recursive=True)]
        except Exception as exc:  # noqa: BLE001
            for key in tree_keys + ffmpeg_keys:
                metrics[key], unavailable[key] = None, "error"
            errors.append(_error("psutil", "process_tree", exc))
            return
        cpu: dict[int, float | None] = {}
        rss: dict[int, int] = {}
        gone = False
        denied = False
        ffmpeg_denied = False
        for proc in members:
            pid = proc.pid
            cached = self._known.get(pid)
            try:
                if cached is None:
                    self._known[pid] = proc
                    proc.cpu_percent(interval=None)  # Baseline: no meaningful value yet.
                    cpu[pid] = None
                else:
                    cpu[pid] = float(cached.cpu_percent(interval=None))
                rss[pid] = int((cached or proc).memory_info().rss)
            except (self.ps.NoSuchProcess, self.ps.ZombieProcess):
                gone = True
            except self.ps.AccessDenied as exc:
                denied = True
                if pid == self.ffmpeg_pid:
                    ffmpeg_denied = True
                errors.append(_error("psutil", "access_denied", exc))
        for pid in set(self._known) - {proc.pid for proc in members}:
            del self._known[pid]
        ffmpeg_pids: set[int] = set()
        if self.ffmpeg_pid in rss:
            ffmpeg_pids = {self.ffmpeg_pid} | {pid for pid in rss if self._descends_from_ffmpeg(pid)}
        tree_reason = "access_denied" if denied else ("process_gone" if gone else None)
        self._fill(metrics, unavailable, tree_keys, cpu, rss, set(rss), tree_reason)
        if not ffmpeg_pids:
            ffmpeg_reason = "access_denied" if ffmpeg_denied else "process_gone"
            for key in ffmpeg_keys:
                metrics[key], unavailable[key] = None, ffmpeg_reason
        else:
            self._fill(metrics, unavailable, ffmpeg_keys, cpu, rss, ffmpeg_pids, None)

    def _descends_from_ffmpeg(self, pid: int) -> bool:
        proc = self._known.get(pid)
        try:
            return proc is not None and any(parent.pid == self.ffmpeg_pid for parent in proc.parents())
        except Exception:  # noqa: BLE001 - absent ancestry simply excludes the pid.
            return False

    def _fill(self, metrics: dict[str, Any], unavailable: dict[str, str], keys: tuple[str, str, str],
              cpu: dict[int, float | None], rss: dict[int, int], pids: set[int], forced_reason: str | None) -> None:
        one_cpu, total, memory = keys
        if forced_reason is not None or not pids:
            for key in keys:
                metrics[key], unavailable[key] = None, forced_reason or "process_gone"
            return
        metrics[memory] = sum(rss[pid] for pid in pids)
        values = [cpu.get(pid) for pid in pids]
        if any(value is None for value in values):
            metrics[one_cpu], unavailable[one_cpu] = None, "warming_up"
            metrics[total], unavailable[total] = None, "warming_up"
            return
        summed = float(sum(values))  # type: ignore[arg-type]
        metrics[one_cpu] = summed
        if isinstance(self.logical_cpus, int) and self.logical_cpus > 0:
            metrics[total] = summed / self.logical_cpus
        else:
            metrics[total], unavailable[total] = None, "error"


# --------------------------------------------------------------------------- JSONL persistence

class JsonlWriter:
    """Append-only JSON lines: flush per line, fsync on close (D7). Never overwrites."""

    def __init__(self, path: Path) -> None:
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        self.stream = os.fdopen(descriptor, "w", encoding="utf-8")
        self.failed: str | None = None

    def write(self, record: dict[str, Any]) -> bool:
        if self.failed is not None:
            return False
        try:
            self.stream.write(json.dumps(record, ensure_ascii=True, allow_nan=False, separators=(",", ":")) + "\n")
            self.stream.flush()
            return True
        except (OSError, ValueError, TypeError) as exc:
            self.failed = _detail(exc)
            return False

    def close(self) -> None:
        try:
            if self.failed is None:
                self.stream.flush()
                os.fsync(self.stream.fileno())
        except OSError as exc:
            self.failed = _detail(exc)
        finally:
            try:
                self.stream.close()
            except OSError as exc:
                self.failed = self.failed or _detail(exc)


# --------------------------------------------------------------------------- Resource monitor

class ResourceMonitor:
    """Best-effort sampler thread; its failures never change the recording outcome."""

    def __init__(self, *, session_dir: Path, session_id: str, ffmpeg_pid: int, video_path: Path,
                 interval: float, deps: MonitoringDeps, gpu_plan: GpuPlan, root_pid: int | None = None) -> None:
        self.session_dir, self.session_id, self.ffmpeg_pid = session_dir, session_id, ffmpeg_pid
        self.video_path, self.interval, self.deps = video_path, float(interval), deps
        self.root_pid = os.getpid() if root_pid is None else root_pid
        self.gpu = GpuStream(gpu_plan, self.interval, deps)
        self.host: HostCollector | None = None
        self.host_error: str | None = None
        self.writer: JsonlWriter | None = None
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self.started_at: float | None = None
        self.seq = 0
        self.attempted_samples = 0
        self.written_samples = 0
        self.written_records = 0
        self.tick_samples = 0
        self.missed = 0
        self.collector_errors = 0
        self.errors_by_source: dict[str, int] = {}
        self._valid_counts: dict[str, int] = {}
        self._unavail_groups: set[str] = set()
        self.loop_error: str | None = None
        self._finish_lock = threading.Lock()
        self._finished = False   # Set by the thread itself when the loop returns.
        self._abandoned = False  # Set by stop() when the join timed out: the thread closes the file.

    def start(self, *, recording_started_at: float | None = None, run_thread: bool = True) -> None:
        """Creates resources.jsonl (raises if impossible), then starts collectors and the thread."""
        self.writer = JsonlWriter(self.session_dir / RESOURCES_FILE)
        try:
            self._start_collectors(recording_started_at, run_thread)
        except BaseException:
            self.gpu.stop()  # Partial start must not leave nvidia-smi or the file open.
            self.writer.close()
            raise

    def _start_collectors(self, recording_started_at: float | None, run_thread: bool) -> None:
        assert self.writer is not None
        self.started_at = self.deps.clock()
        try:
            self.host = HostCollector(self.deps.psutil(), self.root_pid, self.ffmpeg_pid)
        except Exception as exc:  # noqa: BLE001 - psutil absent/denied → unavailable host metrics.
            self.host_error = _detail(exc)
        self.gpu.start()
        offset = None if recording_started_at is None else max(0.0, self.started_at - recording_started_at)
        self.writer.write({
            "schema_version": RESOURCES_SCHEMA, "kind": "header", "session_id": self.session_id,
            "utc": utc_now(), "interval_s": self.interval,
            "clock": {"utc": "UTC ISO-8601 do momento da amostra",
                      "elapsed_s": "segundos monotônicos desde o início do monitor",
                      "recording_offset_s": offset},
            "host": {"logical_cpus": None if self.host is None else self.host.logical_cpus},
            "sources": {"cpu_memory": "psutil" if self.host is not None else None,
                        "gpu": self.gpu.plan.executable, "disk": "shutil.disk_usage"},
            "gpu_fields": self.gpu.plan.fields, "gpu_unsupported_fields": self.gpu.plan.unsupported,
            "gpu_unavailable": self.gpu.plan.unavailable_reason,
            "host_unavailable": self.host_error,
            "tree_scope": "processo ComputaLens e descendentes (FFmpeg, nvidia-smi)",
            "ffmpeg_pid": self.ffmpeg_pid, "units": UNITS,
            "missing_value": "null com motivo em 'unavailable'; nunca zero substituto",
            "coverage_definitions": {
                "temporal_coverage": "written_samples / expected_samples (null quando expected_samples == 0)",
                "availability_by_metric": "valid_samples / written_samples (null quando written_samples == 0)",
                "effective_coverage_by_metric": "valid_samples / expected_samples (null quando expected_samples == 0)",
            },
            "durability": (
                "flush por linha e fsync do arquivo no fechamento (D7); written_samples indica escrita "
                "sem erro de E/S no processo, sem garantia absoluta contra perda de energia ou fsync do diretório"
            ),
        })
        if run_thread:
            self._thread = threading.Thread(target=self._run, name="resource-monitor", daemon=True)
            self._thread.start()

    def sample(self, trigger: str = "tick") -> dict[str, Any]:
        metrics: dict[str, Any] = {}
        unavailable: dict[str, str] = {}
        errors: list[dict[str, str]] = []
        if self.host is not None:
            self.host.sample(metrics, unavailable, errors)
        else:
            unavailable["cpu_memory"] = "error"
        self.gpu.sample(metrics, unavailable, errors)
        try:
            usage = self.deps.usage(self.session_dir)
            metrics["disk.free_bytes"], metrics["disk.total_bytes"] = int(usage.free), int(usage.total)
        except Exception as exc:  # noqa: BLE001
            metrics["disk.free_bytes"] = metrics["disk.total_bytes"] = None
            unavailable["disk.free_bytes"] = unavailable["disk.total_bytes"] = "error"
            errors.append(_error("disk", "disk_usage", exc))
        try:
            metrics["video.size_bytes"] = self.video_path.stat().st_size
        except FileNotFoundError:
            metrics["video.size_bytes"], unavailable["video.size_bytes"] = None, "not_created"
        except OSError as exc:
            metrics["video.size_bytes"], unavailable["video.size_bytes"] = None, "error"
            errors.append(_error("disk", "video_stat", exc))
        for item in errors:
            self.errors_by_source[item["source"]] = self.errors_by_source.get(item["source"], 0) + 1
        self.collector_errors += len(errors)
        next_seq = self.seq + 1
        started = self.started_at if self.started_at is not None else self.deps.clock()
        record = {"schema_version": RESOURCES_SCHEMA, "kind": "sample", "seq": next_seq, "trigger": trigger,
                  "utc": utc_now(), "elapsed_s": round(self.deps.clock() - started, 6),
                  "metrics": metrics, "unavailable": unavailable, "errors": errors}
        if trigger == "tick":
            self.attempted_samples += 1
            for key in metrics:
                self._valid_counts.setdefault(key, 0)
            for group in ("cpu_memory", "gpu"):
                if group in unavailable:
                    self._unavail_groups.add(group)
        written = True if self.writer is None else self.writer.write(record)
        if written:
            self.seq = next_seq
            self.written_records += 1
            if trigger == "tick":
                self.written_samples += 1
                self.tick_samples = self.written_samples
                for key, value in metrics.items():
                    if value is not None:
                        self._valid_counts[key] = self._valid_counts.get(key, 0) + 1
        return record

    def run_schedule(self, wait: Callable[[float], bool]) -> None:
        """Deadline scheduling without drift; slow samples skip ticks and count them as missed."""
        assert self.started_at is not None
        deadline = self.started_at + self.interval
        while not wait(max(0.0, deadline - self.deps.clock())):
            self.sample("tick")
            deadline += self.interval
            now = self.deps.clock()
            if now > deadline:
                skipped = int((now - deadline) // self.interval) + 1
                self.missed += skipped
                deadline += skipped * self.interval

    def _run(self) -> None:
        try:
            self.run_schedule(self._stop.wait)
        except BaseException as exc:  # noqa: BLE001 - telemetry thread must never take the recorder down.
            self.loop_error = _detail(exc)
        finally:
            with self._finish_lock:
                self._finished = True
                if self._abandoned and self.writer is not None:
                    self.writer.close()  # Late finish after an incomplete stop: no summary, no leak.

    def stop(self, timeout: float | None = None) -> dict[str, Any]:
        """Bounded stop: join, final sample and summary only if the thread really finished."""
        self._stop.set()
        joined = True
        if self._thread is not None and self._thread.ident is not None:
            self._thread.join(timeout=self.interval + 2.0 if timeout is None else timeout)
            with self._finish_lock:
                joined = self._finished
                self._abandoned = not joined
        final_written = 0
        if joined:
            before = self.written_records
            self.sample("final")
            final_written = self.written_records - before
        self.gpu.stop()
        elapsed = 0.0 if self.started_at is None else max(0.0, self.deps.clock() - self.started_at)
        expected = int(elapsed // self.interval)
        written = self.written_samples
        temporal_coverage = None if expected == 0 else round(min(1.0, written / expected), 6)
        valid_by_metric = dict(self._valid_counts)
        if "cpu_memory" in self._unavail_groups and not any(k.startswith(("cpu.", "mem.")) for k in valid_by_metric):
            valid_by_metric["cpu_memory"] = 0
        if "gpu" in self._unavail_groups and not any(k.startswith("gpu") and k != "gpu" for k in valid_by_metric):
            valid_by_metric["gpu"] = 0
        valid_by_metric = dict(sorted(valid_by_metric.items()))
        availability_by_metric = {
            k: (None if written == 0 else round(min(1.0, v / written), 6)) for k, v in valid_by_metric.items()
        }
        effective_coverage_by_metric = {
            k: (None if expected == 0 else round(min(1.0, v / expected), 6)) for k, v in valid_by_metric.items()
        }
        if not joined:
            status = "incomplete"
        elif self.writer is not None and self.writer.failed is not None:
            status = "partial" if self.written_records > 0 else "failed"
        elif self.loop_error is not None:
            status = "partial"
        else:
            status = "complete"
        error = self.loop_error or (self.writer.failed if self.writer is not None else None) or self.gpu.stop_error
        summary = {
            "status": status, "samples": written, "expected_samples": expected,
            "attempted_samples": self.attempted_samples, "written_samples": written,
            "missed": self.missed, "coverage": temporal_coverage, "temporal_coverage": temporal_coverage,
            "valid_samples_by_metric": valid_by_metric, "availability_by_metric": availability_by_metric,
            "effective_coverage_by_metric": effective_coverage_by_metric,
            "collector_errors": self.collector_errors, "error": error,
        }
        if joined and self.writer is not None:
            gpu_rc = None if self.gpu.process is None else self.gpu.process.poll()
            self.writer.write({"schema_version": RESOURCES_SCHEMA, "kind": "summary", "utc": utc_now(),
                               **summary, "final_samples": final_written, "errors_by_source": self.errors_by_source,
                               "gpu_returncode": gpu_rc, "gpu_start_error": self.gpu.start_error,
                               "gpu_stop_error": self.gpu.stop_error, "host_unavailable": self.host_error})
            self.writer.close()
            if self.writer.failed is not None and summary["status"] == "complete":
                summary["status"] = "partial" if self.written_records > 0 else "failed"
                summary["error"] = self.writer.failed
        return summary


# --------------------------------------------------------------------------- Storage guard

class StorageGuard:
    """Protective thread (D8): low space or unmeasurable space for too long requests a graceful stop."""

    def __init__(self, path: Path, reserve_bytes: int, request_stop: Callable[[], bool],
                 deps: MonitoringDeps) -> None:
        self.path, self.reserve_bytes, self.request_stop, self.deps = path, reserve_bytes, request_stop, deps
        self.status = "pending"
        self.failed_checks = 0
        self.longest_gap_seconds: float | None = None
        self.min_free_bytes_observed: int | None = None
        self.trigger: str | None = None
        self.last_error: str | None = None
        self._last_ok: float | None = None
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._lock = threading.Lock()

    def check(self) -> None:
        now = self.deps.clock()
        if self._last_ok is None:
            self._last_ok = now  # Grace window starts at the first check.
        try:
            free = int(self.deps.usage(self.path).free)
            if free < 0:
                raise ValueError("espaço livre negativo")
        except Exception as exc:  # noqa: BLE001 - any failure is a protection gap, never "normal".
            with self._lock:
                self.failed_checks += 1
                self.last_error = _detail(exc)
                gap = now - self._last_ok
                self.longest_gap_seconds = max(self.longest_gap_seconds or 0.0, gap)
            if gap >= self.deps.guard_grace_seconds:
                self._trip("guard_unavailable")
            return
        with self._lock:
            self._last_ok = now
            if self.min_free_bytes_observed is None or free < self.min_free_bytes_observed:
                self.min_free_bytes_observed = free
        if free < self.reserve_bytes:
            self._trip("storage")

    def _trip(self, reason: str) -> None:
        with self._lock:
            if self.trigger is not None:
                return
            self.trigger = reason  # Set before signaling: the cause is never observed after its effect.
        if not self.request_stop():
            with self._lock:
                self.trigger = None  # Nothing was stopped (process already ending): no protective cause.

    def start(self) -> None:
        with self._lock:
            self.status = "active"
        self.check()
        self._thread = threading.Thread(target=self._run, name="storage-guard", daemon=True)
        self._thread.start()

    def _run(self) -> None:
        try:
            while not self._stop.wait(self.deps.guard_poll_seconds):
                self.check()
        except BaseException as exc:  # noqa: BLE001 - a dead guard must not look like protection.
            with self._lock:
                self.failed_checks += 1
                self.last_error = _detail(exc)
            self._trip("guard_unavailable")

    def stop(self, timeout: float | None = None) -> None:
        self._stop.set()
        if self._thread is not None and self._thread.ident is not None:
            self._thread.join(timeout=self.deps.guard_poll_seconds + 1.0 if timeout is None else timeout)
            if self._thread.is_alive():
                with self._lock:
                    self.status = "unresponsive"
                return
        with self._lock:
            self.status = "stopped"

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            degraded = self.failed_checks > 0
            return {"status": self.status, "degraded": degraded, "failed_checks": self.failed_checks,
                    "longest_gap_seconds": self.longest_gap_seconds,
                    "min_free_bytes_observed": self.min_free_bytes_observed,
                    "reserve_bytes": self.reserve_bytes, "trigger": self.trigger, "last_error": self.last_error}
