"""Runtime configuration, read from environment variables (and .env)."""
from __future__ import annotations

import os
from dataclasses import dataclass

DEFAULT_SYSTEM_PROMPT = (
    "You are the Game Master of a collaborative, never-ending roleplay story "
    "played by several friends in Discord. Narrate vividly but concisely, "
    "voice NPCs, describe consequences of player actions, and keep the world "
    "consistent. Never decide what a player character thinks, says or does. "
    "End with a hook when it fits, not a menu of options."
)


class ConfigError(ValueError):
    pass


@dataclass(frozen=True)
class Config:
    discord_token: str
    model: str
    temperature: float = 0.9
    max_tokens: int = 800
    history_size: int = 20
    dev_guild_id: int | None = None
    system_prompt: str = DEFAULT_SYSTEM_PROMPT

    @classmethod
    def from_env(cls, env: dict[str, str] | None = None) -> "Config":
        env = dict(os.environ if env is None else env)
        token = env.get("DISCORD_TOKEN", "").strip()
        model = env.get("GM_MODEL", "").strip()
        missing = [n for n, v in (("DISCORD_TOKEN", token), ("GM_MODEL", model)) if not v]
        if missing:
            raise ConfigError(f"Missing required setting(s): {', '.join(missing)}")
        guild = env.get("DEV_GUILD_ID", "").strip()
        try:
            return cls(
                discord_token=token,
                model=model,
                temperature=float(env.get("GM_TEMPERATURE", "0.9")),
                max_tokens=int(env.get("GM_MAX_TOKENS", "800")),
                history_size=int(env.get("GM_HISTORY", "20")),
                dev_guild_id=int(guild) if guild else None,
                system_prompt=env.get("GM_SYSTEM_PROMPT", "").strip() or DEFAULT_SYSTEM_PROMPT,
            )
        except ValueError as e:
            raise ConfigError(f"Invalid numeric setting: {e}") from e
