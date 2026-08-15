import os
from pathlib import Path
from typing import List, Dict
import fnmatch
from src.config import Config
from src.errors import FileReadError


class RepositoryExplorer:
    """Explores and analyzes a codebase repository."""
    
    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path)
        self.ignored_dirs = Config.IGNORED_DIRECTORIES
        self.ignored_files = Config.IGNORED_FILES
        
    def get_file_structure(self) -> Dict:
        """Get the complete file structure of the repository."""
        structure = {
            "root": str(self.repo_path),
            "files": [],
            "directories": []
        }
        
        for root, dirs, files in os.walk(self.repo_path, onerror=self._on_walk_error):
            # Filter out ignored directories
            dirs[:] = [d for d in dirs if d not in self.ignored_dirs]
            
            for file in files:
                if not self._is_ignored(file):
                    file_path = Path(root) / file
                    relative_path = file_path.relative_to(self.repo_path)
                    try:
                        size = file_path.stat().st_size
                    except OSError as e:
                        # Broken symlinks and unreadable entries are skipped,
                        # but never silently.
                        print(f"  [WARN] Skipping {relative_path}: {e}")
                        continue
                    structure["files"].append({
                        "path": str(relative_path),
                        "absolute_path": str(file_path),
                        "extension": file_path.suffix,
                        "size": size
                    })
            
            for dir_name in dirs:
                dir_path = Path(root) / dir_name
                relative_path = dir_path.relative_to(self.repo_path)
                structure["directories"].append(str(relative_path))
        
        return structure
    
    def find_files_by_extension(self, extensions: List[str]) -> List[str]:
        """Find all files with given extensions."""
        matched_files = []
        for root, dirs, files in os.walk(self.repo_path, onerror=self._on_walk_error):
            dirs[:] = [d for d in dirs if d not in self.ignored_dirs]
            
            for file in files:
                if any(file.endswith(ext) for ext in extensions):
                    file_path = Path(root) / file
                    relative_path = file_path.relative_to(self.repo_path)
                    matched_files.append(str(relative_path))
        
        return matched_files
    
    def find_files_by_pattern(self, pattern: str) -> List[str]:
        """Find files matching a glob pattern."""
        matched_files = []
        for root, dirs, files in os.walk(self.repo_path, onerror=self._on_walk_error):
            dirs[:] = [d for d in dirs if d not in self.ignored_dirs]
            
            for file in files:
                if fnmatch.fnmatch(file, pattern):
                    file_path = Path(root) / file
                    relative_path = file_path.relative_to(self.repo_path)
                    matched_files.append(str(relative_path))
        
        return matched_files
    
    def get_file_info(self, file_path: str) -> Dict:
        """Get detailed information about a specific file.
        
        Returns an empty dict if the file does not exist.
        
        Raises:
            FileReadError: if the file exists but cannot be inspected.
        """
        full_path = self.repo_path / file_path
        if not full_path.exists():
            return {}
        
        try:
            size = full_path.stat().st_size
        except OSError as e:
            raise FileReadError(f"Could not stat file: {e}", file_path) from e
        
        return {
            "path": str(full_path),
            "size": size,
            "extension": full_path.suffix,
            "is_file": full_path.is_file(),
            "is_directory": full_path.is_dir()
        }
    
    @staticmethod
    def _on_walk_error(error: OSError):
        """Report directory traversal errors instead of ignoring them."""
        print(f"  [WARN] Could not scan {error.filename}: {error}")
    
    def _is_ignored(self, filename: str) -> bool:
        """Check if a file should be ignored."""
        for pattern in self.ignored_files:
            if fnmatch.fnmatch(filename, pattern):
                return True
        return False
    
    def get_summary(self) -> str:
        """Get a summary of the repository structure."""
        structure = self.get_file_structure()
        
        # Count by extension
        ext_counts = {}
        for file_info in structure["files"]:
            ext = file_info["extension"] or "no_extension"
            ext_counts[ext] = ext_counts.get(ext, 0) + 1
        
        summary = f"Repository: {self.repo_path}\n"
        summary += f"Total files: {len(structure['files'])}\n"
        summary += f"Total directories: {len(structure['directories'])}\n"
        summary += "\nFile types:\n"
        for ext, count in sorted(ext_counts.items()):
            summary += f"  {ext}: {count}\n"
        
        return summary
