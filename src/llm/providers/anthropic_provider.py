from typing import Optional
from src.config import Config
from src.llm.providers.base import BaseLLMProvider


class AnthropicProvider(BaseLLMProvider):
    """Anthropic API provider."""
    
    def __init__(self):
        try:
            import anthropic
            if not Config.ANTHROPIC_API_KEY:
                raise ValueError("Anthropic API key not found. Please set ANTHROPIC_API_KEY in your .env file.")
            self.client = anthropic.Anthropic(api_key=Config.ANTHROPIC_API_KEY)
        except ImportError:
            raise ImportError("Anthropic package not installed. Install with: pip install anthropic")
    
    def generate_response(
        self, 
        prompt: str, 
        system_prompt: Optional[str], 
        model: str, 
        max_tokens: int, 
        temperature: float
    ) -> str:
        """Generate response using Anthropic API."""
        if system_prompt:
            response = self.client.messages.create(
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_prompt,
                messages=[{"role": "user", "content": prompt}]
            )
        else:
            response = self.client.messages.create(
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
                messages=[{"role": "user", "content": prompt}]
            )
        
        return response.content[0].text
    
    def validate_api_key(self) -> bool:
        """Validate that the API key is configured."""
        return bool(Config.ANTHROPIC_API_KEY)
