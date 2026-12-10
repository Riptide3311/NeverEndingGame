from __future__ import annotations

import logging
import sys

from dotenv import load_dotenv

from .bot import GameMasterBot
from .config import Config, ConfigError
from .gm import GameMaster
from .llm import LiteLLMClient


def main() -> None:
    load_dotenv()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    try:
        config = Config.from_env()
    except ConfigError as e:
        sys.exit(f"Config error: {e}. Copy .env.example to .env and fill it in.")
    client = LiteLLMClient(config.model, config.temperature, config.max_tokens)
    gm = GameMaster(client, config.system_prompt, config.history_size)
    GameMasterBot(config, gm).run(config.discord_token, log_handler=None)


if __name__ == "__main__":
    main()
