import fluxer
import asyncio
import utils.logger as logger
from utils.command import Command, Option, ARG_STRING

class Say(Command):
    def __init__(self):
        super().__init__("s")
        self.description = "Say a message using the bot profile. Can only be used by the bot's developer"
        self.options = [
            Option("msg",
                type=ARG_STRING,
                required=True
            )
        ]
        self.hidden = True

    async def callback(self, ctx: fluxer.Message, *, msg: str = ""):
        if ctx.author.id != 1572780719732699136:
            await logger.log_error(ctx, f"**{ctx.author.display_name}** is not in the sudoers file. This incident will be reported :3 /s")
            return
        await asyncio.gather(
            ctx.delete(),
            ctx.channel.send(msg)
        )
