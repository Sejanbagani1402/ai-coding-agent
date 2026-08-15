import importlib
from abc import ABC, abstractmethod
from typing import Any, ClassVar, Optional

from src.config import Config


class BaseLLMProvider(ABC):
    """Abstract base class for LLM providers."""

    # Provider identity and packaging metadata used by the shared setup helpers
    provider_name: ClassVar[str] = ""
    package_module: ClassVar[str] = ""
    package_install_name: ClassVar[str] = ""

    @property
    def display_name(self) -> str:
        """Human readable provider name used in error messages."""
        return Config.get_provider_display_name(self.provider_name)

    def _import_package(self) -> Any:
        """Import the provider SDK, raising a helpful error when it is missing."""
        try:
            return importlib.import_module(self.package_module)
        except ImportError:
            raise ImportError(
                f"{self.display_name} package not installed. "
                f"Install with: pip install {self.package_install_name}"
            )

    def _require_api_key(self) -> str:
        """Return the configured API key, raising an error when it is missing."""
        api_key = Config.get_api_key(self.provider_name)
        if not api_key:
            env_var = Config.get_api_key_env_var(self.provider_name)
            raise ValueError(
                f"{self.display_name} API key not found. "
                f"Please set {env_var} in your .env file."
            )
        return api_key

    def validate_api_key(self) -> bool:
        """Validate that the API key is configured."""
        return bool(Config.get_api_key(self.provider_name))

    @abstractmethod
    def generate_response(
        self, 
        prompt: str, 
        system_prompt: Optional[str], 
        model: str, 
        max_tokens: int, 
        temperature: float
    ) -> str:
        """Generate a response from the LLM."""
        pass
