import os
from pathlib import Path
from typing import Optional
import shutil
from src.config import Config
from src.utils.path_safety import UnsafePathError, resolve_within


class FileModifier:
    """Handles safe file modifications in the repository."""
    
    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path)
        self.backup_dir = self.repo_path / Config.BACKUP_DIR
        self._ensure_backup_dir()
    
    def _safe_path(self, file_path: str) -> Path:
        """Resolve a repository-relative path, refusing to leave the repository."""
        return resolve_within(self.repo_path, file_path)
    
    def _safe_backup_path(self, file_path: str) -> Path:
        """Resolve a backup path, refusing to leave the backup directory."""
        return resolve_within(self.backup_dir, file_path)
    
    def _ensure_backup_dir(self):
        """Create backup directory if it doesn't exist."""
        if not self.backup_dir.exists():
            self.backup_dir.mkdir(parents=True, exist_ok=True)
    
    def backup_file(self, file_path: str) -> Optional[str]:
        """Create a backup of a file before modification."""
        try:
            full_path = self._safe_path(file_path)
            if not full_path.exists():
                return None
            
            backup_path = self._safe_backup_path(file_path)
            backup_path.parent.mkdir(parents=True, exist_ok=True)
            
            shutil.copy2(full_path, backup_path)
            return str(backup_path)
        except UnsafePathError as e:
            print(f"Refusing to back up file outside the repository: {e}")
            return None
        except Exception as e:
            print(f"Error creating backup for {file_path}: {e}")
            return None
    
    def write_file(self, file_path: str, content: str, create_backup: bool = True) -> bool:
        """Write content to a file, optionally creating a backup first."""
        try:
            full_path = self._safe_path(file_path)
            
            # Create backup if requested and file exists
            if create_backup and Config.CREATE_BACKUPS and full_path.exists():
                backup_path = self.backup_file(file_path)
                if backup_path:
                    print(f"[OK] Backup created: {backup_path}")
            
            # Create parent directories if they don't exist
            full_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write the new content
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"[OK] File written: {file_path}")
            return True
        except UnsafePathError as e:
            print(f"Refusing to write file outside the repository: {e}")
            return False
        except Exception as e:
            print(f"Error writing file {file_path}: {e}")
            return False
    
    def restore_backup(self, file_path: str) -> bool:
        """Restore a file from backup."""
        try:
            backup_path = self._safe_backup_path(file_path)
            full_path = self._safe_path(file_path)
            
            if not backup_path.exists():
                print(f"No backup found for {file_path}")
                return False
            
            shutil.copy2(backup_path, full_path)
            print(f"[OK] Restored backup for {file_path}")
            return True
        except UnsafePathError as e:
            print(f"Refusing to restore file outside the repository: {e}")
            return False
        except Exception as e:
            print(f"Error restoring backup for {file_path}: {e}")
            return False
    
    def create_file(self, file_path: str, content: str) -> bool:
        """Create a new file with the given content."""
        return self.write_file(file_path, content, create_backup=False)
    
    def delete_file(self, file_path: str, create_backup: bool = True) -> bool:
        """Delete a file, optionally creating a backup first."""
        try:
            full_path = self._safe_path(file_path)
            
            if not full_path.exists():
                print(f"File does not exist: {file_path}")
                return False
            
            # Create backup if requested
            if create_backup and Config.CREATE_BACKUPS:
                self.backup_file(file_path)
            
            # Delete the file
            full_path.unlink()
            print(f"[OK] File deleted: {file_path}")
            return True
        except UnsafePathError as e:
            print(f"Refusing to delete file outside the repository: {e}")
            return False
        except Exception as e:
            print(f"Error deleting file {file_path}: {e}")
            return False
    
    def list_backups(self) -> list:
        """List all available backups."""
        if not self.backup_dir.exists():
            return []
        
        backups = []
        for root, dirs, files in os.walk(self.backup_dir):
            for file in files:
                backup_path = Path(root) / file
                relative_path = backup_path.relative_to(self.backup_dir)
                backups.append(str(relative_path))
        
        return backups
    
    def clear_backups(self) -> bool:
        """Clear all backups."""
        try:
            if self.backup_dir.exists():
                shutil.rmtree(self.backup_dir)
                self._ensure_backup_dir()
                print("All backups cleared")
                return True
            return True
        except Exception as e:
            print(f"Error clearing backups: {e}")
            return False
