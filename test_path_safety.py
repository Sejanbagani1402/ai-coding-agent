"""Tests for path containment and sensitive-file filtering."""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.repository import FileHandler, RepositoryExplorer
from src.utils import FileModifier
from src.utils.path_safety import UnsafePathError, is_within, resolve_within


def test_resolve_within_rejects_escapes():
    with tempfile.TemporaryDirectory() as repo:
        assert resolve_within(repo, "src/app.py") == Path(repo).resolve() / "src/app.py"

        for bad in ["../outside.txt", "src/../../outside.txt", "/etc/passwd"]:
            try:
                resolve_within(repo, bad)
            except UnsafePathError:
                continue
            raise AssertionError(f"expected rejection for {bad}")

        assert not is_within(repo, "/etc/passwd")
    print("[OK] resolve_within rejects traversal and absolute paths")


def test_file_handler_confined_to_repo():
    with tempfile.TemporaryDirectory() as parent:
        repo = Path(parent) / "repo"
        repo.mkdir()
        secret = Path(parent) / "outside.txt"
        secret.write_text("top secret")

        handler = FileHandler(str(repo))
        assert handler.read_file("../outside.txt") is None
        assert handler.read_file(str(secret)) is None
        assert handler.write_file("../escaped.txt", "x") is False
        assert not (Path(parent) / "escaped.txt").exists()

        assert handler.write_file("nested/ok.txt", "x") is True
        assert handler.read_file("nested/ok.txt") == "x"
    print("[OK] FileHandler stays inside the repository")


def test_file_modifier_confined_to_repo():
    with tempfile.TemporaryDirectory() as parent:
        repo = Path(parent) / "repo"
        repo.mkdir()
        victim = Path(parent) / "victim.txt"
        victim.write_text("original")

        modifier = FileModifier(str(repo))
        assert modifier.write_file("../victim.txt", "pwned") is False
        assert victim.read_text() == "original"
        assert modifier.delete_file("../victim.txt") is False
        assert victim.exists()
    print("[OK] FileModifier stays inside the repository")


def test_sensitive_files_excluded():
    with tempfile.TemporaryDirectory() as repo:
        (Path(repo) / ".env").write_text("ANTHROPIC_API_KEY=sk-test")
        (Path(repo) / "app.py").write_text("print('hi')")

        explorer = RepositoryExplorer(repo)
        listed = {f["path"] for f in explorer.get_file_structure()["files"]}
        assert ".env" not in listed
        assert "app.py" in listed
        assert explorer.is_sensitive("config/id_rsa")
        assert not explorer.is_sensitive("src/main.py")
    print("[OK] Sensitive files are excluded from exploration")


if __name__ == "__main__":
    test_resolve_within_rejects_escapes()
    test_file_handler_confined_to_repo()
    test_file_modifier_confined_to_repo()
    test_sensitive_files_excluded()
    print("\nAll path safety tests passed")
