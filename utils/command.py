import fluxer
import functools
from globals import MAIN_PREFIX, PRIMARY_COLOR
import shlex
from utils import logger
import traceback

commands = {}

ARG_STRING = "Text"
ARG_INT = "Number"
ARG_FLAG = "Flag"
ARG_ENUM = "Choice"

class Option:
    def __init__(
        self,
        name: str,
        description: str = "No description has been provided.",
        type: str = None,
        default=None,
        kwarg: bool = False,
        required: bool = False,
        aliases: list[str] = None,
        options: list[str] = None
    ):
        self.name = name
        self.description = description
        self.type = type
        self.default = default
        self.kwarg = kwarg
        self.required = required
        self.aliases = aliases or []
        self.options = options or []

class Command:
    def __init__(self, name: str):
        self.name: str = name
        self.description: str = "No description has been provided to this command."
        self.long_description: str = ""
        self.options: list[Option] = []
        self.examples: list[str] = []
        self.aliases: list[str] = []
        self.hidden: bool = False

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
            if option.type == ARG_FLAG and option.default is None:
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

                if option.type == ARG_FLAG:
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

            if option.type == ARG_INT:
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

    def setup(self, bot: fluxer.Bot):
        commands[self.name] = self

        @functools.wraps(self.callback)
        async def handler(ctx: fluxer.Message, *args, **kwargs):
            ctx_tokens = ctx.content.split()
            if "--help" in ctx_tokens or "help" in ctx_tokens:
                await self.help(ctx)
                return

            parts = ctx.content.strip().split(None, 1)
            raw = parts[1] if len(parts) > 1 else ""

            try:
                parsed = self.parse_options(raw)
            except ValueError as err:
                await logger.log_error(ctx, f"{err}\n-# Type **{MAIN_PREFIX}{self.name} --help** to look at the command's usage.")
                return

            try:
                await self.callback(ctx, **parsed)
            except Exception as err:
                await logger.log_error(ctx, f"An error occured.\n**{type(err).__name__}**: {err}")
                traceback.print_exc()

        bot.command(name=self.name)(handler)
        for alias in self.aliases:
            bot.command(name=alias)(handler)

    def usage(self) -> str:
        usage = f"{MAIN_PREFIX}{self.name}"

        for option in self.options:
            if option.type == ARG_ENUM and len(option.options) > 2:
                contents = "|".join(option.options)
            else:
                contents = option.name.upper()

            if option.type == ARG_FLAG:
                syntax = f"--{option.name}"
            elif option.kwarg:
                syntax = f"--{option.name} {contents}"
            else:
                syntax = contents

            if not option.required:
                syntax = f"[{syntax}]"

            usage += f" {syntax}"

        return usage

    async def help(self, ctx: fluxer.Message):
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

                if option.type == ARG_FLAG:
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