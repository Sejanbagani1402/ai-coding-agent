import os
from pathlib import Path
from typing import List, Dict
import fnmatch
from src.config import Config
from src.utils.path_safety import UnsafePathError, resolve_within


class RepositoryExplorer:
    """Explores and analyzes a codebase repository."""
    
    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path)
        self.ignored_dirs = Config.IGNORED_DIRECTORIES
        self.ignored_files = Config.IGNORED_FILES
        self.sensitive_files = Config.SENSITIVE_FILE_PATTERNS
        
    def get_file_structure(self) -> Dict:
        """Get the complete file structure of the repository."""
        structure = {
            "root": str(self.repo_path),
            "files": [],
            "directories": []
        }
        
        for root, dirs, files in os.walk(self.repo_path):
            # Filter out ignored directories
            dirs[:] = [d for d in dirs if d not in self.ignored_dirs]
            
            relative_root = Path(root).relative_to(self.repo_path)
            
            for file in files:
                if not self._is_ignored(file):
                    file_path = Path(root) / file
                    relative_path = file_path.relative_to(self.repo_path)
                    structure["files"].append({
                        "path": str(relative_path),
                        "absolute_path": str(file_path),
                        "extension": file_path.suffix,
                        "size": file_path.stat().st_size
                    })
            
            for dir_name in dirs:
                dir_path = Path(root) / dir_name
                relative_path = dir_path.relative_to(self.repo_path)
                structure["directories"].append(str(relative_path))
        
        return structure
    
    def find_files_by_extension(self, extensions: List[str]) -> List[str]:
        """Find all files with given extensions."""
        matched_files = []
        for root, dirs, files in os.walk(self.repo_path):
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
        for root, dirs, files in os.walk(self.repo_path):
            dirs[:] = [d for d in dirs if d not in self.ignored_dirs]
            
            for file in files:
                if fnmatch.fnmatch(file, pattern):
                    file_path = Path(root) / file
                    relative_path = file_path.relative_to(self.repo_path)
                    matched_files.append(str(relative_path))
        
        return matched_files
    
    def get_file_info(self, file_path: str) -> Dict:
        """Get detailed information about a specific file."""
        try:
            full_path = resolve_within(self.repo_path, file_path)
        except UnsafePathError as e:
            print(f"Refusing to inspect file outside the repository: {e}")
            return {}
        if not full_path.exists():
            return {}
        
        return {
            "path": str(full_path),
            "size": full_path.stat().st_size,
            "extension": full_path.suffix,
            "is_file": full_path.is_file(),
            "is_directory": full_path.is_dir()
        }
    
    def _is_ignored(self, filename: str) -> bool:
        """Check if a file should be ignored."""
        for pattern in self.ignored_files:
            if fnmatch.fnmatch(filename, pattern):
                return True
        return self.is_sensitive(filename)
    
    def is_sensitive(self, file_path: str) -> bool:
        """Check if a file is likely to contain credentials."""
        filename = Path(file_path).name
        return any(
            fnmatch.fnmatch(filename, pattern) or fnmatch.fnmatch(filename.lower(), pattern)
            for pattern in self.sensitive_files
        )
    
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
