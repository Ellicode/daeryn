from utils.command import Command, Context, Platform, Option
from dataclasses import dataclass
import random

@dataclass
class RoleplayCommand:
    name: str
    description: str

    default_reply: str | list[str]
    me_reply: str | list[str]
    sender_reply: str | list[str]
    everyone_reply: str | list[str]

roleplay_actions: list[RoleplayCommand] = {
    "hug": RoleplayCommand(
        "hug",
        "description",
# TODO: temporary
        "{} hugs {}!",
        [
            "{} hugs me? whaaa",
            "meow 2"
        ],
        "{} hugs themselves lol",
        "{} hugs everyone!",
    )
}

class Roleplay(Command):
    def __init__(self, cmd: RoleplayCommand):
        super().__init__(cmd.name)
        self.description = cmd.description
        self.options = [
            Option(
                "target",
                "The target of the command.",
                default="everyone",
            )
        ]
        self.cmd = cmd

    def get_target_member(self, ctx, target: str):
        if not ctx.raw.guild:
            return None

        if ctx.mentions:
            return ctx.raw.mentions[0]

        if ctx.platform == Platform.DISCORD:
            return ctx.raw.guild.get_member_named(target)

        return None
    
    async def callback(self, ctx: Context, target: str):
        target_clean: str = target.lower().strip()
        target_user = None

        if ctx.mentions:
            target_user = ctx.mentions[0]
        elif ctx.raw.guild and target_clean != "everyone":
            target_user = self.get_target_member(ctx, target_clean)

        reply: str | list[str] = None
        if (target_user and target_user.id == ctx.bot.user.id) or ctx.bot.user.id in ctx.mentions:
            reply = self.cmd.me_reply
        elif (
            (target_user and target_user.id == ctx.raw.author.id)
            or target_clean == ctx.raw.author.display_name.lower().strip()
            or target_clean == ctx.raw.author.username.lower().strip()
        ):
            reply = self.cmd.sender_reply
        elif target_clean == "everyone":
            reply = self.cmd.everyone_reply
        else:
            reply = self.cmd.default_reply

        reply_text: str = random.choice(reply) if isinstance(reply, list) else reply
        target_display = target_user.mention if target_user else target

        await ctx.reply(reply_text.format(ctx.raw.author.mention, target_display))

def setup(bot, platform: Platform):
    for cmd in roleplay_actions.values():
        Roleplay(cmd).setup(bot, platform)