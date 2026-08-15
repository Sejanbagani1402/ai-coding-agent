from typing import Optional
from src.llm.providers.base import BaseLLMProvider


class AnthropicProvider(BaseLLMProvider):
    """Anthropic API provider."""

    provider_name = "anthropic"
    package_module = "anthropic"
    package_install_name = "anthropic"

    def __init__(self):
        anthropic = self._import_package()
        self.client = anthropic.Anthropic(api_key=self._require_api_key())
    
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
            "messages": [{"role": "user", "content": prompt}]
        }
        if system_prompt:
            request["system"] = system_prompt

        response = self.client.messages.create(**request)

        return response.content[0].text
