from typing import Optional
from src.llm.providers.base import BaseLLMProvider


class GeminiProvider(BaseLLMProvider):
    """Google Gemini API provider."""

    provider_name = "gemini"
    package_module = "google.generativeai"
    package_install_name = "google-generativeai"

    def __init__(self):
        genai = self._import_package()
        genai.configure(api_key=self._require_api_key())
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
