from . import classes
from utils import logger
from utils.command import Command, Context, Option, OPT_ENUM
from utils.option import OPT_STRING

CHAPTERS = ["class"]
chapters_formatted = ""
for idx, chap in enumerate(CHAPTERS):
    chapters_formatted += f"**{chap.capitalize()}**"
    if idx != len(CHAPTERS) - 1:
        chapters_formatted += ", " 

class Handbook(Command):
    def __init__(self):
        super().__init__("handbook")
        self.description = "Searches the Dungeons and Dragons 5th edition player's handbook."
        self.long_description = "Data from dnd5eapi"
        self.options = [
            Option("chapter", 
                description=f"The main handbook category to look for.", 
                type=OPT_ENUM,
                options=CHAPTERS
            ),
            Option("query",
                description="The search query inside of the chapter. The available subcategories are dependent of each parent chapter.",
                type=OPT_STRING
            ),
            Option("options",
                description="Extra options to pass to the command. They are dependent on the parent chapter.",
                type=OPT_STRING
            )
        ]
        self.aliases = [
            "hb",
            "hadbook",
            "handbok",
            "hndbook",
            "handboo",
            "hadndbook",
            "wiki"
        ]
        self.category = "Gameplay"

    async def callback(self, ctx: Context, chapter: str = "", query: str = "", options: str = ""):
        if chapter == "" or chapter == None:
            await logger.reply_error(ctx, f"No chapter specified. Available chapters are: {chapters_formatted}")
            return
        
        if chapter.lower() == "class" or chapter.lower() == "classes":
            await classes.handle_class(ctx, query, options)
        else:
            await logger.reply_error(ctx, f"Unknown category. Available chapters are: {chapters_formatted}")