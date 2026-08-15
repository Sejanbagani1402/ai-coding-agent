from pathlib import Path
from typing import Optional
from src.config import Config
from src.utils.path_safety import UnsafePathError, resolve_within


class FileHandler:
    """Handles file reading and writing operations."""
    
    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path)
    
    def _safe_path(self, file_path: str) -> Path:
        """Resolve a repository-relative path, refusing to leave the repository."""
        return resolve_within(self.repo_path, file_path)
    
    def read_file(self, file_path: str) -> Optional[str]:
        """Read the content of a file."""
        try:
            full_path = self._safe_path(file_path)
            with open(full_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnsafePathError as e:
            print(f"Refusing to read file outside the repository: {e}")
            return None
        except Exception as e:
            print(f"Error reading file {file_path}: {e}")
            return None
    
    def write_file(self, file_path: str, content: str) -> bool:
        """Write content to a file."""
        try:
            full_path = self._safe_path(file_path)
            full_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return True
        except UnsafePathError as e:
            print(f"Refusing to write file outside the repository: {e}")
            return False
        except Exception as e:
            print(f"Error writing file {file_path}: {e}")
            return False
    
    def file_exists(self, file_path: str) -> bool:
        """Check if a file exists."""
        try:
            return self._safe_path(file_path).exists()
        except UnsafePathError:
            return False
    
    def get_file_size(self, file_path: str) -> int:
        """Get the size of a file in bytes."""
        try:
            full_path = self._safe_path(file_path)
        except UnsafePathError:
            return 0
        if full_path.exists():
            return full_path.stat().st_size
        return 0
    
    def is_file_too_large(self, file_path: str) -> bool:
        """Check if a file exceeds the maximum size limit."""
        return self.get_file_size(file_path) > Config.MAX_FILE_SIZE
