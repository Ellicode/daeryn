import fluxer
from globals import MAIN_PREFIX, BOT_NAME, PRIMARY_COLOR
from utils.command import Command, Context, Option, categories, commands
from utils.option import OPT_STRING
from utils import logger

class Help(Command):
    def __init__(self):
        super().__init__("help")
        self.description = f"Shows information about {BOT_NAME}'s commands"
        self.options = [
            Option("cmd",
                type=OPT_STRING,
                description="The specific command to search help for"
            )
        ]
        self.aliases = [
            "hel",
            "elp"
        ]

    async def callback(self, ctx: Context, cmd: str = None):
        if cmd == None:
            msg = f"""
I am a dragon that loves to assist players in Dungeon and Dragons campaigns and roleplay!
> [!NOTE]
> I am NOT affiliated in any way to Dungeons and Dragons! This is purely a fan-made project created for fun.

## Usage
Type **{MAIN_PREFIX}**, then the command name to invoke a command. To get further information about a command, pass the **--help** argument after it. Here are a list of commands (type **{MAIN_PREFIX}help [CMD]** for more details):\n"""
            for name, category in categories.items():
                msg += f"\n__**{name}**__:\n"
                for command in category.values():
                    if command.hidden == False:
                        msg += f"* **{command.name}** ― {command.description}\n"
         
            await ctx.reply(embed=fluxer.Embed(title=f"Hi there! My name's {BOT_NAME}", description=msg, color=PRIMARY_COLOR))
        else:
            command: Command = commands.get(cmd)
            if command == None:
                await logger.reply_error(ctx, f"Could not retrieve help for command **{cmd}**")
                return

            await command.help(ctx)