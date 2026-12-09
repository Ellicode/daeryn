import fluxer
from commands import help
from commands.say import Say
from commands.roll import Roll
from commands.ping import Ping
from commands.handbook import Handbook
from commands.help import Help

def setup(bot: fluxer.Bot):
    Ping().setup(bot)
    Roll().setup(bot)
    Say().setup(bot)
    Handbook().setup(bot)
    Help().setup(bot)
