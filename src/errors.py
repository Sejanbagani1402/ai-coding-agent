"""Exception types raised by the agent.

LLM related errors derive from ``RuntimeError`` and keep the ``BUDGET_ERROR``
message prefix so that callers written against the previous string based
checks keep working.
"""


class AgentError(Exception):
    """Base class for all errors raised by the agent."""


class ConfigurationError(AgentError):
    """Invalid or missing configuration (provider, tier, API key)."""


class ProviderNotInstalledError(ConfigurationError):
    """A provider SDK is required but not installed."""


class LLMError(AgentError, RuntimeError):
    """An LLM call failed."""


class BudgetExhaustedError(LLMError):
    """The provider rejected the call because of credit/quota limits."""

    def __init__(self, message: str = "Credit balance too low", tier: str = None):
        self.tier = tier
        detail = f"{message}. Current tier: {tier}" if tier else message
        super().__init__(f"BUDGET_ERROR: {detail}")


class AuthenticationError(LLMError):
    """The provider rejected the credentials."""


class RateLimitError(LLMError):
    """The provider rate limited the request."""


class LLMResponseError(LLMError):
    """The provider returned a response the agent cannot use."""

    def __init__(self, message: str, raw_response: str = None):
        self.raw_response = raw_response
        super().__init__(message)


class FileOperationError(AgentError):
    """A file system operation failed."""

    def __init__(self, message: str, file_path: str = None):
        self.file_path = file_path
        super().__init__(f"{message} ({file_path})" if file_path else message)


class FileReadError(FileOperationError):
    """A file could not be read."""


class FileWriteError(FileOperationError):
    """A file could not be written or deleted."""


class BackupError(FileOperationError):
    """A backup could not be created or restored."""
