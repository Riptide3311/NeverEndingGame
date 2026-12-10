import types

import pytest

from neverending.llm import LiteLLMClient, ModelError


async def test_litellm_client_passes_model_and_parses(monkeypatch):
    import litellm

    seen = {}

    async def fake_acompletion(**kw):
        seen.update(kw)
        msg = types.SimpleNamespace(content="  Hello, adventurers.  ")
        return types.SimpleNamespace(choices=[types.SimpleNamespace(message=msg)])

    monkeypatch.setattr(litellm, "acompletion", fake_acompletion)
    c = LiteLLMClient("ollama/llama3.1", temperature=0.5, max_tokens=100)
    out = await c.complete([{"role": "user", "content": "hi"}])
    assert out == "Hello, adventurers."
    assert seen["model"] == "ollama/llama3.1" and seen["max_tokens"] == 100


async def test_litellm_errors_wrapped(monkeypatch):
    import litellm

    async def boom(**kw):
        raise RuntimeError("bad key")

    monkeypatch.setattr(litellm, "acompletion", boom)
    with pytest.raises(ModelError, match="bad key"):
        await LiteLLMClient("x/y").complete([])
