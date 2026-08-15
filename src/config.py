import os
from typing import Optional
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

    # Per provider API key and the environment variable it comes from
    API_KEYS = {
        "openai": OPENAI_API_KEY,
        "anthropic": ANTHROPIC_API_KEY,
        "gemini": GEMINI_API_KEY
    }
    API_KEY_ENV_VARS = {
        "openai": "OPENAI_API_KEY",
        "anthropic": "ANTHROPIC_API_KEY",
        "gemini": "GEMINI_API_KEY"
    }
    PROVIDER_DISPLAY_NAMES = {
        "openai": "OpenAI",
        "anthropic": "Anthropic",
        "gemini": "Gemini"
    }
    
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
    MAX_FILE_SIZE = 100000  # 100KB
    PRIORITY_EXTENSIONS = ['.js', '.ts', '.py', '.java', '.go', '.rs']
    
    # File Modification Settings
    BACKUP_DIR = ".ai_agent_backups"
    CREATE_BACKUPS = True

    @classmethod
    def get_api_key(cls, provider: str) -> Optional[str]:
        """Get the configured API key for a provider."""
        return cls.API_KEYS.get(provider)

    @classmethod
    def get_api_key_env_var(cls, provider: str) -> Optional[str]:
        """Get the name of the environment variable holding a provider's API key."""
        return cls.API_KEY_ENV_VARS.get(provider)

    @classmethod
    def get_provider_display_name(cls, provider: str) -> str:
        """Get the human readable name of a provider."""
        return cls.PROVIDER_DISPLAY_NAMES.get(provider, provider)
