import enum
import shlex
import traceback

import fluxer
from discord.ext import commands as dc

from globals import MAIN_PREFIX, PRIMARY_COLOR
from utils import logger
from utils.discord_command import setup_discord_command
from utils.option import Option, OPT_INT, OPT_FLAG, OPT_ENUM

categories: dict[str, dict[Command]] = {}
commands: dict[Command] = {}

class Platform(enum.Enum):
    FLUXER = 0
    DISCORD = 1

    def __str__(self):
        return self.name.title()
    
class Context:
    def __init__(self, ctx: fluxer.Message | dc.Context, platform: Platform, bot: fluxer.Bot | dc.Bot):
        self.raw: fluxer.Message | dc.Context = ctx
        self.platform: Platform = platform
        self.bot: fluxer.Bot | dc.Bot = bot

    @property
    def mentions(self):
        if self.platform == Platform.DISCORD:
            return self.raw.message.mentions

        return self.raw.mentions

    async def reply(self, msg: str = "", **kwargs):
        await self.raw.reply(msg, **kwargs)

class Command:
    def __init__(self, name: str):
        self.name: str = name
        self.description: str = "No description has been provided to this command."
        self.long_description: str = ""
        self.options: list[Option] = []
        self.examples: list[str] = []
        self.aliases: list[str] = []
        self.hidden: bool = False
        self.category: str = "Other"

    def parse_options(self, raw: str) -> dict:
        try:
            tokens = shlex.split(raw)
        except ValueError as err:
            raise ValueError(str(err))

        parsed = {
            option.name: option.default
            for option in self.options
        }
        for option in self.options:
            if option.type == OPT_FLAG and option.default is None:
                parsed[option.name] = False

        positional = [option for option in self.options if not option.kwarg]
        positional_index = 0
        i = 0

        while i < len(tokens):
            token = tokens[i]

            if token.startswith("--"):
                name = token[2:].lower()
                option = next(
                    (option for option in self.options
                        if option.kwarg and (
                            option.name.lower() == name
                            or name in [alias.lower() for alias in option.aliases]
                        )
                    ),
                    None
                )
                if option is None:
                    raise ValueError(f"Unknown option: **{token[2:]}**")

                if option.type == OPT_FLAG:
                    parsed[option.name] = True
                    i += 1
                    continue

                i += 1
                if i >= len(tokens):
                    raise ValueError(f"**{token[2:]}** requires a value")
                value = tokens[i]
            else:
                if positional_index >= len(positional):
                    raise ValueError(f"Unexpected argument: **{token}**")
                option = positional[positional_index]
                positional_index += 1
                value = token

            if option.type == OPT_INT:
                try:
                    parsed[option.name] = int(value)
                except ValueError:
                    raise ValueError(f"**{option.name}** requires a number")
            else:
                parsed[option.name] = value

            i += 1

        for option in self.options:
            if option.required and parsed.get(option.name) in (None, ""):
                raise ValueError(f"Missing required option: **{option.name.upper()}**")

        return parsed

    def _create_handler(self, get_content: function, platform: Platform, bot: fluxer.Bot | dc.Bot):
        async def handler(ctx):
            content = get_content(ctx)
            ctx_tokens = content.split()

            context = Context(ctx, platform, bot)

            if "--help" in ctx_tokens or "help" in ctx_tokens:
                await self.help(context)
                return

            parts = content.strip().split(None, 1)
            raw = parts[1] if len(parts) > 1 else ""

            try:
                parsed = self.parse_options(raw)
            except ValueError as err:
                await logger.reply_error(context, str(err))
                return

            try:
                await self.callback(context, **parsed)
            except Exception as err:
                traceback.print_exc()
                await logger.reply_error(
                    context,
                    f"An error occurred.\n**{type(err).__name__}**: {err}"
                )

        return handler

    def setup(self, bot, platform: Platform):
        if self.category not in categories:
            categories[self.category] = {}
        category: dict[Command] = categories[self.category]
        category[self.name] = self
        commands[self.name] = self

        if platform == Platform.DISCORD:
            setup_discord_command(self, bot)
            return

        handler = self._create_handler(lambda ctx: ctx.content, platform, bot)
        bot.command(name=self.name)(handler)
        for alias in self.aliases:
            bot.command(name=alias)(handler)
    def usage(self) -> str:
        usage = f"{MAIN_PREFIX}{self.name}"

        for option in self.options:
            if option.type == OPT_ENUM and len(option.options) > 2:
                contents = "|".join(option.options)
            else:
                contents = option.name.upper()

            if option.type == OPT_FLAG:
                syntax = f"--{option.name}"
            elif option.kwarg:
                syntax = f"--{option.name} {contents}"
            else:
                syntax = contents

            if not option.required:
                syntax = f"[{syntax}]"

            usage += f" {syntax}"

        return usage

    async def help(self, ctx: Context):
        embed = fluxer.Embed(title=f"\"{self.name}\" command help", color=PRIMARY_COLOR)
        msg = f"{self.description}\n\n"
        if self.long_description:
            msg += f"{self.long_description}\n\n"
        msg += "## Usage\n```{}```\n\n".format(self.usage())
        msg += "## Options\n"
        if self.options == []:
            msg += "This command doesn't have any options.\n\n"
        else:
            for option in self.options:
                formatted_name = ""
                if option.kwarg:
                    formatted_name += f"--{option.name}"
                else:
                    formatted_name += option.name.upper()
                if option.required:
                    formatted_name += "\\*"

                if option.type == OPT_FLAG:
                    msg += f"* **{formatted_name}**"
                else:
                    msg += f"* **{formatted_name}** ({option.type})"
                msg += f" ― {option.description}"
                if option.options != []:
                    msg += " Available options are:\n"
                    for option in option.options:
                        msg += f"    - **{option}**\n"
                else:
                    if option.default is not None:
                        msg += f" (defaults to: {option.default})"
                    msg += "\n"
        if self.examples != []:
            msg += "## Examples\n"
            for example in self.examples:
                msg += f"*{MAIN_PREFIX}{self.name} {example}*\n"

        embed.description = msg
        await ctx.reply(embed=embed)

    async def callback(self, ctx: fluxer.Message, *args, **kwargs):
        raise NotImplementedError("Subclasses must implement callback()")