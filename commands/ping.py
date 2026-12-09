import fluxer
import time
from utils.command import Command

class Ping(Command):
    def __init__(self):
        super().__init__("ping")
        self.description = "Tests the bot's latency"

    async def callback(self, ctx: fluxer.Message):
        start = time.perf_counter()
        msg = await ctx.reply(":ping_pong: **Pong!** Latency: ...")
        end = time.perf_counter()

        latency_ms = round((end - start) * 1000)
        await msg.edit(content=f":ping_pong: **Pong!** Latency: {latency_ms}ms")