import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Centralized configuration management."""
    
    # LLM Provider Selection
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "anthropic")
    
    # API Keys
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    
    # Model Configurations with different cost tiers
    MODELS = {
        "openai": {
            "high": "gpt-5.4",
            "medium": "gpt-5.4-mini",
            "low": "gpt-5.4-nano"
        },
        "anthropic": {
            "high": "claude-opus-4-8",
            "medium": "claude-sonnet-5",
            "low": "claude-haiku-4-5-20251001"
        },
        "gemini": {
            "high": "gemini-3.1-pro-preview",
            "medium": "gemini-3.6-flash",
            "low": "gemini-3.5-flash-lite"
        }
    }
    
    # Default model tier (start with medium for better cost management)
    DEFAULT_TIER = os.getenv("MODEL_TIER", "medium")
    
    # LLM Generation Parameters
    MAX_TOKENS = 4096
    TEMPERATURE = 0.3
    
    # Repository Exploration Settings
    IGNORED_DIRECTORIES = {'.git', 'node_modules', '__pycache__', '.venv', 
                          'venv', 'dist', 'build', '.ai_agent_backups'}
    IGNORED_FILES = {'.gitignore', '.DS_Store', '*.pyc', '*.pyo'}
    
    # Files that commonly carry credentials and must never be read into prompts
    # sent to third-party LLM providers.
    SENSITIVE_FILE_PATTERNS = {
        '.env', '.env.*', '*.env', '.envrc',
        '*.pem', '*.key', '*.p12', '*.pfx', '*.keystore', '*.jks',
        'id_rsa', 'id_dsa', 'id_ecdsa', 'id_ed25519',
        '.npmrc', '.pypirc', '.netrc', '_netrc', '.htpasswd',
        'credentials', 'credentials.json', 'service-account*.json',
        'secrets.*', '*secret*.json', '*.kdbx'
    }
    MAX_FILE_SIZE = 100000  # 100KB
    PRIORITY_EXTENSIONS = ['.js', '.ts', '.py', '.java', '.go', '.rs']
    
    # File Modification Settings
    BACKUP_DIR = ".ai_agent_backups"
    CREATE_BACKUPS = True
