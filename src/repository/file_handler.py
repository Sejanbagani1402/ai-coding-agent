from pathlib import Path
from typing import Optional
from src.config import Config
from src.errors import FileReadError, FileWriteError


class FileHandler:
    """Handles file reading and writing operations."""
    
    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path)
    
    def read_file(self, file_path: str) -> str:
        """Read the content of a file.
        
        Raises:
            FileReadError: if the file is missing, binary or unreadable.
        """
        full_path = self.repo_path / file_path
        try:
            with open(full_path, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError as e:
            raise FileReadError("File not found", file_path) from e
        except IsADirectoryError as e:
            raise FileReadError("Path is a directory, not a file", file_path) from e
        except UnicodeDecodeError as e:
            raise FileReadError(f"File is not valid UTF-8 text: {e}", file_path) from e
        except OSError as e:
            raise FileReadError(f"Could not read file: {e}", file_path) from e
    
    def try_read_file(self, file_path: str) -> Optional[str]:
        """Read a file, returning None (with a warning) if it cannot be read.
        
        Intended for best-effort scanning where unreadable files are expected
        (binaries, broken symlinks). Use read_file when the content is required.
        """
        try:
            return self.read_file(file_path)
        except FileReadError as e:
            print(f"  [WARN] Skipping file: {e}")
            return None
    
    def write_file(self, file_path: str, content: str) -> None:
        """Write content to a file.
        
        Raises:
            FileWriteError: if the file could not be written.
        """
        full_path = self.repo_path / file_path
        try:
            full_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
        except OSError as e:
            raise FileWriteError(f"Could not write file: {e}", file_path) from e
    
    def file_exists(self, file_path: str) -> bool:
        """Check if a file exists."""
        full_path = self.repo_path / file_path
        return full_path.exists()
    
    def get_file_size(self, file_path: str) -> int:
        """Get the size of a file in bytes."""
        full_path = self.repo_path / file_path
        try:
            return full_path.stat().st_size
        except OSError:
            return 0
    
    def is_file_too_large(self, file_path: str) -> bool:
        """Check if a file exceeds the maximum size limit."""
        return self.get_file_size(file_path) > Config.MAX_FILE_SIZE
