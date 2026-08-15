from pathlib import Path
from typing import Optional
from src.config import Config
from src.utils.fs import file_size, read_text, write_text


class FileHandler:
    """Handles file reading and writing operations."""
    
    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path)
    
    def read_file(self, file_path: str) -> Optional[str]:
        """Read the content of a file."""
        return read_text(self.repo_path / file_path, file_path)
    
    def write_file(self, file_path: str, content: str) -> bool:
        """Write content to a file."""
        return write_text(self.repo_path / file_path, content, file_path)
    
    def file_exists(self, file_path: str) -> bool:
        """Check if a file exists."""
        full_path = self.repo_path / file_path
        return full_path.exists()
    
    def get_file_size(self, file_path: str) -> int:
        """Get the size of a file in bytes."""
        return file_size(self.repo_path / file_path)
    
    def is_file_too_large(self, file_path: str) -> bool:
        """Check if a file exceeds the maximum size limit."""
        return self.get_file_size(file_path) > Config.MAX_FILE_SIZE
