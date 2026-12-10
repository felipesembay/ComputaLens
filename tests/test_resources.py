"""I3 resource telemetry and storage guard; synthetic collectors only (no psutil, GPU or disk probes)."""

import io
import json
import subprocess
import sys
import threading
import types
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from neuropilot_local.errors import NeuroPilotError
from neuropilot_local.resources import (
    GpuPlan, GpuStream, HostCollector, JsonlWriter, MonitoringDeps, RESOURCES_FILE, ResourceMonitor,
    StorageGuard, check_free_space, prepare_gpu,
)


@pytest.fixture(autouse=True)
def forbid_real_sensors(monkeypatch: pytest.MonkeyPatch) -> None:
    """Real psutil reads /proc and nvidia-smi touches the GPU: both must be injected fakes here."""
    module = types.ModuleType("psutil")

    def forbidden(*args: Any, **kwargs: Any) -> None:
        raise AssertionError("tests must not read real process/host sensors")

    for name in ("cpu_percent", "cpu_count", "virtual_memory", "Process"):
        setattr(module, name, forbidden)
    monkeypatch.setitem(sys.modules, "psutil", module)
    monkeypatch.setattr("shutil.disk_usage", forbidden)
    monkeypatch.setattr("shutil.which", lambda name: pytest.fail(f"unexpected PATH lookup: {name}"))


class FakeClock:
    def __init__(self, start: float = 100.0) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now


class FakeProc:
    def __init__(self, pid: int, cpu: list[float] | None = None, rss: int = 100,
                 parents: list["FakeProc"] | None = None) -> None:
        self.pid, self.cpu, self.rss, self._parents = pid, list(cpu or []), rss, parents or []
        self.kids: list[FakeProc] = []
        self.gone = False

    def cpu_percent(self, interval: Any = None) -> float:
        if self.gone:
            raise FakePsutil.NoSuchProcess(self.pid)
        return self.cpu.pop(0) if self.cpu else 0.0

    def memory_info(self) -> Any:
        if self.gone:
            raise FakePsutil.NoSuchProcess(self.pid)
        return SimpleNamespace(rss=self.rss)

    def children(self, recursive: bool = False) -> list["FakeProc"]:
        return list(self.kids)

    def parents(self) -> list["FakeProc"]:
        return list(self._parents)


class FakePsutil:
    class NoSuchProcess(Exception):
        pass

    class ZombieProcess(NoSuchProcess):
        pass

    class AccessDenied(Exception):
        pass

    def __init__(self, procs: dict[int, FakeProc], logical: int | None = 4,
                 global_cpu: list[float] | None = None) -> None:
        self.procs, self.logical = procs, logical
        self.global_cpu = list(global_cpu or [0.0, 25.0, 30.0, 35.0])
        self.fail_global = False

    def cpu_count(self, logical: bool = True) -> int | None:
        return self.logical

    def cpu_percent(self, interval: Any = None) -> float:
        if self.fail_global:
            raise RuntimeError("synthetic cpu failure")
        return self.global_cpu.pop(0) if self.global_cpu else 40.0

    def virtual_memory(self) -> Any:
        return SimpleNamespace(total=32 * 1024**3, available=16 * 1024**3, percent=50.0)

    def Process(self, pid: int) -> FakeProc:  # noqa: N802 - mirrors psutil API.
        if pid not in self.procs:
            self.procs[pid] = FakeProc(pid, cpu=[0.0] + [1.0] * 1000, rss=1)
        return self.procs[pid]


def process_tree() -> tuple[FakePsutil, dict[str, FakeProc]]:
    root = FakeProc(1, cpu=[0.0, 5.0, 6.0, 7.0], rss=100)
    ffmpeg = FakeProc(2, cpu=[0.0, 40.0, 50.0, 60.0], rss=1000, parents=[root])
    smi = FakeProc(3, cpu=[0.0, 1.0, 2.0, 3.0], rss=10, parents=[root])
    root.kids = [ffmpeg, smi]
    return FakePsutil({1: root, 2: ffmpeg, 3: smi}), {"root": root, "ffmpeg": ffmpeg, "smi": smi}


def usage(free: int = 50 * 1024**3, total: int = 100 * 1024**3) -> Any:
    return SimpleNamespace(free=free, total=total)


# ----------------------------------------------------------------------------- free space preflight

@pytest.mark.parametrize("free,accepted", [(13, True), (14, True), (12, False)])
def test_check_free_space_threshold(tmp_path: Path, free: int, accepted: bool) -> None:
    deps = MonitoringDeps(disk_usage=lambda path: usage(free=free))
    if accepted:
        assert check_free_space(tmp_path, 13, deps) == free
    else:
        with pytest.raises(NeuroPilotError, match="insuficiente"):
            check_free_space(tmp_path, 13, deps)


def test_check_free_space_unmeasurable_refuses(tmp_path: Path) -> None:
    def broken(path: Any) -> Any:
        raise OSError("synthetic statvfs failure")

    with pytest.raises(NeuroPilotError, match="indisponível"):
        check_free_space(tmp_path, 1, MonitoringDeps(disk_usage=broken))


# ----------------------------------------------------------------------------- nvidia-smi planning

HELP = '"index"\nZero based index.\n"utilization.gpu"\n"memory.used"\n"memory.total"\n"temperature.gpu"\n'


def test_prepare_gpu_keeps_only_listed_fields() -> None:
    calls: list[list[str]] = []

    def run(command: list[str], **kwargs: Any) -> Any:
        calls.append(command)
        assert kwargs["timeout"] == 5.0 and kwargs["check"] is True
        return SimpleNamespace(stdout=HELP)

    plan = prepare_gpu(MonitoringDeps(which=lambda name: "/synthetic/nvidia-smi", gpu_run=run))
    assert calls == [["/synthetic/nvidia-smi", "--help-query-gpu"]]
    assert plan.fields == ["index", "utilization.gpu", "memory.used", "memory.total", "temperature.gpu"]
    assert plan.unsupported == ["utilization.encoder", "encoder.stats.sessionCount", "encoder.stats.averageFps"]
    assert plan.unavailable_reason is None


@pytest.mark.parametrize("case,reason", [("disabled", "disabled"), ("missing", "not_found"),
                                         ("timeout", "timeout"), ("error", "error"), ("no_index", "not_supported")])
def test_prepare_gpu_unavailable_reasons(case: str, reason: str) -> None:
    def run(command: list[str], **kwargs: Any) -> Any:
        if case == "timeout":
            raise subprocess.TimeoutExpired(command, 5)
        if case == "error":
            raise subprocess.CalledProcessError(9, command)
        return SimpleNamespace(stdout='"utilization.gpu"\n')

    deps = MonitoringDeps(which=lambda name: None if case == "missing" else "/synthetic/nvidia-smi",
                          gpu_run=run, gpu_enabled=case != "disabled")
    plan = prepare_gpu(deps)
    assert plan.executable is None and plan.unavailable_reason == reason


# ----------------------------------------------------------------------------- nvidia-smi stream

ALL_FIELDS = ["index", "utilization.gpu", "memory.used", "memory.total", "temperature.gpu",
              "utilization.encoder", "encoder.stats.sessionCount", "encoder.stats.averageFps"]


def stream(clock: FakeClock, fields: list[str] | None = None, unsupported: list[str] | None = None) -> GpuStream:
    plan = GpuPlan("/synthetic/nvidia-smi", fields or ALL_FIELDS, unsupported or [])
    return GpuStream(plan, 1.0, MonitoringDeps(clock=clock))


def collect(source: Any) -> tuple[dict[str, Any], dict[str, str], list[dict[str, str]]]:
    metrics: dict[str, Any] = {}
    unavailable: dict[str, str] = {}
    errors: list[dict[str, str]] = []
    source.sample(metrics, unavailable, errors)
    return metrics, unavailable, errors


def test_gpu_stream_parses_values_units_and_multiple_gpus() -> None:
    clock = FakeClock()
    gpu = stream(clock)
    gpu.ingest("0, 38, 2048, 8188, 61, 12, 1, 59.9\n")
    gpu.ingest("1, [N/A], [Not Supported], 4096, 40, [N/A], 0, 0\n")
    metrics, unavailable, errors = collect(gpu)
    assert metrics["gpu0.util_percent"] == 38.0 and metrics["gpu0.temp_c"] == 61.0
    assert metrics["gpu0.mem_used_bytes"] == 2048 * 1024**2 and metrics["gpu0.mem_total_bytes"] == 8188 * 1024**2
    assert metrics["gpu0.encoder.util_percent"] == 12.0 and metrics["gpu0.encoder.sessions"] == 1
    assert metrics["gpu0.encoder.average_fps"] == 59.9
    assert metrics["gpu1.util_percent"] is None and unavailable["gpu1.util_percent"] == "n/a"
    assert metrics["gpu1.mem_used_bytes"] is None and unavailable["gpu1.mem_used_bytes"] == "not_supported"
    assert metrics["gpu1.encoder.sessions"] == 0  # A genuine zero from the driver stays zero.
    assert "gpu0.util_percent" not in unavailable and errors == []


def test_gpu_stream_unsupported_fields_are_explicit() -> None:
    clock = FakeClock()
    gpu = stream(clock, ALL_FIELDS[:5], ALL_FIELDS[5:])
    gpu.ingest("0, 10, 1, 2, 30\n")
    metrics, unavailable, _ = collect(gpu)
    for key in ("gpu0.encoder.util_percent", "gpu0.encoder.sessions", "gpu0.encoder.average_fps"):
        assert metrics[key] is None and unavailable[key] == "not_supported"
    assert metrics["gpu0.util_percent"] == 10.0


@pytest.mark.parametrize("raw", ["abc", "-1", "nan", "inf"])
def test_gpu_stream_rejects_unparseable_values(raw: str) -> None:
    gpu = stream(FakeClock(), ALL_FIELDS[:2])
    gpu.ingest(f"0, {raw}\n")
    metrics, unavailable, _ = collect(gpu)
    assert metrics["gpu0.util_percent"] is None and unavailable["gpu0.util_percent"] == "parse_error"


def test_gpu_stream_marks_stale_and_exited_sources() -> None:
    clock = FakeClock()
    gpu = stream(clock, ALL_FIELDS[:2])
    gpu.ingest("0, 50\n")
    clock.now += 3.01  # stale_after = 2 × interval + 1 s
    metrics, unavailable, _ = collect(gpu)
    assert metrics["gpu0.util_percent"] is None and unavailable["gpu0.util_percent"] == "stale"
    gpu.process = SimpleNamespace(poll=lambda: 1)
    _, unavailable, _ = collect(gpu)
    assert unavailable["gpu0.util_percent"] == "source_exited"


def test_gpu_stream_counts_malformed_lines_and_reports_warming_up() -> None:
    gpu = stream(FakeClock(), ALL_FIELDS[:2])
    gpu.process = SimpleNamespace(poll=lambda: None)
    gpu.ingest("garbage line without enough fields, , ,\n")
    gpu.ingest("x, 5\n")
    metrics, unavailable, errors = collect(gpu)
    assert unavailable == {"gpu": "warming_up"} and not any(key.startswith("gpu0") for key in metrics)
    assert errors[0]["source"] == "nvidia-smi" and errors[0]["code"] == "parse_error" and "2 linha" in errors[0]["detail"]
    _, _, errors = collect(gpu)
    assert errors == []  # Parse error counter is reported once per sample.


class FakeSmi:
    def __init__(self, lines: list[str], wait_results: list[Any]) -> None:
        self.stdout = io.StringIO("".join(lines))
        self.wait_results = list(wait_results)
        self.returncode: int | None = None
        self.calls: list[str] = []

    def poll(self) -> int | None:
        return self.returncode

    def terminate(self) -> None:
        self.calls.append("terminate")

    def kill(self) -> None:
        self.calls.append("kill")

    def wait(self, timeout: float) -> int:
        self.calls.append(f"wait:{timeout}")
        outcome = self.wait_results.pop(0)
        if isinstance(outcome, BaseException):
            raise outcome
        self.returncode = outcome
        return outcome


@pytest.mark.parametrize("wait_results,calls,stop_error", [
    ([0], ["terminate", "wait:2.0"], None),
    ([subprocess.TimeoutExpired("smi", 2), -9], ["terminate", "wait:2.0", "kill", "wait:1.0"], None),
    ([subprocess.TimeoutExpired("smi", 2), subprocess.TimeoutExpired("smi", 1)],
     ["terminate", "wait:2.0", "kill", "wait:1.0"], "SIGKILL"),
])
def test_gpu_stream_lifecycle_is_bounded(wait_results: list[Any], calls: list[str], stop_error: str | None) -> None:
    fake = FakeSmi(["0, 33\n"], wait_results)
    seen: list[Any] = []

    def popen(command: list[str], **kwargs: Any) -> FakeSmi:
        seen.append((command, kwargs))
        return fake

    clock = FakeClock()
    gpu = GpuStream(GpuPlan("/synthetic/nvidia-smi", ALL_FIELDS[:2], []), 1.0, MonitoringDeps(clock=clock, gpu_popen=popen))
    gpu.start()
    assert gpu._reader is not None
    gpu._reader.join(timeout=2)
    command, kwargs = seen[0]
    assert command == ["/synthetic/nvidia-smi", "--query-gpu=index,utilization.gpu",
                       "--format=csv,noheader,nounits", "-lms", "1000"]
    assert kwargs["start_new_session"] is True and kwargs["stdin"] == subprocess.DEVNULL and "shell" not in kwargs
    metrics, _, _ = collect(gpu)
    assert metrics["gpu0.util_percent"] == 33.0
    gpu.stop()
    assert fake.calls == calls
    assert (gpu.stop_error is None) if stop_error is None else (stop_error in gpu.stop_error)


def test_gpu_stream_start_failure_is_unavailable_not_fatal() -> None:
    def popen(*args: Any, **kwargs: Any) -> None:
        raise OSError("synthetic exec failure")

    gpu = GpuStream(GpuPlan("/synthetic/nvidia-smi", ALL_FIELDS[:2], []), 1.0,
                    MonitoringDeps(clock=FakeClock(), gpu_popen=popen))
    gpu.start()
    _, unavailable, _ = collect(gpu)
    assert unavailable == {"gpu": "error"} and "synthetic exec failure" in (gpu.start_error or "")
    gpu.stop()


# ----------------------------------------------------------------------------- CPU / RAM

def test_host_collector_denominators_tree_and_ffmpeg() -> None:
    ps, _ = process_tree()
    host = HostCollector(ps, 1, 2)
    metrics, unavailable, errors = collect(host)
    assert errors == [] and unavailable == {}
    assert metrics["cpu.global.percent_total"] == 25.0
    assert metrics["cpu.tree.percent_one_cpu"] == 46.0 and metrics["cpu.tree.percent_total"] == 11.5
    assert metrics["cpu.ffmpeg.percent_one_cpu"] == 40.0 and metrics["cpu.ffmpeg.percent_total"] == 10.0
    assert metrics["mem.tree.rss_bytes"] == 1110 and metrics["mem.ffmpeg.rss_bytes"] == 1000
    assert metrics["mem.global.used_percent"] == 50.0 and metrics["mem.global.total_bytes"] == 32 * 1024**3


def test_host_collector_new_process_is_warming_up_not_zero() -> None:
    ps, procs = process_tree()
    host = HostCollector(ps, 1, 2)
    collect(host)
    child = FakeProc(4, cpu=[0.0, 9.0], rss=7, parents=[procs["ffmpeg"], procs["root"]])
    procs["root"].kids.append(child)
    metrics, unavailable, _ = collect(host)
    assert metrics["cpu.tree.percent_one_cpu"] is None and unavailable["cpu.tree.percent_one_cpu"] == "warming_up"
    assert metrics["cpu.ffmpeg.percent_total"] is None and unavailable["cpu.ffmpeg.percent_total"] == "warming_up"
    assert metrics["mem.ffmpeg.rss_bytes"] == 1007  # Descendant RSS still counted.
    metrics, unavailable, _ = collect(host)
    assert metrics["cpu.ffmpeg.percent_one_cpu"] == 60.0 + 9.0 and "cpu.ffmpeg.percent_one_cpu" not in unavailable


def test_host_collector_gone_process_and_psutil_errors() -> None:
    ps, procs = process_tree()
    host = HostCollector(ps, 1, 2)
    procs["ffmpeg"].gone = True
    ps.fail_global = True
    metrics, unavailable, errors = collect(host)
    assert metrics["cpu.global.percent_total"] is None and unavailable["cpu.global.percent_total"] == "error"
    assert errors[0]["source"] == "psutil" and errors[0]["code"] == "cpu_global"
    for key in ("cpu.tree.percent_total", "mem.tree.rss_bytes", "cpu.ffmpeg.percent_total", "mem.ffmpeg.rss_bytes"):
        assert metrics[key] is None and unavailable[key] == "process_gone"


def test_host_collector_unknown_cpu_count_keeps_one_cpu_metric() -> None:
    ps, _ = process_tree()
    ps.logical = None
    metrics, unavailable, _ = collect(HostCollector(ps, 1, 2))
    assert metrics["cpu.tree.percent_one_cpu"] == 46.0
    assert metrics["cpu.tree.percent_total"] is None and unavailable["cpu.tree.percent_total"] == "error"


# ----------------------------------------------------------------------------- JSONL writer

def test_jsonl_writer_never_overwrites_or_follows_symlinks(tmp_path: Path) -> None:
    existing = tmp_path / "existing.jsonl"
    existing.write_text("keep\n")
    with pytest.raises(FileExistsError):
        JsonlWriter(existing)
    assert existing.read_text() == "keep\n"
    (tmp_path / "link.jsonl").symlink_to(tmp_path / "target")
    with pytest.raises(OSError):
        JsonlWriter(tmp_path / "link.jsonl")
    assert not (tmp_path / "target").exists()


def test_jsonl_writer_failure_is_sticky(tmp_path: Path) -> None:
    writer = JsonlWriter(tmp_path / "x.jsonl")
    assert writer.write({"a": 1}) is True
    assert writer.write({"bad": float("nan")}) is False and writer.failed
    assert writer.write({"b": 2}) is False
    writer.close()
    lines = (tmp_path / "x.jsonl").read_text().splitlines()
    assert lines == ['{"a":1}']


# ----------------------------------------------------------------------------- monitor scheduling

def make_monitor(tmp_path: Path, clock: FakeClock, disk: Any = None, ps: Any = None,
                 interval: float = 1.0) -> ResourceMonitor:
    deps = MonitoringDeps(psutil_module=ps or process_tree()[0], clock=clock, gpu_enabled=False,
                          disk_usage=disk or (lambda path: usage()))
    return ResourceMonitor(session_dir=tmp_path, session_id="synthetic-session", ffmpeg_pid=2,
                           video_path=tmp_path / "recording.mkv", interval=interval, deps=deps,
                           gpu_plan=prepare_gpu(deps), root_pid=1)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines()]


def test_monitor_schedule_header_samples_summary(tmp_path: Path) -> None:
    clock = FakeClock()
    monitor = make_monitor(tmp_path, clock)
    (tmp_path / "recording.mkv").write_bytes(b"12345")
    monitor.start(recording_started_at=99.5, run_thread=False)
    calls = 0

    def wait(timeout: float) -> bool:
        nonlocal calls
        calls += 1
        if calls > 3:
            return True  # Stop requested mid-wait: the clock does not reach the next deadline.
        clock.now += timeout
        return False

    monitor.run_schedule(wait)
    summary = monitor.stop()
    assert summary["status"] == "complete" and summary["error"] is None
    assert summary["samples"] == 3 and summary["written_samples"] == 3 and summary["attempted_samples"] == 3
    assert summary["expected_samples"] == 3 and summary["missed"] == 0 and summary["collector_errors"] == 0
    assert summary["coverage"] == 1.0 and summary["temporal_coverage"] == 1.0
    assert summary["valid_samples_by_metric"]["cpu.global.percent_total"] == 3
    assert summary["availability_by_metric"]["cpu.global.percent_total"] == 1.0
    assert summary["effective_coverage_by_metric"]["cpu.global.percent_total"] == 1.0
    assert summary["valid_samples_by_metric"]["gpu"] == 0 and summary["availability_by_metric"]["gpu"] == 0.0
    records = read_jsonl(tmp_path / RESOURCES_FILE)
    assert [record["kind"] for record in records] == ["header", "sample", "sample", "sample", "sample", "summary"]
    header, samples = records[0], records[1:-1]
    assert header["schema_version"] == 1 and header["clock"]["recording_offset_s"] == 0.5
    assert header["gpu_unavailable"] == "disabled" and header["units"]["cpu.tree.percent_total"]
    assert [sample["seq"] for sample in samples] == [1, 2, 3, 4]
    assert [sample["trigger"] for sample in samples] == ["tick", "tick", "tick", "final"]
    assert [sample["elapsed_s"] for sample in samples] == [1.0, 2.0, 3.0, 3.0]
    for sample in samples:
        assert sample["utc"].endswith("Z") and sample["metrics"]["video.size_bytes"] == 5
        assert sample["unavailable"]["gpu"] == "disabled"
        for key, reason in sample["unavailable"].items():
            assert sample["metrics"].get(key) is None and reason  # Never a substitute zero.


def test_monitor_slow_sample_counts_missed_ticks(tmp_path: Path) -> None:
    clock = FakeClock()
    calls = {"disk": 0, "wait": 0}

    def slow_disk(path: Any) -> Any:
        calls["disk"] += 1
        if calls["disk"] == 2:
            clock.now += 2.5  # One sample takes longer than two intervals.
        return usage()

    monitor = make_monitor(tmp_path, clock, disk=slow_disk)
    monitor.start(run_thread=False)

    def wait(timeout: float) -> bool:
        calls["wait"] += 1
        if calls["wait"] > 4:
            return True
        clock.now += timeout
        return False

    monitor.run_schedule(wait)
    summary = monitor.stop()
    assert summary["missed"] == 2 and summary["samples"] == 4
    assert summary["expected_samples"] == 6 and summary["coverage"] == round(4 / 6, 6)


def test_monitor_collector_failures_are_counted_and_null(tmp_path: Path) -> None:
    def broken(path: Any) -> Any:
        raise OSError("synthetic statvfs failure")

    clock = FakeClock()
    monitor = make_monitor(tmp_path, clock, disk=broken)
    monitor.start(run_thread=False)
    record = monitor.sample()
    assert record["metrics"]["disk.free_bytes"] is None and record["unavailable"]["disk.free_bytes"] == "error"
    assert record["metrics"]["video.size_bytes"] is None and record["unavailable"]["video.size_bytes"] == "not_created"
    assert record["errors"][0]["source"] == "disk"
    clock.now += 1
    assert monitor.stop()["collector_errors"] == 2  # Explicit sample + final sample.


def test_monitor_without_psutil_still_writes_explicit_unavailability(tmp_path: Path) -> None:
    class Broken:
        def cpu_count(self, logical: bool = True) -> int:
            raise RuntimeError("synthetic psutil failure")

    clock = FakeClock()
    monitor = make_monitor(tmp_path, clock, ps=Broken())
    monitor.start(run_thread=False)
    record = monitor.sample()
    assert record["unavailable"]["cpu_memory"] == "error"
    assert not any(key.startswith(("cpu.", "mem.")) for key in record["metrics"])
    monitor.stop()
    header = read_jsonl(tmp_path / RESOURCES_FILE)[0]
    assert header["sources"]["cpu_memory"] is None and "synthetic psutil failure" in header["host_unavailable"]


def test_monitor_write_failure_is_partial(tmp_path: Path) -> None:
    clock = FakeClock()
    monitor = make_monitor(tmp_path, clock)
    monitor.start(run_thread=False)
    monitor.sample()
    monitor.tick_samples = 1
    assert monitor.writer is not None
    monitor.writer.stream.close()  # Simulates a disk/write failure for later lines.
    clock.now += 1
    summary = monitor.stop()
    assert summary["status"] == "partial" and summary["error"]


def test_monitor_partial_start_closes_file_and_gpu(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse_thread(*args: Any, **kwargs: Any) -> None:
        raise RuntimeError("synthetic thread start failure")

    monitor = make_monitor(tmp_path, FakeClock())
    stopped: list[bool] = []
    monkeypatch.setattr(monitor.gpu, "stop", lambda: stopped.append(True))
    monkeypatch.setattr("neuropilot_local.resources.threading.Thread.start", refuse_thread)
    with pytest.raises(RuntimeError, match="thread start"):
        monitor.start()
    assert monitor.writer is not None and monitor.writer.stream.closed and stopped == [True]


def test_monitor_creation_refuses_existing_file(tmp_path: Path) -> None:
    (tmp_path / RESOURCES_FILE).write_text("previous\n")
    with pytest.raises(FileExistsError):
        make_monitor(tmp_path, FakeClock()).start(run_thread=False)
    assert (tmp_path / RESOURCES_FILE).read_text() == "previous\n"


def test_monitor_thread_stop_is_bounded(tmp_path: Path) -> None:
    monitor = make_monitor(tmp_path, FakeClock(), interval=0.01)
    monitor.start()
    summary = monitor.stop(timeout=2.0)
    assert summary["status"] == "complete"
    assert monitor._thread is not None and not monitor._thread.is_alive()


def test_monitor_stuck_thread_is_incomplete_without_summary(tmp_path: Path) -> None:
    release = threading.Event()
    entered = threading.Event()

    def blocking(path: Any) -> Any:
        entered.set()
        release.wait(5)
        return usage()

    monitor = make_monitor(tmp_path, FakeClock(), disk=blocking, interval=0.01)
    monitor.start()
    assert entered.wait(2)
    summary = monitor.stop(timeout=0.05)
    assert summary["status"] == "incomplete"
    kinds = [record["kind"] for record in read_jsonl(tmp_path / RESOURCES_FILE)]
    assert "summary" not in kinds
    release.set()
    assert monitor._thread is not None
    monitor._thread.join(timeout=2)
    assert monitor.writer is not None and monitor.writer.stream.closed  # Closed by the late thread.


def test_monitor_loop_exception_is_contained(tmp_path: Path) -> None:
    clock = FakeClock()
    monitor = make_monitor(tmp_path, clock)
    monitor.start(run_thread=False)

    def wait(timeout: float) -> bool:
        raise RuntimeError("synthetic scheduler failure")

    monitor._stop.clear()
    monitor.run_schedule = lambda _wait: wait(0)  # type: ignore[method-assign]
    monitor._run()
    summary = monitor.stop()
    assert summary["status"] == "partial" and "synthetic scheduler failure" in summary["error"]


# ----------------------------------------------------------------------------- storage guard

class Disk:
    def __init__(self, values: list[Any]) -> None:
        self.values = list(values)

    def __call__(self, path: Any) -> Any:
        value = self.values.pop(0) if len(self.values) > 1 else self.values[0]
        if isinstance(value, BaseException):
            raise value
        return usage(free=value)


def guard(values: list[Any], clock: FakeClock, accept: bool = True,
          grace: float = 5.0) -> tuple[StorageGuard, list[int]]:
    requests: list[int] = []

    def request() -> bool:
        requests.append(1)
        return accept

    deps = MonitoringDeps(disk_usage=Disk(values), clock=clock, guard_grace_seconds=grace)
    return StorageGuard(Path("/synthetic"), 100, request, deps), requests


def test_guard_healthy_space_never_requests_stop() -> None:
    clock = FakeClock()
    storage_guard, requests = guard([500, 400, 300], clock)
    for _ in range(3):
        storage_guard.check()
        clock.now += 0.5
    snapshot = storage_guard.snapshot()
    assert requests == [] and snapshot["trigger"] is None and snapshot["min_free_bytes_observed"] == 300
    assert snapshot["degraded"] is False and snapshot["failed_checks"] == 0


def test_guard_low_space_requests_single_stop() -> None:
    clock = FakeClock()
    storage_guard, requests = guard([500, 99, 50], clock)
    for _ in range(3):
        storage_guard.check()
    assert requests == [1] and storage_guard.snapshot()["trigger"] == "storage"


def test_guard_transient_failures_are_degraded_not_normal() -> None:
    clock = FakeClock()
    storage_guard, requests = guard([500, OSError("glitch"), OSError("glitch"), 500], clock)
    for _ in range(4):
        storage_guard.check()
        clock.now += 1.0
    snapshot = storage_guard.snapshot()
    assert requests == [] and snapshot["trigger"] is None
    assert snapshot["degraded"] is True and snapshot["failed_checks"] == 2
    assert snapshot["longest_gap_seconds"] == 2.0 and "glitch" in snapshot["last_error"]


def test_guard_persistent_unavailability_requests_stop() -> None:
    clock = FakeClock()
    storage_guard, requests = guard([500, OSError("gone")], clock, grace=5.0)
    storage_guard.check()
    for _ in range(5):
        clock.now += 1.0
        storage_guard.check()
    assert requests == [1] and storage_guard.snapshot()["trigger"] == "guard_unavailable"


def test_guard_unavailable_from_first_check_also_trips() -> None:
    clock = FakeClock()
    storage_guard, requests = guard([OSError("never measured")], clock, grace=1.0)
    storage_guard.check()
    clock.now += 1.0
    storage_guard.check()
    assert requests == [1] and storage_guard.snapshot()["trigger"] == "guard_unavailable"


def test_guard_trigger_only_recorded_when_stop_was_requested() -> None:
    clock = FakeClock()
    storage_guard, requests = guard([10], clock, accept=False)
    storage_guard.check()
    storage_guard.check()
    assert len(requests) == 2 and storage_guard.snapshot()["trigger"] is None


def test_guard_thread_failure_trips_conservatively(monkeypatch: pytest.MonkeyPatch) -> None:
    clock = FakeClock()
    storage_guard, requests = guard([500], clock)
    storage_guard.deps = MonitoringDeps(disk_usage=Disk([500]), clock=clock, guard_poll_seconds=0.001)
    original = storage_guard.check
    calls = {"n": 0}

    def failing() -> None:
        calls["n"] += 1
        if calls["n"] > 1:
            raise RuntimeError("synthetic guard crash")
        original()

    monkeypatch.setattr(storage_guard, "check", failing)
    storage_guard.start()
    assert storage_guard._thread is not None
    storage_guard._thread.join(timeout=2)
    assert requests == [1] and storage_guard.snapshot()["trigger"] == "guard_unavailable"
    storage_guard.stop()
    assert storage_guard.snapshot()["status"] == "stopped"


def test_guard_unresponsive_thread_is_reported() -> None:
    clock = FakeClock()
    release = threading.Event()
    calls = {"n": 0}

    def disk(path: Any) -> Any:
        calls["n"] += 1
        if calls["n"] > 1:
            release.wait(5)
        return usage(free=500)

    requests: list[int] = []
    deps = MonitoringDeps(disk_usage=disk, clock=clock, guard_poll_seconds=0.001)
    storage_guard = StorageGuard(Path("/synthetic"), 100, lambda: bool(requests.append(1)), deps)
    storage_guard.start()
    while calls["n"] < 2:
        threading.Event().wait(0.001)
    storage_guard.stop(timeout=0.05)
    assert storage_guard.snapshot()["status"] == "unresponsive"
    release.set()
    assert storage_guard._thread is not None
    storage_guard._thread.join(timeout=2)


def test_monitoring_deps_resolve_real_functions_lazily(monkeypatch: pytest.MonkeyPatch) -> None:
    """Defaults must honor runtime barriers (monkeypatched modules), not capture real callables."""
    calls: list[Any] = []
    monkeypatch.setattr("shutil.disk_usage", lambda path: calls.append(path) or usage())
    assert MonitoringDeps().usage(Path("/synthetic")).free == usage().free and calls == [Path("/synthetic")]
    with pytest.raises(AssertionError, match="real process"):
        MonitoringDeps().psutil().cpu_count()


# --- I3.1: regressões da auditoria docs/I3_REVIEW_FIXES.md (I3-01 a I3-08) ---

@pytest.mark.parametrize("component", ["gpu_stream", "resource_monitor", "storage_guard"])
def test_i3_01_unstarted_threads_do_not_crash_stop(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                                   component: str) -> None:
    def refuse_start(*args: Any, **kwargs: Any) -> None:
        raise RuntimeError("synthetic thread start failure")

    monkeypatch.setattr("neuropilot_local.resources.threading.Thread.start", refuse_start)
    if component == "gpu_stream":
        fake = FakeSmi([], [0])
        gpu = GpuStream(GpuPlan("/synthetic/nvidia-smi", ALL_FIELDS[:2], []), 1.0,
                        MonitoringDeps(clock=FakeClock(), gpu_popen=lambda *a, **kw: fake))
        gpu.start()
        assert gpu.start_error and "thread start" in gpu.start_error
        gpu.stop()
        assert fake.calls == ["terminate", "wait:2.0"] and fake.stdout.closed
    elif component == "resource_monitor":
        monitor = make_monitor(tmp_path, FakeClock())
        with pytest.raises(RuntimeError, match="thread start"):
            monitor.start()
        summary = monitor.stop()
        assert summary["status"] in ("complete", "partial", "failed")
    else:
        storage_guard, _ = guard([500], FakeClock())
        with pytest.raises(RuntimeError, match="thread start"):
            storage_guard.start()
        storage_guard.stop()
        assert storage_guard.snapshot()["status"] == "stopped"


def test_i3_02_write_failure_from_first_sample_reports_zero_written_and_failed(tmp_path: Path) -> None:
    clock = FakeClock()
    monitor = make_monitor(tmp_path, clock)
    monitor.start(run_thread=False)
    assert monitor.writer is not None
    monitor.writer.stream.close()  # All sample writes after header fail.
    calls = 0

    def wait(timeout: float) -> bool:
        nonlocal calls
        calls += 1
        if calls > 3:
            return True
        clock.now += timeout
        return False

    monitor.run_schedule(wait)
    summary = monitor.stop()
    assert summary["status"] == "failed" and summary["error"]
    assert summary["expected_samples"] == 3 and summary["attempted_samples"] == 3
    assert summary["written_samples"] == 0 and summary["samples"] == 0
    assert summary["temporal_coverage"] == 0.0 and summary["coverage"] == 0.0
    assert summary["availability_by_metric"]["disk.free_bytes"] is None
    assert summary["effective_coverage_by_metric"]["disk.free_bytes"] == 0.0
    assert len((tmp_path / RESOURCES_FILE).read_text().splitlines()) == 1  # Only header persisted.


def test_i3_03_telemetry_quality_distinguishes_temporal_availability_and_effective_coverage(tmp_path: Path) -> None:
    clock = FakeClock()
    calls = {"disk": 0, "wait": 0}

    def flaky_slow_disk(path: Any) -> Any:
        calls["disk"] += 1
        if calls["disk"] == 2:
            clock.now += 2.5  # Misses 2 ticks; sample 2 still succeeds.
        if calls["disk"] == 3:
            raise OSError("synthetic transient disk failure")
        return usage()

    monitor = make_monitor(tmp_path, clock, disk=flaky_slow_disk)
    monitor.start(run_thread=False)

    def wait(timeout: float) -> bool:
        calls["wait"] += 1
        if calls["wait"] > 4:
            return True
        clock.now += timeout
        return False

    monitor.run_schedule(wait)
    summary = monitor.stop()
    assert summary["expected_samples"] == 6 and summary["attempted_samples"] == 4
    assert summary["written_samples"] == 4 and summary["samples"] == 4 and summary["missed"] == 2
    assert summary["temporal_coverage"] == round(4 / 6, 6) and summary["coverage"] == round(4 / 6, 6)
    assert summary["valid_samples_by_metric"]["disk.free_bytes"] == 3
    assert summary["availability_by_metric"]["disk.free_bytes"] == round(3 / 4, 6)
    assert summary["effective_coverage_by_metric"]["disk.free_bytes"] == round(3 / 6, 6)
    assert summary["valid_samples_by_metric"]["gpu"] == 0
    assert summary["availability_by_metric"]["gpu"] == 0.0
    assert summary["effective_coverage_by_metric"]["gpu"] == 0.0
    header = read_jsonl(tmp_path / RESOURCES_FILE)[0]
    assert "coverage_definitions" in header and "durability" in header


def test_i3_03_zero_denominators_yield_null_and_missing_host_is_visible(tmp_path: Path) -> None:
    # Zero expected and zero written.
    short_dir = tmp_path / "zero_all"
    short_dir.mkdir()
    monitor = make_monitor(short_dir, FakeClock())
    monitor.start(run_thread=False)
    summary = monitor.stop()
    assert summary["expected_samples"] == 0 and summary["written_samples"] == 0
    assert summary["temporal_coverage"] is None and summary["coverage"] is None
    assert summary["valid_samples_by_metric"] == {}
    assert summary["availability_by_metric"] == {}
    assert summary["effective_coverage_by_metric"] == {}

    # Zero expected, one written tick: availability defined, effective/temporal coverage null.
    one_dir = tmp_path / "zero_expected"
    one_dir.mkdir()
    monitor2 = make_monitor(one_dir, FakeClock())
    monitor2.start(run_thread=False)
    monitor2.sample("tick")
    summary2 = monitor2.stop()
    assert summary2["expected_samples"] == 0 and summary2["written_samples"] == 1
    assert summary2["temporal_coverage"] is None
    assert summary2["availability_by_metric"]["disk.free_bytes"] == 1.0
    assert summary2["effective_coverage_by_metric"]["disk.free_bytes"] is None

    # Broken psutil + disabled GPU: missing host source is explicit in summary metrics.
    class Broken:
        def cpu_count(self, logical: bool = True) -> int:
            raise RuntimeError("synthetic psutil failure")

    host_dir = tmp_path / "no_host"
    host_dir.mkdir()
    clock = FakeClock()
    monitor3 = make_monitor(host_dir, clock, ps=Broken())
    monitor3.start(run_thread=False)
    ticks = 0

    def wait(timeout: float) -> bool:
        nonlocal ticks
        ticks += 1
        if ticks > 3:
            return True
        clock.now += timeout
        return False

    monitor3.run_schedule(wait)
    summary3 = monitor3.stop()
    assert summary3["valid_samples_by_metric"]["cpu_memory"] == 0
    assert summary3["availability_by_metric"]["cpu_memory"] == 0.0
    assert summary3["effective_coverage_by_metric"]["cpu_memory"] == 0.0
    assert summary3["valid_samples_by_metric"]["gpu"] == 0


def test_i3_04_guard_thread_crash_sets_degraded_and_increments_failed_checks(monkeypatch: pytest.MonkeyPatch) -> None:
    clock = FakeClock()
    storage_guard, requests = guard([500], clock)
    storage_guard.deps = MonitoringDeps(disk_usage=Disk([500]), clock=clock, guard_poll_seconds=0.001)
    original = storage_guard.check
    calls = {"n": 0}

    def failing() -> None:
        calls["n"] += 1
        if calls["n"] > 1:
            raise RuntimeError("synthetic guard crash")
        original()

    monkeypatch.setattr(storage_guard, "check", failing)
    storage_guard.start()
    assert storage_guard._thread is not None
    storage_guard._thread.join(timeout=2)
    storage_guard.stop()
    snapshot = storage_guard.snapshot()
    assert requests == [1] and snapshot["trigger"] == "guard_unavailable"
    assert snapshot["degraded"] is True and snapshot["failed_checks"] == 1
    assert "synthetic guard crash" in (snapshot["last_error"] or "")


@pytest.mark.parametrize("target", ["ffmpeg", "smi"])
def test_i3_08_host_collector_classifies_access_denied_distinct_from_process_gone(target: str) -> None:
    ps, procs = process_tree()
    host = HostCollector(ps, 1, 2)

    def deny(*args: Any, **kwargs: Any) -> Any:
        raise FakePsutil.AccessDenied("synthetic denied")

    procs[target].cpu_percent = deny  # type: ignore[method-assign]
    metrics, unavailable, errors = collect(host)
    assert errors[0]["code"] == "access_denied"
    for key in ("cpu.tree.percent_one_cpu", "cpu.tree.percent_total", "mem.tree.rss_bytes"):
        assert metrics[key] is None and unavailable[key] == "access_denied"
    if target == "ffmpeg":
        for key in ("cpu.ffmpeg.percent_one_cpu", "cpu.ffmpeg.percent_total", "mem.ffmpeg.rss_bytes"):
            assert metrics[key] is None and unavailable[key] == "access_denied"
    else:
        assert metrics["cpu.ffmpeg.percent_one_cpu"] == 40.0 and "cpu.ffmpeg.percent_one_cpu" not in unavailable
