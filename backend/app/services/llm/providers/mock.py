from app.services.llm.base import LLMMessage, LLMProvider, LLMResponse


class MockProvider(LLMProvider):
    """Provider factice pour les tests — ne fait aucun appel réseau."""

    async def complete(self, messages, max_tokens=2048, temperature=0.2, response_format=None) -> LLMResponse:
        last = messages[-1].content if messages else ""
        return LLMResponse(
            content=f"[MOCK] réponse à : {last[:80]}",
            model="mock",
            input_tokens=len(last),
            output_tokens=20,
        )
