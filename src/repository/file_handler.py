from pathlib import Path
from typing import Optional
from src.config import Config


class FileHandler:
    """Handles file reading and writing operations."""
    
    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path)
    
    def read_file(self, file_path: str) -> Optional[str]:
        """Read the content of a file."""
        try:
            full_path = self.repo_path / file_path
            with open(full_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"Error reading file {file_path}: {e}")
            return None
    
    def write_file(self, file_path: str, content: str) -> bool:
        """Write content to a file."""
        try:
            full_path = self.repo_path / file_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return True
        except Exception as e:
            print(f"Error writing file {file_path}: {e}")
            return False
    
    def file_exists(self, file_path: str) -> bool:
        """Check if a file exists."""
        full_path = self.repo_path / file_path
        return full_path.exists()
    
    def get_file_size(self, file_path: str) -> int:
        """Get the size of a file in bytes."""
        full_path = self.repo_path / file_path
        if full_path.exists():
            return full_path.stat().st_size
        return 0
    
    def is_file_too_large(self, file_path: str) -> bool:
        """Check if a file exceeds the maximum size limit."""
        return self.get_file_size(file_path) > Config.MAX_FILE_SIZE
