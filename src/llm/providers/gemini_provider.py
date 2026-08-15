from typing import Optional
from src.config import Config
from src.errors import ConfigurationError, LLMResponseError, ProviderNotInstalledError
from src.llm.providers.base import BaseLLMProvider


class GeminiProvider(BaseLLMProvider):
    """Google Gemini API provider."""
    
    def __init__(self):
        try:
            import google.generativeai as genai
        except ImportError as e:
            raise ProviderNotInstalledError(
                "Google Generative AI package not installed. "
                "Install with: pip install google-generativeai"
            ) from e
        
        if not Config.GEMINI_API_KEY:
            raise ConfigurationError(
                "Gemini API key not found. Please set GEMINI_API_KEY in your .env file."
            )
        
        genai.configure(api_key=Config.GEMINI_API_KEY)
        self.genai = genai
    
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
        
        gemini_model = self.genai.GenerativeModel(model)
        
        response = gemini_model.generate_content(
            full_prompt,
            generation_config=self._build_generation_config(max_tokens, temperature)
        )
        
        if not response.candidates:
            raise LLMResponseError(
                f"Gemini returned no candidates for model {model} "
                f"(prompt_feedback={response.prompt_feedback})."
            )
        
        candidate = response.candidates[0]
        if not candidate.content.parts:
            raise LLMResponseError(
                f"Gemini returned an empty response for model {model} "
                f"(finish_reason={candidate.finish_reason})."
            )
        
        return response.text
    
    def _build_generation_config(self, max_tokens: int, temperature: float):
        """Build a generation config, falling back to a dict on older SDKs."""
        try:
            return self.genai.types.GenerationConfig(
                max_output_tokens=max_tokens,
                temperature=temperature
            )
        except AttributeError:
            # Older SDK versions do not expose genai.types.GenerationConfig
            return {
                "max_output_tokens": max_tokens,
                "temperature": temperature
            }
    
    def validate_api_key(self) -> bool:
        """Validate that the API key is configured."""
        return bool(Config.GEMINI_API_KEY)
