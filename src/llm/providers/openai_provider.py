from typing import Optional
from src.config import Config
from src.errors import ConfigurationError, LLMResponseError, ProviderNotInstalledError
from src.llm.providers.base import BaseLLMProvider


class OpenAIProvider(BaseLLMProvider):
    """OpenAI API provider."""
    
    def __init__(self):
        try:
            import openai
        except ImportError as e:
            raise ProviderNotInstalledError(
                "OpenAI package not installed. Install with: pip install openai"
            ) from e
        
        if not Config.OPENAI_API_KEY:
            raise ConfigurationError(
                "OpenAI API key not found. Please set OPENAI_API_KEY in your .env file."
            )
        
        openai.api_key = Config.OPENAI_API_KEY
        self.client = openai
    
    def generate_response(
        self, 
        prompt: str, 
        system_prompt: Optional[str], 
        model: str, 
        max_tokens: int, 
        temperature: float
    ) -> str:
        """Generate response using OpenAI API."""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        response = self.client.chat.completions.create(
            model=model,
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature
        )
        
        if not response.choices:
            raise LLMResponseError(f"OpenAI returned no choices for model {model}.")
        
        choice = response.choices[0]
        if choice.message.content is None:
            raise LLMResponseError(
                f"OpenAI returned an empty message for model {model} "
                f"(finish_reason={choice.finish_reason})."
            )
        
        return choice.message.content
    
    def validate_api_key(self) -> bool:
        """Validate that the API key is configured."""
        return bool(Config.OPENAI_API_KEY)
