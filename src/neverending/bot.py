"""Discord wiring: slash commands and mentions -> GameMaster."""
from __future__ import annotations

import logging

import discord
from discord import app_commands
from discord.ext import commands

from .config import Config
from .gm import GameMaster, split_message
from .llm import ModelError

log = logging.getLogger("neverending")


class GameMasterBot(commands.Bot):
    def __init__(self, config: Config, gm: GameMaster):
        intents = discord.Intents.default()
        intents.message_content = True  # GM needs to read the table (privileged intent)
        super().__init__(command_prefix=commands.when_mentioned, intents=intents)
        self.config = config
        self.gm = gm

    async def setup_hook(self) -> None:
        register_commands(self)
        if self.config.dev_guild_id:
            guild = discord.Object(id=self.config.dev_guild_id)
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
        else:
            await self.tree.sync()

    async def on_ready(self) -> None:
        log.info("Logged in as %s, GM model: %s", self.user, self.config.model)

    async def on_message(self, message: discord.Message) -> None:
        if message.author.bot or not message.content:
            return
        name = message.author.display_name
        if self.user and self.user in message.mentions:
            text = message.clean_content.replace(f"@{self.user.display_name}", "").strip()
            async with message.channel.typing():
                reply = await self._safe_respond(message.channel.id, name, text or "(looks to the GM)")
            await send_chunks(message.channel.send, reply)
        else:
            self.gm.observe(message.channel.id, name, message.content)

    async def _safe_respond(self, channel_id: int, author: str, text: str) -> str:
        try:
            return await self.gm.respond(channel_id, author, text)
        except ModelError as e:
            log.warning("Model call failed: %s", e)
            return f"⚠️ The GM couldn't reach the model (`{self.config.model}`). Check the API key/model setting."


async def send_chunks(send, text: str) -> None:
    for chunk in split_message(text):
        await send(chunk)


def register_commands(bot: GameMasterBot) -> None:
    @bot.tree.command(name="gm", description="Speak to (or act before) the Game Master")
    @app_commands.describe(action="What you say or do")
    async def gm(interaction: discord.Interaction, action: str):
        await interaction.response.defer(thinking=True)
        name = interaction.user.display_name
        reply = await bot._safe_respond(interaction.channel_id, name, action)
        await send_chunks(interaction.followup.send, f"**{name}:** {action}\n\n{reply}")

    @bot.tree.command(name="gm-reset", description="Clear the GM's memory of this channel")
    async def gm_reset(interaction: discord.Interaction):
        bot.gm.reset(interaction.channel_id)
        await interaction.response.send_message("The GM's memory of this channel was cleared.", ephemeral=True)

    @bot.tree.command(name="gm-model", description="Show which model is running the GM")
    async def gm_model(interaction: discord.Interaction):
        await interaction.response.send_message(f"GM model: `{bot.config.model}`", ephemeral=True)
