from typing import Optional
from src.config import Config
from src.llm.providers.base import BaseLLMProvider


class GeminiProvider(BaseLLMProvider):
    """Google Gemini API provider."""
    
    def __init__(self):
        try:
            import google.generativeai as genai
            if not Config.GEMINI_API_KEY:
                raise ValueError("Gemini API key not found. Please set GEMINI_API_KEY in your .env file.")
            genai.configure(api_key=Config.GEMINI_API_KEY)
            self.genai = genai
        except ImportError:
            raise ImportError("Google Generative AI package not installed. Install with: pip install google-generativeai")
    
    def generate_response(
        self, 
        prompt: str, 
        system_prompt: Optional[str], 
        model: str, 
        max_tokens: int, 
        temperature: float
    ) -> str:
        """Generate response using Google Gemini API."""
        # Combine system prompt and user prompt for Gemini
        full_prompt = prompt
        if system_prompt:
            full_prompt = f"{system_prompt}\n\n{prompt}"
        
        # Create the model
        gemini_model = self.genai.GenerativeModel(model)
        
        try:
            response = gemini_model.generate_content(
                full_prompt,
                generation_config=self.genai.types.GenerationConfig(
                    max_output_tokens=max_tokens,
                    temperature=temperature
                )
            )
        except AttributeError:
            # Fallback for different API versions
            response = gemini_model.generate_content(
                full_prompt,
                generation_config={
                    "max_output_tokens": max_tokens,
                    "temperature": temperature
                }
            )
        
        return response.text
    
    def validate_api_key(self) -> bool:
        """Validate that the API key is configured."""
        return bool(Config.GEMINI_API_KEY)
