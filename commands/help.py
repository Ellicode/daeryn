import fluxer
from globals import MAIN_PREFIX, BOT_NAME, PRIMARY_COLOR
from utils.command import Command, Option, ARG_STRING, commands
from utils import logger

class Help(Command):
    def __init__(self):
        super().__init__("help")
        self.description = f"Shows information about {BOT_NAME}'s commands"
        self.options = [
            Option("cmd",
                type=ARG_STRING,
                description="The specific command to search help for"
            )
        ]
        self.aliases = [
            "hel",
            "elp"
        ]

    async def callback(self, ctx: fluxer.Message, cmd: str = None):
        if cmd == None:
            msg = f"""
I am a dragon that loves to assist players in Dungeon and Dragons campaigns and roleplay!
> [!NOTE]
> I am NOT affiliated in any way to Dungeons and Dragons! This is purely a fan-made project created for fun.

## Usage
Type **{MAIN_PREFIX}**, then the command name to invoke a command. To get further information about a command, pass the **--help** argument after it. Here are a list of commands (type **{MAIN_PREFIX}help [CMD]** for more details):

"""
            filtered_commands = {k: v for k, v in commands.items() if v.hidden == False}
            for key in filtered_commands:
                command = commands[key]
                msg += f"* **{command.name}** ― {command.description}\n"
            await ctx.reply(embed=fluxer.Embed(title=f"Hi there! My name's {BOT_NAME}", description=msg, color=PRIMARY_COLOR))
        else:
            command: Command = commands.get(cmd)
            if command == None:
                await logger.log_error(ctx, f"Could not retrieve help for command **{cmd}**")
                return

            await command.help(ctx)