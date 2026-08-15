import json
from typing import Optional
from src.config import Config
from src.errors import (
    AuthenticationError,
    BudgetExhaustedError,
    ConfigurationError,
    LLMError,
    LLMResponseError,
    RateLimitError,
)
from src.llm.providers.base import BaseLLMProvider
from src.llm.providers.openai_provider import OpenAIProvider
from src.llm.providers.anthropic_provider import AnthropicProvider
from src.llm.providers.gemini_provider import GeminiProvider

TIERS = ["high", "medium", "low"]


class LLMClient:
    """Main LLM client that delegates to provider-specific implementations."""

    def __init__(self, model_tier: Optional[str] = None):
        self.provider = Config.LLM_PROVIDER
        self.model_tier = model_tier or Config.DEFAULT_TIER
        self.provider_client = self._get_provider_client()
        self.model = self._get_model()
    
    def _get_provider_client(self) -> BaseLLMProvider:
        """Get the appropriate provider client based on configuration."""
        providers = {
            "openai": OpenAIProvider,
            "anthropic": AnthropicProvider,
            "gemini": GeminiProvider
        }
        
        provider_class = providers.get(self.provider)
        if not provider_class:
            raise ConfigurationError(
                f"Unsupported LLM provider: {self.provider}. "
                f"Supported providers: {', '.join(sorted(providers))}"
            )
        
        return provider_class()
    
    def _get_model(self) -> str:
        """Get the model configured for the current provider and tier."""
        models = Config.MODELS.get(self.provider)
        if not models:
            raise ConfigurationError(f"No models configured for provider: {self.provider}")
        
        model = models.get(self.model_tier)
        if not model:
            raise ConfigurationError(
                f"No model configured for tier '{self.model_tier}' of provider "
                f"'{self.provider}'. Available tiers: {', '.join(sorted(models))}"
            )
        
        return model
    
    def switch_to_lower_tier(self) -> tuple[bool, Optional[str], Optional[str]]:
        """Switch to a lower cost model tier."""
        current_index = TIERS.index(self.model_tier) if self.model_tier in TIERS else 0
        
        if current_index < len(TIERS) - 1:
            self.model_tier = TIERS[current_index + 1]
            self.model = self._get_model()
            return True, self.model_tier, self.model
        return False, None, None
    
    def generate_response(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Generate a response from the LLM."""
        try:
            response = self.provider_client.generate_response(
                prompt, 
                system_prompt, 
                self.model,
                Config.MAX_TOKENS,
                Config.TEMPERATURE
            )
        except LLMError:
            raise
        except Exception as e:
            raise self._classify_provider_error(e) from e
        
        if not response or not response.strip():
            raise LLMResponseError(
                f"{self.provider} returned an empty response for model {self.model}.",
                raw_response=response,
            )
        
        return response
    
    def _classify_provider_error(self, error: Exception) -> LLMError:
        """Translate a provider SDK error into an agent error."""
        error_msg = str(error)
        lowered = error_msg.lower()
        
        if "credit balance" in lowered or "insufficient" in lowered or "quota" in lowered:
            return BudgetExhaustedError(tier=self.model_tier)
        if "api key" in lowered or "authentication" in lowered:
            return AuthenticationError(
                f"LLM API authentication failed ({type(error).__name__}: {error_msg}). "
                f"Please check your {self.provider} API key in .env file."
            )
        if "rate limit" in lowered:
            return RateLimitError(
                f"LLM API rate limit exceeded ({error_msg}). Please wait and try again."
            )
        return LLMError(f"LLM API error ({type(error).__name__}): {error_msg}")
    
    def analyze_codebase(self, file_structure: str, relevant_files: dict, user_request: str) -> dict:
        """Analyze the codebase and generate an execution plan."""
        system_prompt = """You are an expert software engineer and AI coding agent. Your task is to:
1. Analyze the provided codebase structure and file contents
2. Understand the user's request
3. Create a detailed execution plan to implement the requested changes
4. Identify which files need to be modified and how

Provide your response in the following JSON format:
{
    "understanding": "Brief explanation of what you understand about the codebase and request",
    "plan": ["Step 1: ...", "Step 2: ...", "Step 3: ..."],
    "files_to_modify": [
        {
            "file": "path/to/file",
            "reason": "Why this file needs to be modified",
            "changes": "Description of changes needed"
        }
    ],
    "implementation_approach": "Overall approach for implementing the changes"
}"""
        
        prompt = f"""Repository Structure:
{file_structure}

Relevant Files:
{self._format_files_for_analysis(relevant_files)}

User Request:
{user_request}

Analyze this codebase and create an execution plan to implement the requested changes."""
        
        response = self.generate_response(prompt, system_prompt)
        return self._parse_json_response(response)
    
    def generate_code_changes(self, file_path: str, current_content: str, change_description: str) -> str:
        """Generate the modified code for a file."""
        system_prompt = """You are an expert software engineer. Your task is to modify code according to the provided description.
- Preserve the existing code style and conventions
- Only make the necessary changes
- Ensure the code is syntactically correct
- Return the complete modified file content"""
        
        prompt = f"""File: {file_path}

Current Content:
```
{current_content}
```

Required Changes:
{change_description}

Provide the complete modified file content."""
        
        return self.generate_response(prompt, system_prompt)
    
    def _format_files_for_analysis(self, files: dict) -> str:
        """Format file contents for LLM analysis."""
        formatted = ""
        for file_path, content in files.items():
            formatted += f"\n{'='*60}\n"
            formatted += f"File: {file_path}\n"
            formatted += f"{'='*60}\n"
            formatted += content + "\n"
        return formatted
    
    def _parse_json_response(self, response: str) -> dict:
        """Parse the JSON execution plan returned by the LLM."""
        start = response.find('{')
        end = response.rfind('}') + 1
        if start == -1 or end == 0:
            raise LLMResponseError(
                "LLM response did not contain a JSON object with the execution plan.",
                raw_response=response,
            )
        
        try:
            parsed = json.loads(response[start:end])
        except json.JSONDecodeError as e:
            raise LLMResponseError(
                f"LLM response contained malformed JSON: {e}",
                raw_response=response,
            ) from e
        
        if not isinstance(parsed, dict):
            raise LLMResponseError(
                f"LLM execution plan must be a JSON object, got {type(parsed).__name__}.",
                raw_response=response,
            )
        
        return parsed
