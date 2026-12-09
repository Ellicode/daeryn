import fluxer
import datetime

async def log_error(ctx: fluxer.Message, msg: str = "An unknown error occured"):
    out = "> [!CAUTION]\n"
    lines = msg.split("\n")
    for idx, line in enumerate(lines):
        out += f"> {line}"
        if idx != len(lines) - 1:
            out += "\n"

    now = datetime.datetime.now()
    time = now.strftime("%H:%M:%S")

    cleaned_msg = msg.replace("\n", " ")
    cleaned_msg = cleaned_msg.replace("**", "")
    cleaned_msg = cleaned_msg.replace("`", "")

    print(f"\033[41m ERROR \033[40;31m🭛\033[37m {time} \033[0m {cleaned_msg}")
    await ctx.reply(out)