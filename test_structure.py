def test_imports():
    """Test that all modules can be imported correctly."""
    print("Testing Modular Structure Imports...")
    print("=" * 60)
    
    # Add the parent directory to sys.path to allow imports
    from pathlib import Path
    import sys
    script_dir = Path(__file__).parent
    sys.path.insert(0, str(script_dir))
    
    try:
        # Test config import
        from src.config import Config
        print("[OK] Config module imported")
        
        # Test repository module imports
        from src.repository import RepositoryExplorer, FileHandler
        print("[OK] Repository module imported")
        
        # Test LLM module imports
        from src.llm import LLMClient
        from src.llm.providers import BaseLLMProvider, OpenAIProvider, AnthropicProvider, GeminiProvider
        print("[OK] LLM module imported")
        print("[OK] LLM providers imported")
        
        # Test utils module imports
        from src.utils import FileModifier
        print("[OK] Utils module imported")
        
        # Test agent module imports
        from src.agent import AICodingAgent
        print("[OK] Agent module imported")
        
        print("\n" + "=" * 60)
        print("All module imports successful!")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"\n[FAIL] Import failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_structure():
    """Test the folder structure."""
    print("\n\nTesting Folder Structure...")
    print("=" * 60)
    
    from pathlib import Path
    import os
    import sys
    
    # Get the directory where this script is located
    script_dir = Path(__file__).parent
    src_path = script_dir / "src"
    
    expected_dirs = [
        "src",
        "src/agent",
        "src/llm",
        "src/llm/providers",
        "src/repository",
        "src/utils"
    ]
    
    expected_files = [
        "src/__init__.py",
        "src/config.py",
        "src/agent/__init__.py",
        "src/agent/orchestrator.py",
        "src/llm/__init__.py",
        "src/llm/client.py",
        "src/llm/providers/__init__.py",
        "src/llm/providers/base.py",
        "src/llm/providers/openai_provider.py",
        "src/llm/providers/anthropic_provider.py",
        "src/llm/providers/gemini_provider.py",
        "src/repository/__init__.py",
        "src/repository/explorer.py",
        "src/repository/file_handler.py",
        "src/utils/__init__.py",
        "src/utils/file_modifier.py"
    ]
    
    all_present = True
    
    for dir_path in expected_dirs:
        full_path = script_dir / dir_path
        if not full_path.exists():
            print(f"[FAIL] Directory missing: {dir_path}")
            all_present = False
        else:
            print(f"[OK] Directory exists: {dir_path}")
    
    for file_path in expected_files:
        full_path = script_dir / file_path
        if not full_path.exists():
            print(f"[FAIL] File missing: {file_path}")
            all_present = False
        else:
            print(f"[OK] File exists: {file_path}")
    
    if all_present:
        print("\n" + "=" * 60)
        print("Folder structure is correct!")
        print("=" * 60)
        return True
    else:
        print("\n" + "=" * 60)
        print("Folder structure has issues!")
        print("=" * 60)
        return False

def main():
    """Run all structure tests."""
    print("AI Coding Agent - Modular Structure Tests")
    print("=" * 60)
    print()
    
    try:
        # Test imports
        if not test_imports():
            print("Import tests failed")
            return False
        
        # Test structure
        if not test_structure():
            print("Structure tests failed")
            return False
        
        print("\n" + "=" * 60)
        print("All modular structure tests passed!")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"\nTest suite failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
