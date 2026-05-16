from app.config import settings
from app.services.llm.base import LLMProvider


def get_llm_provider() -> LLMProvider:
    """Retourne le provider LLM configuré via la variable d'env LLM_PROVIDER."""
    provider = settings.llm_provider.lower()

    if provider == "anthropic":
        from app.services.llm.providers.anthropic import AnthropicProvider
        return AnthropicProvider()
    if provider == "openai":
        from app.services.llm.providers.openai import OpenAIProvider
        return OpenAIProvider()
    if provider == "ollama":
        from app.services.llm.providers.ollama import OllamaProvider
        return OllamaProvider()
    if provider == "openai_compatible":
        from app.services.llm.providers.openai_compatible import OpenAICompatibleProvider
        return OpenAICompatibleProvider()
    if provider == "mock":
        from app.services.llm.providers.mock import MockProvider
        return MockProvider()
    if provider == "claude_code":
        from app.services.llm.providers.claude_code import ClaudeCodeProvider
        return ClaudeCodeProvider()

    raise ValueError(f"Provider LLM inconnu : {provider!r}")
