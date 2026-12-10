"""Configuration validation without hardware discovery or filesystem writes."""

from copy import deepcopy
from dataclasses import dataclass
import math
import os
from pathlib import Path
from typing import Any

from .errors import ValidationError
from .json_io import read_json
from .paths import validate_root


def object_fields(value: Any, fields: set[str], label: str) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != fields:
        raise ValidationError(f"{label}: campos obrigatórios ausentes ou desconhecidos.")
    return value


def integer(value: Any, label: str, minimum: int | None = None) -> int:
    if type(value) is not int or (minimum is not None and value < minimum):
        raise ValidationError(f"{label}: inteiro inválido.")
    return value


def positive_number(value: Any, label: str) -> float | int:
    if type(value) not in (int, float):
        raise ValidationError(f"{label}: número positivo finito obrigatório.")
    try:
        valid = math.isfinite(value) and value > 0
    except OverflowError:
        valid = False
    if not valid:
        raise ValidationError(f"{label}: número positivo finito obrigatório.")
    return value


def text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip() or "\x00" in value:
        raise ValidationError(f"{label}: texto não vazio obrigatório.")
    return value


@dataclass(frozen=True)
class Configuration:
    """Validated snapshot; export copies so callers cannot mutate its data."""

    _data: dict[str, Any]

    @property
    def sessions_root(self) -> Path:
        return Path(self._data["sessions_root"])

    def to_dict(self) -> dict[str, Any]:
        return deepcopy(self._data)


def validate_config(value: Any, *, base_dir: Path) -> Configuration:
    fields = {"sessions_root", "display", "monitor", "region", "video", "resources", "storage"}
    if isinstance(value, dict) and "global_region" in value:
        fields.add("global_region")
    data = deepcopy(object_fields(value, fields, "configuração"))
    root = Path(text(data["sessions_root"], "sessions_root"))
    # abspath normalizes relative components without following symlinks.
    data["sessions_root"] = os.path.abspath(base_dir / root)
    validate_root(Path(data["sessions_root"]))
    text(data["display"], "display")

    monitor = object_fields(
        data["monitor"], {"name", "mss_index", "left", "top", "width", "height"}, "monitor"
    )
    text(monitor["name"], "monitor.name")
    integer(monitor["mss_index"], "monitor.mss_index", 1)
    for key in ("left", "top"):
        integer(monitor[key], f"monitor.{key}")
    for key in ("width", "height"):
        integer(monitor[key], f"monitor.{key}", 1)

    region = object_fields(data["region"], {"left", "top", "width", "height"}, "region")
    for key in ("left", "top"):
        integer(region[key], f"region.{key}", 0)
    for key in ("width", "height"):
        integer(region[key], f"region.{key}", 1)
        if region[key] % 2:
            raise ValidationError(f"region.{key}: dimensão par exigida pelo perfil H.264.")
    if (region["left"] + region["width"] > monitor["width"]
            or region["top"] + region["height"] > monitor["height"]):
        raise ValidationError("region: região fora dos limites do monitor.")
    resolved = {
        "left": monitor["left"] + region["left"],
        "top": monitor["top"] + region["top"],
        "width": region["width"], "height": region["height"],
    }
    if "global_region" in data:
        global_region = object_fields(data["global_region"], set(resolved), "global_region")
        for key, number in global_region.items():
            integer(number, f"global_region.{key}")
        if global_region != resolved:
            raise ValidationError("global_region: coordenadas inconsistentes.")
    data["global_region"] = resolved

    video = object_fields(
        data["video"], {"fps", "duration_seconds", "encoder", "preset", "cq"}, "video"
    )
    integer(video["fps"], "video.fps", 1)
    positive_number(video["duration_seconds"], "video.duration_seconds")
    if video["encoder"] != "h264_nvenc" or video["preset"] not in tuple(f"p{i}" for i in range(1, 8)):
        raise ValidationError("video: perfil suportado é h264_nvenc com preset p1 a p7.")
    if not 0 <= integer(video["cq"], "video.cq") <= 51:
        raise ValidationError("video.cq: valor deve estar entre 0 e 51.")
    resources = object_fields(data["resources"], {"sample_interval_seconds"}, "resources")
    positive_number(resources["sample_interval_seconds"], "resources.sample_interval_seconds")
    storage = object_fields(
        data["storage"], {"video_budget_bytes", "reserve_bytes", "min_free_bytes"}, "storage"
    )
    for key, number in storage.items():
        integer(number, f"storage.{key}", 1)
    if storage["min_free_bytes"] < 2 * storage["video_budget_bytes"] + storage["reserve_bytes"]:
        raise ValidationError("storage: orçamento incoerente; min_free_bytes < 2 × vídeo + reserva.")
    return Configuration(data)


def load_config(path: Path) -> Configuration:
    return validate_config(read_json(path), base_dir=path.absolute().parent)
