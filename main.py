import fluxer
import discord
from discord.ext import commands as dc

import dotenv
import os
import commands
import asyncio
import pyfiglet
import traceback

from globals import MAIN_PREFIX
from utils.command import Platform
from utils import logger

dotenv.load_dotenv()

prefixes = [MAIN_PREFIX, MAIN_PREFIX.upper()]

fluxer_bot = fluxer.Bot(command_prefix=prefixes, intents=fluxer.Intents.default())

intents = discord.Intents.default()
intents.message_content = True

class DiscordBot(dc.Bot):
    async def setup_hook(self):
        synced = await self.tree.sync()
        logger.log(f"Synced {len(synced)} Discord slash commands")

discord_bot = DiscordBot(command_prefix=prefixes, intents=intents, help_command=None)

@fluxer_bot.event
async def on_ready():
    logger.log(f"Fluxer bot ready (Logged in as {fluxer_bot.user.username})")

@discord_bot.event
async def on_connect():
    logger.log("Discord gateway connected")

@discord_bot.event
async def on_ready():
    logger.log(f"Discord bot ready (Logged in as {discord_bot.user.name})")

commands.setup(fluxer_bot, Platform.FLUXER)
commands.setup(discord_bot, Platform.DISCORD)

async def run_bot(name, bot, token):
    try:
        logger.log(f"Starting {name}...")
        await bot.start(token)
    except Exception:
        logger.error(f"{name} failed:")
        traceback.print_exc()


async def main():
    await asyncio.gather(
        run_bot("Discord", discord_bot, os.getenv("DISCORD_TOKEN")),
        run_bot("Fluxer", fluxer_bot, os.getenv("FLUXER_TOKEN")),
    )

if __name__ == "__main__":
    print(f"\033[33m{pyfiglet.figlet_format("Daeryn-bot")}\033[0m\n")

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.log("Shutting down...")