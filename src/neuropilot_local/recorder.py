"""FFmpeg X11/NVENC recording and bounded subprocess shutdown."""

import json
import os
import re
import shutil
import signal
import subprocess
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .config import Configuration, positive_number
from .errors import NeuroPilotError, ValidationError

LOG_LIMIT = 64 * 1024


def validate_capture_config(config: Configuration) -> None:
    """Integration constraints apply to record, preserving I1 configuration reads."""
    data = config.to_dict()
    if not re.fullmatch(r":[0-9]{1,5}(?:\.[0-9]{1,5})?", data["display"]):
        raise ValidationError("display: I2 exige display X11 local no formato :N ou :N.S.")
    region = data["global_region"]
    if any(not 0 <= region[key] <= 2**31 - 1 for key in ("left", "top")):
        raise ValidationError("região: origem global X11 deve ser não negativa e caber em int32.")
    if any(not 2 <= region[key] <= 16384 for key in ("width", "height")):
        raise ValidationError("região: dimensão de captura deve estar entre 2 e 16384.")
    if not 1 <= data["video"]["fps"] <= 240 or not 0 < data["video"]["duration_seconds"] <= 86400:
        raise ValidationError("video: captura exige FPS entre 1 e 240 e duração até 86400 s.")


_LOCAL_DISPLAY = re.compile(r":([0-9]{1,5})(?:\.([0-9]{1,5}))?")


def _display_key(value: str) -> tuple[int, int] | str:
    match = _LOCAL_DISPLAY.fullmatch(value)
    return (int(match[1]), int(match[2] or 0)) if match else value


def display_divergence(configured: str, active: str | None) -> str | None:
    """Describe a configured/$DISPLAY mismatch (:N equals :N.0); never selects another display."""
    if active is None or _display_key(configured) == _display_key(active):
        return None
    return (f"display configurado {configured!r} difere de DISPLAY={active!r} do ambiente; "
            "somente o display configurado é usado, sem troca automática.")


def monitor_geometry(display: str) -> list[dict[str, int]]:
    """Read monitor metadata via the existing MSS installation; never grab pixels."""
    try:
        from mss import mss as connect
        from mss.exception import ScreenShotError
    except ImportError as exc:
        raise NeuroPilotError("MSS não disponível no ambiente existente; não houve instalação automática.") from exc
    try:
        with connect(display=display) as connection:
            return [dict(monitor) for monitor in connection.monitors[1:]]
    except (OSError, ScreenShotError) as exc:
        message = f"Não foi possível consultar monitores X11 com MSS no display configurado {display!r}; nenhuma captura iniciada."
        divergence = display_divergence(display, os.environ.get("DISPLAY"))
        if divergence is not None:
            message += f" Atenção: {divergence}"
        raise NeuroPilotError(message) from exc


def check_monitor(config: Configuration, monitors: list[dict[str, int]]) -> None:
    expected = config.to_dict()["monitor"]
    index = expected["mss_index"] - 1
    if index >= len(monitors) or any(monitors[index].get(key) != expected[key] for key in ("left", "top", "width", "height")):
        raise ValidationError("Monitor/índice MSS ou geometria mudou; confirme e atualize a configuração antes de capturar.")


def preflight(*, run: Callable[..., Any] | None = None) -> dict[str, str]:
    runner = run or subprocess.run
    tools: dict[str, str] = {}
    for name in ("ffmpeg", "ffprobe"):
        executable = shutil.which(name)
        if executable is None:
            raise NeuroPilotError(f"{name} não encontrado; instalação automática desabilitada.")
        try:
            result = runner([executable, "-version"], capture_output=True, text=True, check=True, timeout=5)
            first = result.stdout.splitlines()[0]
            if not first.startswith(name + " version "):
                raise NeuroPilotError(f"Versão de {name} não reconhecida.")
            tools[name] = executable
            tools[name + "_version"] = first
        except (OSError, subprocess.SubprocessError, IndexError, UnicodeError) as exc:
            raise NeuroPilotError(f"Falha ao verificar {name}.") from exc
    try:
        result = runner([tools["ffmpeg"], "-hide_banner", "-encoders"],
                        capture_output=True, text=True, check=True, timeout=5)
        if not any(len(line.split()) >= 2 and line.split()[1] == "h264_nvenc" for line in result.stdout.splitlines()):
            raise NeuroPilotError("h264_nvenc não listado pelo FFmpeg; não haverá fallback silencioso.")
    except (OSError, subprocess.SubprocessError, UnicodeError) as exc:
        raise NeuroPilotError("Falha ao consultar encoders do FFmpeg.") from exc
    return tools


def recording_command(config: Configuration, executable: str, output: Path) -> list[str]:
    validate_capture_config(config)
    data = config.to_dict()
    region, video = data["global_region"], data["video"]
    return [
        executable, "-hide_banner", "-nostdin", "-nostats", "-loglevel", "error", "-n",
        "-f", "x11grab", "-draw_mouse", "0", "-framerate", str(video["fps"]),
        "-video_size", f"{region['width']}x{region['height']}",
        "-i", f"{data['display']}+{region['left']},{region['top']}",
        "-t", str(video["duration_seconds"]), "-an", "-c:v", "h264_nvenc",
        "-preset", video["preset"], "-cq", str(video["cq"]), "-pix_fmt", "yuv420p",
        "-f", "matroska", str(output),
    ]


def inspect_video(path: Path, executable: str, config: Configuration,
                  *, run: Callable[..., Any] | None = None) -> dict[str, Any]:
    if not path.is_file() or path.stat().st_size == 0:
        raise NeuroPilotError("Vídeo ausente ou vazio após encerramento.")
    try:
        result = (run or subprocess.run)(
            [executable, "-v", "error", "-protocol_whitelist", "file", "-show_streams", "-show_format", "-of", "json", str(path)],
            capture_output=True, text=True, check=True, timeout=10,
        )
        if result.stderr.strip():
            raise NeuroPilotError("FFprobe relatou erros ao inspecionar o vídeo.")
        data = json.loads(result.stdout)
        if not isinstance(data, dict) or not isinstance(data.get("streams"), list) or not all(
                isinstance(stream, dict) for stream in data["streams"]):
            raise NeuroPilotError("FFprobe retornou estrutura de streams inválida.")
        streams = [stream for stream in data["streams"] if stream.get("codec_type") == "video"]
        if len(streams) != 1 or streams[0].get("codec_name") != "h264":
            raise NeuroPilotError("Vídeo deve conter exatamente um stream H.264.")
        stream = streams[0]
        region = config.to_dict()["global_region"]
        if any(type(stream.get(key)) is not int or stream[key] != region[key] for key in ("width", "height")):
            raise NeuroPilotError("Dimensões do vídeo diferem da região selecionada.")
        duration = float(data["format"]["duration"])
        positive_number(duration, "video.duration_seconds")
        return {"codec": "h264", "width": stream["width"], "height": stream["height"],
                "duration_seconds": duration, "decode_checked": False}
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError, OverflowError) as exc:
        raise NeuroPilotError("Falha na inspeção básica por FFprobe.") from exc


@dataclass(frozen=True)
class StopResult:
    returncode: int
    forced: bool
    elapsed_seconds: float
    signaled: bool = False  # False when the child had already exited before stop().


class VideoRecorder:
    def __init__(self, *, process_factory: Callable[..., Any] | None = None) -> None:
        self._factory = process_factory or subprocess.Popen
        self.process: Any = None
        self._reader: threading.Thread | None = None
        self._diagnostic = bytearray()
        self._lock = threading.Lock()  # Guards _diagnostic between the drain thread and readers.
        self._result: StopResult | None = None
        self._stop_error: NeuroPilotError | None = None
        self._signal_lock = threading.Lock()  # Serializes protective requests with stop().
        self._stopping = False
        self._graceful_requested = False
        self.stop_requested_at: float | None = None  # Monotonic time of the first stop request.
        self.exit_observed_at: float | None = None   # Monotonic time the exit was first observed.

    def _drain(self) -> None:
        try:
            while chunk := self.process.stderr.read(4096):
                with self._lock:
                    self._diagnostic.extend(chunk)
                    if len(self._diagnostic) > LOG_LIMIT:
                        del self._diagnostic[:-LOG_LIMIT]
        except (OSError, ValueError):
            pass  # Child/process shutdown may close the pipe.

    def start(self, command: list[str]) -> None:
        if self.process is not None:
            raise NeuroPilotError("Gravador já foi iniciado.")
        self.process = self._factory(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                     stderr=subprocess.PIPE, bufsize=0, start_new_session=True)
        self._reader = threading.Thread(target=self._drain, name="ffmpeg-stderr", daemon=True)
        self._reader.start()

    def wait(self, timeout: float) -> int:
        code = self.process.wait(timeout=timeout)
        self._observe_exit()
        return code

    def _observe_exit(self) -> None:
        if self.exit_observed_at is None:
            self.exit_observed_at = time.monotonic()

    def request_graceful_stop(self) -> bool:
        """Thread-safe single SIGINT for protective stops (storage guard); stop() still owns shutdown."""
        with self._signal_lock:
            if self.process is None or self._stopping or self._graceful_requested:
                return False
            if self.process.poll() is not None:
                return False
            self._graceful_requested = True
            self.stop_requested_at = time.monotonic()
            try:
                self.process.send_signal(signal.SIGINT)
            except ProcessLookupError:
                pass
            return True

    def diagnostic(self) -> str:
        if self._reader is not None and self._reader.ident is not None:
            self._reader.join(timeout=0.25)
        with self._lock:
            snapshot = bytes(self._diagnostic)
        return snapshot.decode("utf-8", errors="replace")

    def stop(self) -> StopResult:
        """Idempotent: INT, TERM, KILL with at most 9.5 s waiting for the child."""
        if self._result is not None:
            return self._result
        if self._stop_error is not None:
            raise self._stop_error  # Unconfirmed SIGKILL is not retried with another 9.5 s cycle.
        if self.process is None:
            raise NeuroPilotError("Gravador não iniciado.")
        with self._signal_lock:
            self._stopping = True  # No protective SIGINT may interleave with the escalation below.
        started = time.monotonic()
        forced = False
        code = self.process.poll()
        signaled = code is None
        if code is not None:
            self._observe_exit()
        elif self.stop_requested_at is None:
            self.stop_requested_at = started
        previous_handlers: dict[int, Any] = {}
        if threading.current_thread() is threading.main_thread():
            for requested_signal in (signal.SIGINT, signal.SIGTERM):
                previous_handlers[requested_signal] = signal.signal(requested_signal, signal.SIG_IGN)
        try:
            if code is None:
                for action, timeout in ((signal.SIGINT, 5.0), (signal.SIGTERM, 3.0), (signal.SIGKILL, 1.5)):
                    forced = forced or action != signal.SIGINT
                    try:
                        self.process.send_signal(action)
                    except ProcessLookupError:
                        pass
                    try:
                        code = self.process.wait(timeout=timeout)
                        self._observe_exit()
                        break
                    except subprocess.TimeoutExpired:
                        if action == signal.SIGKILL:
                            self._stop_error = NeuroPilotError(
                                "FFmpeg não confirmou encerramento após SIGKILL; verifique processos manualmente.")
                            raise self._stop_error
            self._result = StopResult(code, forced, time.monotonic() - started, signaled)
            return self._result
        finally:
            for requested_signal, handler in previous_handlers.items():
                signal.signal(requested_signal, handler)

    def close(self) -> None:
        self.diagnostic()
        if self.process is not None and self.process.stderr is not None:
            self.process.stderr.close()
