from typing import Optional
from src.llm.providers.base import BaseLLMProvider


class OpenAIProvider(BaseLLMProvider):
    """OpenAI API provider."""

    provider_name = "openai"
    package_module = "openai"
    package_install_name = "openai"

    def __init__(self):
        openai = self._import_package()
        openai.api_key = self._require_api_key()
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
        
        return response.choices[0].message.content
