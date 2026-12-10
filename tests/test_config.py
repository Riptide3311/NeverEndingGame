import pytest

from neverending.config import Config, ConfigError, DEFAULT_SYSTEM_PROMPT


def test_requires_token_and_model():
    with pytest.raises(ConfigError, match="DISCORD_TOKEN, GM_MODEL"):
        Config.from_env({})


def test_defaults_and_overrides():
    c = Config.from_env({"DISCORD_TOKEN": "t", "GM_MODEL": "ollama/llama3.1", "GM_MAX_TOKENS": "300", "DEV_GUILD_ID": "42"})
    assert c.model == "ollama/llama3.1"
    assert c.max_tokens == 300
    assert c.dev_guild_id == 42
    assert c.system_prompt == DEFAULT_SYSTEM_PROMPT


def test_bad_number():
    with pytest.raises(ConfigError):
        Config.from_env({"DISCORD_TOKEN": "t", "GM_MODEL": "m", "GM_TEMPERATURE": "hot"})
