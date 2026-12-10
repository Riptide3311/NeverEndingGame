"""Discord-independent Game Master core, so it can be tested without Discord."""
from __future__ import annotations

from collections import defaultdict, deque

from .llm import Message, ModelClient

DISCORD_LIMIT = 2000


class GameMaster:
    """Keeps a short rolling transcript per channel and answers direct calls.

    Step 3 replaces the rolling transcript with heartbeat summaries and the
    Obsidian vault; for now this is just enough context to hold a scene.
    """

    def __init__(self, client: ModelClient, system_prompt: str, history_size: int = 20):
        self.client = client
        self.system_prompt = system_prompt
        self.history: dict[int, deque[Message]] = defaultdict(lambda: deque(maxlen=history_size))

    def observe(self, channel_id: int, author: str, text: str) -> None:
        """Record a player message without responding (GM listens to the table)."""
        self.history[channel_id].append({"role": "user", "content": f"{author}: {text}"})

    async def respond(self, channel_id: int, author: str, text: str) -> str:
        """A player called on the GM directly."""
        self.observe(channel_id, author, text)
        messages: list[Message] = [{"role": "system", "content": self.system_prompt}]
        messages += list(self.history[channel_id])
        reply = await self.client.complete(messages)
        if not reply:
            reply = "*The Game Master pauses, considering...*"
        self.history[channel_id].append({"role": "assistant", "content": reply})
        return reply

    def reset(self, channel_id: int) -> None:
        self.history.pop(channel_id, None)


def split_message(text: str, limit: int = DISCORD_LIMIT) -> list[str]:
    """Split text into Discord-sized chunks, preferring paragraph/line/word breaks."""
    chunks: list[str] = []
    while len(text) > limit:
        cut = -1
        for sep in ("\n\n", "\n", " "):
            cut = text.rfind(sep, 0, limit)
            if cut > 0:
                break
        if cut <= 0:
            cut = limit
        chunks.append(text[:cut].rstrip())
        text = text[cut:].lstrip()
    if text:
        chunks.append(text)
    return chunks
