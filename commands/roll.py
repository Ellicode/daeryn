import fluxer
from discord.ext import commands as dc

import random
import re
from globals import MAIN_PREFIX, BOT_NAME, PRIMARY_COLOR
import reactions
from core import dice as d
from utils import logger
from utils.command import Command, Option, Context, OPT_FLAG, Platform
from utils.option import OPT_STRING

roll_history: dict = {}

class Roll(Command):
    def __init__(self):
        super().__init__("roll")
        self.description = "Rolls a customizable dice."
        self.long_description = f"> [!TIP]\n> You can use **{MAIN_PREFIX}{self.name} again** to repeat your last throw"
        self.options = [
            Option("dices", 
                type=OPT_STRING, 
                description="The dice notation (e.g: `5d4`, `1d20+5`, `6d8kh4`)", 
                default="1d20"
            ),

            Option("adv",
                type=OPT_FLAG,
                description="Roll with advantage",
                kwarg=True,
                aliases=["a"]
            ),

            Option("dis", 
                type=OPT_FLAG, 
                description="Roll with disadvantage", 
                kwarg=True,
                aliases=["d"]
            ),

            Option("reason", 
                type=OPT_STRING, 
                description="Specify the reason for the roll", 
                kwarg=True,
                aliases=["r"]
            ),

            Option("hidden", 
                type=OPT_FLAG, 
                description="Sends a DM to the player instead of replying to the command.",
                kwarg=True,
                aliases=["h"]
            ),
        ]
        self.examples = [
            "20",
            "2d8",
            "3d10+5",
            "4d20kh2",
            "d20 --adv",
            "again"
        ]
        self.aliases = [
            "rol",
            "oll",
            "eoll",
            "dice",
            "r"
        ]
        self.category = "Gameplay"

    async def callback(
        self,
        ctx: Context,
        dices: str = "1d20",
        adv: bool = False,
        dis: bool = False,
        reason: str = "",
        hidden: bool = False
    ):        
        if dices.lower() == "again" or dices.lower() == "last":
            if ctx.raw.author.id not in roll_history:
                await logger.reply_error(ctx, "Please roll at least once before using **d!roll again**")
                return

            dices, saved_options = roll_history[ctx.raw.author.id]
            adv = saved_options["adv"]
            dis = saved_options["dis"]
            reason = saved_options["reason"]
            hidden = saved_options["hidden"]

        advantage = 1 if adv else -1 if dis else 0

        sum = 0
        dice_array = re.findall(r"[+-]?[^+-]+", dices)
        if not dice_array or "".join(dice_array) != dices:
            await logger.reply_error(ctx, f"Could not parse query string.\nType **{MAIN_PREFIX}roll --help** for more information.")
            return
        description = ""
        used_advantage = False

        if len(dice_array) > 5:
            await logger.reply_error(ctx, f"A maximum of 5 dices/modifiers are allowed.\nType **{MAIN_PREFIX}roll --help** for more information.")
            return

        is_d20 = False
        has_dices = False
        for dice in dice_array:
            if re.fullmatch(r"[+-]?\d+", dice) and len(dice_array) > 1:
                modifier = int(dice)
                sum += modifier
                description += f"Modifier **{modifier:+}**\n"
            else:
                dg = d.DiceGroup()
                try:
                    dice_group = dice[1:] if dice.startswith("+") else dice
                    dg.parse(dice_group.lower())
                except Exception as err:
                    await logger.reply_error(ctx, f"Could not parse query string.\nType **{MAIN_PREFIX}roll --help** for more information.")
                    return

                if dg.sides == 20 and dg.num == 1:
                    is_d20 = True
                if dg.sides == 20 and used_advantage == False and dg.keep_mode is None:
                    if advantage == 1:
                        dg.num = 2
                        dg.keep_mode = "h"
                        dg.keep_count = 1
                    elif advantage == -1:
                        dg.num = 2
                        dg.keep_mode = "l"
                        dg.keep_count = 1
                    if advantage != 0:
                        used_advantage = True

                roll_sum = dg.roll()
                sum += roll_sum
                has_dices = True

                if len(dice_array) > 1 or len(dg.rolls) > 1:
                    description += f"Rolled "
                    for idx, val in enumerate(dg.rolls):
                        if idx in dg.kept_indices:
                            description += f"**{val}**"
                        else:
                            description += f"~~{val}~~"
                        if idx != len(dg.rolls) - 1:
                            description += ", "
                    if len(dg.rolls) > 1:
                        description += f" = **{roll_sum}**"
                    description += "\n"


        if len(dice_array) == 1 and is_d20:
            description += "> *"
            if sum == 1:
                description += random.choice(reactions.roll_1)
            elif sum <= 5:
                description += random.choice(reactions.roll_bad)
            elif sum <= 14:
                description += random.choice(reactions.roll_mid)
            elif sum <= 19:
                description += random.choice(reactions.roll_high)
            elif sum <= 20:
                description += random.choice(reactions.roll_20)
            description += f"*\n"
        elif has_dices == False:
            description += "\n> *You know you could've used a calculator, right?*\n" 

        description += f"# {sum}"

        embed = fluxer.Embed(title=reason, description=description, color=PRIMARY_COLOR)
        if ctx.platform == Platform.FLUXER:
            embed.set_author(name=ctx.raw.author.display_name, icon_url=ctx.raw.author.avatar_url)
        else:
            embed.set_author(name=ctx.raw.author.display_name, icon_url=ctx.raw.author.display_avatar.url)

        if hidden:
            await ctx.raw.author.send(embed=embed)
        else:
            await ctx.reply(embed=embed)

        roll_history[ctx.raw.author.id] = (
            dices,
            {"adv": adv, "dis": dis, "reason": reason, "hidden": hidden}
        )