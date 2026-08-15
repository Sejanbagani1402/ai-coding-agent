import os
from pathlib import Path
from typing import Optional
import shutil
from src.config import Config
from src.errors import BackupError, FileWriteError


class FileModifier:
    """Handles safe file modifications in the repository."""
    
    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path)
        self.backup_dir = self.repo_path / Config.BACKUP_DIR
        self._ensure_backup_dir()
    
    def _ensure_backup_dir(self):
        """Create backup directory if it doesn't exist."""
        try:
            self.backup_dir.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            raise BackupError(f"Could not create backup directory: {e}", str(self.backup_dir)) from e
    
    def backup_file(self, file_path: str) -> Optional[str]:
        """Create a backup of a file before modification.
        
        Returns None if the file does not exist (nothing to back up).
        
        Raises:
            BackupError: if the file exists but could not be copied.
        """
        full_path = self.repo_path / file_path
        if not full_path.exists():
            return None
        
        backup_path = self.backup_dir / file_path
        try:
            backup_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(full_path, backup_path)
        except OSError as e:
            raise BackupError(f"Could not create backup: {e}", file_path) from e
        
        return str(backup_path)
    
    def write_file(self, file_path: str, content: str, create_backup: bool = True) -> None:
        """Write content to a file, creating a backup first when enabled.
        
        A failing backup aborts the write so the original file is never lost.
        
        Raises:
            BackupError: if the backup could not be created.
            FileWriteError: if the file could not be written.
        """
        full_path = self.repo_path / file_path
        
        if create_backup and Config.CREATE_BACKUPS and full_path.exists():
            backup_path = self.backup_file(file_path)
            print(f"[OK] Backup created: {backup_path}")
        
        try:
            full_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
        except OSError as e:
            raise FileWriteError(f"Could not write file: {e}", file_path) from e
        
        print(f"[OK] File written: {file_path}")
    
    def restore_backup(self, file_path: str) -> None:
        """Restore a file from backup.
        
        Raises:
            BackupError: if no backup exists or it could not be restored.
        """
        backup_path = self.backup_dir / file_path
        full_path = self.repo_path / file_path
        
        if not backup_path.exists():
            raise BackupError("No backup found", file_path)
        
        try:
            shutil.copy2(backup_path, full_path)
        except OSError as e:
            raise BackupError(f"Could not restore backup: {e}", file_path) from e
        
        print(f"[OK] Restored backup for {file_path}")
    
    def create_file(self, file_path: str, content: str) -> None:
        """Create a new file with the given content."""
        self.write_file(file_path, content, create_backup=False)
    
    def delete_file(self, file_path: str, create_backup: bool = True) -> None:
        """Delete a file, creating a backup first when enabled.
        
        Raises:
            BackupError: if the backup could not be created.
            FileWriteError: if the file is missing or could not be deleted.
        """
        full_path = self.repo_path / file_path
        
        if not full_path.exists():
            raise FileWriteError("Cannot delete file that does not exist", file_path)
        
        if create_backup and Config.CREATE_BACKUPS:
            self.backup_file(file_path)
        
        try:
            full_path.unlink()
        except OSError as e:
            raise FileWriteError(f"Could not delete file: {e}", file_path) from e
        
        print(f"[OK] File deleted: {file_path}")
    
    def list_backups(self) -> list:
        """List all available backups."""
        if not self.backup_dir.exists():
            return []
        
        backups = []
        for root, dirs, files in os.walk(self.backup_dir, onerror=self._on_walk_error):
            for file in files:
                backup_path = Path(root) / file
                relative_path = backup_path.relative_to(self.backup_dir)
                backups.append(str(relative_path))
        
        return backups
    
    def clear_backups(self) -> None:
        """Clear all backups.
        
        Raises:
            BackupError: if the backup directory could not be removed.
        """
        if not self.backup_dir.exists():
            return
        
        try:
            shutil.rmtree(self.backup_dir)
        except OSError as e:
            raise BackupError(f"Could not clear backups: {e}", str(self.backup_dir)) from e
        
        self._ensure_backup_dir()
        print("All backups cleared")
    
    @staticmethod
    def _on_walk_error(error: OSError):
        """Surface directory traversal errors instead of ignoring them."""
        raise BackupError(f"Could not list backups: {error}", str(error.filename))
