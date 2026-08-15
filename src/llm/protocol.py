"""Interface shared by the real and the demo LLM clients."""

from typing import Dict, Optional, Protocol, Tuple


class LLMClientProtocol(Protocol):
    """The client surface the agent orchestrator depends on."""

    provider: str
    model_tier: str
    model: str

    def generate_response(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        ...

    def analyze_codebase(self, file_structure: str, relevant_files: dict, user_request: str) -> Dict:
        ...

    def generate_code_changes(self, file_path: str, current_content: str, change_description: str) -> str:
        ...

    def switch_to_lower_tier(self) -> Tuple[bool, Optional[str], Optional[str]]:
        ...
