"""Strict JSON parsing shared by configuration and manifest readers."""

import json
from pathlib import Path
from typing import Any

from .errors import ValidationError


def _object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValidationError("JSON contém chave duplicada.")
        result[key] = value
    return result


def _constant(value: str) -> None:
    raise ValidationError("JSON contém número não finito.")


def read_json(path: Path) -> Any:
    """Read UTF-8 JSON, rejecting duplicate keys and nonstandard constants."""
    try:
        return json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
        )
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise ValidationError("JSON inválido ou não codificado em UTF-8.") from exc
