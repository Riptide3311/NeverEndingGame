from neverending.bot import GameMasterBot, register_commands
from neverending.config import Config
from neverending.gm import GameMaster


async def test_slash_commands_register():
    cfg = Config.from_env({"DISCORD_TOKEN": "t", "GM_MODEL": "m"})
    bot = GameMasterBot(cfg, GameMaster(None, "SYS"))
    register_commands(bot)
    assert {c.name for c in bot.tree.get_commands()} == {"gm", "gm-reset", "gm-model"}
    assert bot.intents.message_content
