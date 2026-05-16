import asyncio

from app.services.llm.base import LLMMessage, LLMProvider, LLMResponse


class ClaudeCodeProvider(LLMProvider):
    """Provider qui délègue au CLI `claude -p` via un sous-processus."""

    async def complete(
        self, messages, max_tokens=2048, temperature=0.2, response_format=None
    ) -> LLMResponse:
        prompt = _build_prompt(messages)

        proc = await asyncio.create_subprocess_exec(
            "claude", "-p", prompt,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await proc.communicate()

        if proc.returncode != 0:
            raise RuntimeError(stderr.decode("utf-8", errors="ignore").strip())

        return LLMResponse(
            content=stdout.decode("utf-8", errors="ignore").strip(),
            model="claude-code-cli",
        )


def _build_prompt(messages: list[LLMMessage]) -> str:
    """Concatène les messages en un seul prompt texte pour le CLI."""
    parts = []
    for m in messages:
        if m.role == "system":
            parts.append(f"[Instructions système]\n{m.content}")
        elif m.role == "user":
            parts.append(m.content)
        elif m.role == "assistant":
            parts.append(f"[Réponse précédente]\n{m.content}")
    return "\n\n".join(parts)
