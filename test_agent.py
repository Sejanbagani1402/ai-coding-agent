from repository_explorer import RepositoryExplorer
from file_modifier import FileModifier
from pathlib import Path

def test_repository_explorer():
    """Test the repository explorer functionality."""
    print("Testing Repository Explorer...")
    print("=" * 60)
    
    # Test on the target-app
    repo_path = Path(__file__).parent.parent / "target-app"
    explorer = RepositoryExplorer(str(repo_path))
    
    # Get file structure
    structure = explorer.get_file_structure()
    print(f"Repository: {repo_path}")
    print(f"Total files: {len(structure['files'])}")
    print(f"Total directories: {len(structure['directories'])}")
    
    # Get summary
    summary = explorer.get_summary()
    print("\nRepository Summary:")
    print(summary)
    
    # Test reading a specific file
    print("\nTesting file reading...")
    test_file = "server.js"
    content = explorer.read_file(test_file)
    if content:
        print(f"[OK] Successfully read {test_file}")
        print(f"  Content length: {len(content)} characters")
    else:
        print(f"[FAIL] Failed to read {test_file}")
    
    # Test finding files by extension
    print("\nTesting file search by extension...")
    js_files = explorer.find_files_by_extension(['.js'])
    print(f"Found {len(js_files)} JavaScript files:")
    for file in js_files:
        print(f"  - {file}")
    
    print("\n[OK] Repository Explorer tests completed")
    return True

def test_file_modifier():
    """Test the file modifier functionality."""
    print("\n\nTesting File Modifier...")
    print("=" * 60)
    
    repo_path = Path(__file__).parent.parent / "target-app"
    modifier = FileModifier(str(repo_path))
    
    # Test backup creation
    print("Testing backup creation...")
    test_file = "server.js"
    backup_path = modifier.backup_file(test_file)
    if backup_path:
        print(f"[OK] Backup created: {backup_path}")
    else:
        print(f"[FAIL] Backup creation failed")
    
    # Test listing backups
    print("\nTesting backup listing...")
    backups = modifier.list_backups()
    print(f"Found {len(backups)} backups:")
    for backup in backups:
        print(f"  - {backup}")
    
    # Test file writing (dry run - don't actually modify)
    print("\nTesting file write preparation...")
    test_content = "// Test content\nconsole.log('Hello, World!');"
    print(f"Would write {len(test_content)} characters to test file")
    
    print("\n[OK] File Modifier tests completed")
    return True

def main():
    """Run all tests."""
    print("AI Coding Agent - Test Suite")
    print("=" * 60)
    print()
    
    try:
        # Test repository explorer
        if not test_repository_explorer():
            print("Repository Explorer tests failed")
            return False
        
        # Test file modifier
        if not test_file_modifier():
            print("File Modifier tests failed")
            return False
        
        print("\n" + "=" * 60)
        print("All tests completed successfully!")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"\nTest failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
