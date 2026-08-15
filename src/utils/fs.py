"""Filesystem helpers shared by the repository and file modification layers."""

from pathlib import Path
from typing import Optional

ENCODING = "utf-8"


def read_text(full_path: Path, label: Optional[str] = None) -> Optional[str]:
    """Read a text file, returning None and reporting the error on failure."""
    try:
        with open(full_path, "r", encoding=ENCODING) as f:
            return f.read()
    except Exception as e:
        print(f"Error reading file {label or full_path}: {e}")
        return None


def write_text(full_path: Path, content: str, label: Optional[str] = None) -> bool:
    """Write a text file, creating parent directories, and report errors."""
    try:
        full_path.parent.mkdir(parents=True, exist_ok=True)
        with open(full_path, "w", encoding=ENCODING) as f:
            f.write(content)
        return True
    except Exception as e:
        print(f"Error writing file {label or full_path}: {e}")
        return False


def file_size(full_path: Path) -> int:
    """Get the size of a file in bytes, or 0 if it does not exist."""
    if full_path.exists():
        return full_path.stat().st_size
    return 0
