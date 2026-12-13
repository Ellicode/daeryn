import fluxer
import asyncio
import utils.logger as logger
from utils.command import Command, Option, Context
from utils.option import OPT_STRING

class Say(Command):
    def __init__(self):
        super().__init__("s")
        self.description = "Say a message using the bot profile. Can only be used by the bot's developer"
        self.options = [
            Option("msg",
                type=OPT_STRING,
                required=True
            )
        ]
        self.hidden = True

    async def callback(self, ctx: Context, *, msg: str = ""):
        if ctx.raw.author.id != 1572780719732699136:
            await logger.reply_error(ctx, f"**{ctx.raw.author.display_name}** is not in the sudoers file. This incident will be reported :3 /s")
            return
        await asyncio.gather(
            ctx.raw.delete(),
            ctx.raw.channel.send(msg)
        )
