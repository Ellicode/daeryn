import fluxer
from discord.ext import commands as dc

from commands.say import Say
from commands.roll import Roll
from commands.ping import Ping
from commands.handbook import Handbook
from commands.help import Help
import commands.roleplay
from utils import command

import enum

def setup(bot: fluxer.Bot | dc.Bot, platform: command.Platform):
    Ping().setup(bot, platform)
    Roll().setup(bot, platform)
    Say().setup(bot, platform)
    Handbook().setup(bot, platform)
    Help().setup(bot, platform)

    commands.roleplay.setup(bot, platform)