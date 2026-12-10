"""Model layer. Everything else talks to `ModelClient`, never to a provider SDK.

LiteLLM translates one OpenAI-style call into Anthropic, OpenAI, Gemini,
Ollama, OpenRouter, Bedrock, etc., so switching models is a config change.
"""
from __future__ import annotations

from typing import Protocol, TypedDict


class Message(TypedDict):
    role: str  # "system" | "user" | "assistant"
    content: str


class ModelClient(Protocol):
    async def complete(self, messages: list[Message]) -> str: ...


class ModelError(RuntimeError):
    pass


class LiteLLMClient:
    def __init__(self, model: str, temperature: float = 0.9, max_tokens: int = 800):
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens

    async def complete(self, messages: list[Message]) -> str:
        import litellm  # imported lazily: slow import, and tests don't need it

        try:
            resp = await litellm.acompletion(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )
        except Exception as e:  # LiteLLM raises provider-specific subclasses
            raise ModelError(f"{type(e).__name__}: {e}") from e
        content = resp.choices[0].message.content
        return (content or "").strip()
