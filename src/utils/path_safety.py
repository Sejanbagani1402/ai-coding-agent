"""Path containment helpers for confining file operations to a base directory."""

from pathlib import Path
from typing import Union


class UnsafePathError(ValueError):
    """Raised when a path escapes the directory it must stay inside."""


def resolve_within(base: Union[str, Path], candidate: Union[str, Path]) -> Path:
    """Resolve ``candidate`` relative to ``base`` and ensure it stays inside it.

    Absolute paths, ``..`` segments and symlinks pointing outside ``base`` are
    rejected.
    """
    candidate_path = Path(candidate)
    if candidate_path.is_absolute() or candidate_path.drive or candidate_path.root:
        raise UnsafePathError(f"Absolute paths are not allowed: {candidate}")

    base_path = Path(base).resolve()
    resolved = (base_path / candidate_path).resolve()

    if resolved != base_path and base_path not in resolved.parents:
        raise UnsafePathError(f"Path escapes the repository root: {candidate}")

    return resolved


def is_within(base: Union[str, Path], candidate: Union[str, Path]) -> bool:
    """Return True if ``candidate`` safely resolves inside ``base``."""
    try:
        resolve_within(base, candidate)
    except UnsafePathError:
        return False
    return True
