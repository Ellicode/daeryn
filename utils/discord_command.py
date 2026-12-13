import inspect
import traceback

import discord
from discord import app_commands
from discord.ext import commands as dc

from utils.option import OPT_FLAG, OPT_INT
from utils import command as cmd

class DiscordCommand(dc.Command):
    async def prepare(self, ctx):
        ctx.command = self
        await self.call_before_hooks(ctx)

    async def invoke(self, ctx):
        await self.callback(ctx)


class DiscordInteractionContext:
    def __init__(self, interaction: discord.Interaction):
        self.interaction = interaction
        self.bot = interaction.client
        self.author = interaction.user
        self.guild = interaction.guild
        self.channel = interaction.channel

    async def reply(self, content=None, embed=None, **kwargs):
        if not self.interaction.response.is_done():
            await self.interaction.response.send_message(
                content=content,
                embed=embed,
                **kwargs
            )
            return await self.interaction.original_response()

        return await self.interaction.followup.send(
            content=content,
            embed=embed,
            wait=True,
            **kwargs
        )


def _discord_option_type(option):
    if option.type == OPT_INT:
        return int
    if option.type == OPT_FLAG:
        return bool
    return str


def _register_slash_command(command: cmd.Command, bot: dc.Bot):
    if command.hidden:
        return

    async def slash_handler(interaction, **kwargs):
        ctx = DiscordInteractionContext(interaction)
        context = cmd.Context(ctx, cmd.Platform.DISCORD)

        parsed = {
            option.name: kwargs.get(
                option.name,
                False if option.type == OPT_FLAG else option.default
            )
            for option in command.options
        }

        try:
            await command.callback(context, **parsed)
        except Exception as err:
            traceback.print_exc()
            message = f"An error occurred.\n**{type(err).__name__}**: {err}"

            if not interaction.response.is_done():
                await interaction.response.send_message(message, ephemeral=True)
            else:
                await interaction.followup.send(message, ephemeral=True)

    parameters = [
        inspect.Parameter(
            "interaction",
            inspect.Parameter.POSITIONAL_OR_KEYWORD,
            annotation=discord.Interaction
        )
    ]
    for option in command.options:
        default = inspect.Parameter.empty
        if not option.required:
            default = option.default
            if option.type == OPT_FLAG and default is None:
                default = False
        parameters.append(
            inspect.Parameter(
                option.name,
                inspect.Parameter.KEYWORD_ONLY,
                default=default,
                annotation=_discord_option_type(option)
            )
        )

    slash_handler.__signature__ = inspect.Signature(parameters)
    slash_handler.__discord_app_commands_param_description__ = {
        option.name: option.description[:100]
        for option in command.options
    }

    bot.tree.add_command(
        app_commands.Command(
            name=command.name,
            description=command.description[:100],
            callback=slash_handler
        )
    )


def setup_discord_command(command: cmd.Command, bot: dc.Bot):
    _register_slash_command(command, bot)
    handler = command._create_handler(lambda ctx: ctx.message.content, cmd.Platform.DISCORD, bot)
    bot.command(name=command.name, cls=DiscordCommand)(handler)

    for alias in command.aliases:
        bot.command(name=alias, cls=DiscordCommand)(handler)