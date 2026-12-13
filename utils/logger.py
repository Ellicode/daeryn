import datetime
from utils.command import Context, Platform

COLOR_RED = 1
COLOR_GREEN = 2
COLOR_YELLOW = 3
COLOR_BLUE = 4

def log(msg: str, color: int = 4, prefix: str = "INFO", platform: Platform = None):
    now = datetime.datetime.now()
    time = now.strftime("%H:%M:%S")

    cleaned_msg = msg.replace("\n", " ")

    if platform != None:
        print(f"\033[10{color}m {prefix} \033[48;2;180;190;254;9{color}m🭛\033[30m {platform} \033[38;2;180;190;254;40m🭛\033[37m {time} \033[0m {cleaned_msg}")
    else:
        print(f"\033[10{color}m {prefix} \033[40;9{color}m🭛\033[37m {time} \033[0m {cleaned_msg}")

def info(msg: str, platform: Platform = None):
    log(msg, color=COLOR_BLUE, prefix="INFO", platform=platform)

def error(msg: str, platform: Platform = None):
    log(msg, color=COLOR_RED, prefix="ERROR",  platform=platform)

async def reply_error(ctx: Context, msg: str = "An unknown error occured"):
    if ctx.platform == Platform.FLUXER:
        out = "> [!CAUTION]\n"
        lines = msg.split("\n")
        for idx, line in enumerate(lines):
            out += f"> {line}"
            if idx != len(lines) - 1:
                out += "\n"
    else:
        out = f":x: {msg}"

    error(msg, platform=ctx.platform)
    await ctx.raw.reply(out)