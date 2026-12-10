"""Filesystem checks shared by configuration and session storage."""

from pathlib import Path

from .errors import ValidationError


def reject_symlinks(path: Path) -> None:
    """Reject symlinks in existing components, including dangling links."""
    for component in (*reversed(path.parents), path):
        if component.is_symlink():
            raise ValidationError("caminho: links simbólicos não são permitidos no armazenamento.")


def validate_root(path: Path) -> None:
    reject_symlinks(path)
    for component in (*reversed(path.parents), path):
        if component.exists() and not component.is_dir():
            raise ValidationError("raiz de sessões: componente existente não é um diretório.")
