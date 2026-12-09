import fluxer
import dotenv
import os
import commands
from globals import MAIN_PREFIX
import asyncio

dotenv.load_dotenv()

bot = fluxer.Bot(command_prefix=[MAIN_PREFIX, MAIN_PREFIX.upper()], intents=fluxer.Intents.default())

@bot.event
async def on_ready():
    print(f"Bot is ready! Logged in as {bot.user.username}")

@bot.event
async def on_message(ctx: fluxer.Message):
    if ctx.author == bot.user:
        return

commands.setup(bot)

if __name__ == "__main__":
    bot.run(os.getenv("TOKEN"))