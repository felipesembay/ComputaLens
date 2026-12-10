"""Filesystem checks shared by configuration and session storage."""

import os
from pathlib import Path

from .errors import ValidationError


def path_argument(value: str | Path) -> Path:
    """Validate raw text before Path can turn an empty string into '.'."""
    raw = os.fspath(value)
    if not raw.strip() or "\x00" in raw:
        raise ValidationError("caminho: texto não vazio e sem caractere nulo obrigatório.")
    # Surrounding spaces can be legitimate filename bytes; never strip them.
    return Path(raw)


def reject_symlinks(path: Path) -> None:
    """Reject symlinks in existing components, including dangling links."""
    path_argument(path)
    for component in (*reversed(path.parents), path):
        if component.is_symlink():
            raise ValidationError("caminho: links simbólicos não são permitidos no armazenamento.")


def validate_directory_ancestors(path: Path) -> None:
    for component in path.parents:
        if component.exists() and not component.is_dir():
            raise ValidationError("caminho: ancestral existente não é um diretório.")


def validate_root(path: Path) -> None:
    reject_symlinks(path)
    validate_directory_ancestors(path)
    if path.exists() and not path.is_dir():
        raise ValidationError("raiz de sessões: componente existente não é um diretório.")


def normalize_root(value: str | Path, *, base_dir: Path | None = None) -> Path:
    """Normalize lexically, never resolving symlinks or hiding unsafe ancestors."""
    path = path_argument(value)
    if not path.is_absolute():
        path = (base_dir if base_dir is not None else Path.cwd()) / path
    # Check the original traversal first: abspath would erase 'link/..'.
    validate_root(path)
    normalized = os.path.abspath(path)
    # Ubuntu/Linux roots have a single leading separator, including '//'.
    result = Path("/" + normalized.lstrip("/"))
    validate_root(result)
    return result
