from typing import Optional
from src.config import Config
from src.llm.providers.base import BaseLLMProvider


class OpenAIProvider(BaseLLMProvider):
    """OpenAI API provider."""
    
    def __init__(self):
        try:
            import openai
            if not Config.OPENAI_API_KEY:
                raise ValueError("OpenAI API key not found. Please set OPENAI_API_KEY in your .env file.")
            openai.api_key = Config.OPENAI_API_KEY
            self.client = openai
        except ImportError:
            raise ImportError("OpenAI package not installed. Install with: pip install openai")
    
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
    
    def validate_api_key(self) -> bool:
        """Validate that the API key is configured."""
        return bool(Config.OPENAI_API_KEY)
