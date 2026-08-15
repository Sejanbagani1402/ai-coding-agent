import os
from pathlib import Path
from typing import Iterator, List, Dict, Tuple
import fnmatch
from src.config import Config
from src.utils.fs import file_size


class RepositoryExplorer:
    """Explores and analyzes a codebase repository."""
    
    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path)
        self.ignored_dirs = Config.IGNORED_DIRECTORIES
        self.ignored_files = Config.IGNORED_FILES
        
    def _walk(self) -> Iterator[Tuple[Path, List[str], List[str]]]:
        """Walk the repository, skipping ignored directories."""
        for root, dirs, files in os.walk(self.repo_path):
            dirs[:] = [d for d in dirs if d not in self.ignored_dirs]
            yield Path(root), dirs, files

    def _iter_files(self) -> Iterator[Tuple[str, Path]]:
        """Iterate over the repository files as (filename, absolute path) pairs."""
        for root, _dirs, files in self._walk():
            for file in files:
                yield file, root / file

    def _relative(self, full_path: Path) -> str:
        """Get a path relative to the repository root."""
        return str(full_path.relative_to(self.repo_path))

    def get_file_structure(self) -> Dict:
        """Get the complete file structure of the repository."""
        structure = {
            "root": str(self.repo_path),
            "files": [],
            "directories": []
        }
        
        for root, dirs, files in self._walk():
            for file in files:
                if not self._is_ignored(file):
                    file_path = root / file
                    structure["files"].append({
                        "path": self._relative(file_path),
                        "absolute_path": str(file_path),
                        "extension": file_path.suffix,
                        "size": file_path.stat().st_size
                    })
            
            for dir_name in dirs:
                structure["directories"].append(self._relative(root / dir_name))
        
        return structure
    
    def find_files_by_extension(self, extensions: List[str]) -> List[str]:
        """Find all files with given extensions."""
        return [
            self._relative(full_path)
            for file, full_path in self._iter_files()
            if any(file.endswith(ext) for ext in extensions)
        ]
    
    def find_files_by_pattern(self, pattern: str) -> List[str]:
        """Find files matching a glob pattern."""
        return [
            self._relative(full_path)
            for file, full_path in self._iter_files()
            if fnmatch.fnmatch(file, pattern)
        ]
    
    def get_file_info(self, file_path: str) -> Dict:
        """Get detailed information about a specific file."""
        full_path = self.repo_path / file_path
        if not full_path.exists():
            return {}
        
        return {
            "path": str(full_path),
            "size": file_size(full_path),
            "extension": full_path.suffix,
            "is_file": full_path.is_file(),
            "is_directory": full_path.is_dir()
        }
    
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
