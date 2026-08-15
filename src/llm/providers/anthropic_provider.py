from typing import Optional
from src.config import Config
from src.errors import ConfigurationError, LLMResponseError, ProviderNotInstalledError
from src.llm.providers.base import BaseLLMProvider


class AnthropicProvider(BaseLLMProvider):
    """Anthropic API provider."""
    
    def __init__(self):
        try:
            import anthropic
        except ImportError as e:
            raise ProviderNotInstalledError(
                "Anthropic package not installed. Install with: pip install anthropic"
            ) from e
        
        if not Config.ANTHROPIC_API_KEY:
            raise ConfigurationError(
                "Anthropic API key not found. Please set ANTHROPIC_API_KEY in your .env file."
            )
        
        self.client = anthropic.Anthropic(api_key=Config.ANTHROPIC_API_KEY)
    
    def generate_response(
        self, 
        prompt: str, 
        system_prompt: Optional[str], 
        model: str, 
        max_tokens: int, 
        temperature: float
    ) -> str:
        """Generate response using Anthropic API."""
        request = {
            "model": model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": [{"role": "user", "content": prompt}],
        }
        if system_prompt:
            request["system"] = system_prompt
        
        response = self.client.messages.create(**request)
        
        if not response.content:
            raise LLMResponseError(
                f"Anthropic returned no content blocks for model {model} "
                f"(stop_reason={response.stop_reason})."
            )
        
        return response.content[0].text
    
    def validate_api_key(self) -> bool:
        """Validate that the API key is configured."""
        return bool(Config.ANTHROPIC_API_KEY)
