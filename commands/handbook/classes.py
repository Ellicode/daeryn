import fluxer
import requests
from globals import BASE_ENDPOINT, MAIN_PREFIX, PRIMARY_COLOR
from utils import api, logger
from data import classes

CLASSES_ENDPOINT = "https://www.dnd5eapi.co/api/2024/classes"

async def show_class(ctx: fluxer.Message, index: str, data: dict):
    name = data.get("name")
    primary_ability = data.get("primary_ability")
    hit_die = data.get("hit_die")
    proficiencies = data.get("proficiencies")
    proficiency_choices = data.get("proficiency_choices")
    saving_throws = data.get("saving_throws")
    starting_equipment_options = data.get("starting_equipment_options")

    description = classes.class_descriptions.get(index) + "\n"
    image = classes.class_images.get(index)

    description += "\n**__Proficiencies:__**\n"
    for proficiency in proficiencies:
        description += f"- {proficiency.get("name")}\n"

    description += "\n**__Proficiency choices:__**\n"
    for choice in proficiency_choices:
        description += f"- {choice.get("desc")}\n"

    description += "\n**__Starting equipment:__**\n"
    for option in starting_equipment_options:
        description += f"{option.get("desc")}\n"

    description += f"\n**__Abilities:__**\nType **{MAIN_PREFIX}handbook classes {index} abilities** to show."

    saving_throws_text = ""
    for idx, throw in enumerate(saving_throws):
        saving_throws_text += f"{throw.get("name")}"
        if idx != len(saving_throws) - 1:
            saving_throws_text += ", "


    embed = fluxer.Embed(title=name, description=description, color=PRIMARY_COLOR)
    embed.set_image(url=image)
    embed.set_footer(text="Images from DND Beyond, data from dnd5eapi")
    embed.add_field(name="Primary ability", value=primary_ability.get("desc"), inline=True)
    embed.add_field(name="Hit die", value=f"d{hit_die}", inline=True)
    embed.add_field(name="Saving throws", value=saving_throws_text, inline=True)
    if data.get("spellcasting") != None:
        embed.add_field(name="Spellcasting ability", value= data.get("spellcasting").get("spellcasting_ability").get("name"), inline=True)

    await ctx.reply(embed=embed)

async def show_abilities(ctx: fluxer.Message, index: str, data: dict):
    image = classes.class_images.get(index)
    embed = fluxer.Embed(title=f"Abilities for {index.capitalize()}", color=PRIMARY_COLOR)

    if data.get("spellcasting") != None:
        embed.description = f"Here are details for the **{index}**'s abilities"
        abilities = data.get("spellcasting").get("info")

        for ability in abilities:
            embed.add_field(name=ability.get("name"), value=" ".join(ability.get("desc")))
    else:
        embed.description = "This class doesn't contain any spellcasting information"

    embed.set_thumbnail(url=image)
    await ctx.reply(embed=embed)

async def handle_class(ctx: fluxer.Message, query: str = "", options: str = ""):
    try:
        classes_res = await api.get(CLASSES_ENDPOINT)
        classes = classes_res.json().get("results")
        if classes == None:
            await logger.reply_error(ctx, "Invalid response format.")
            return

        classes_formatted = ""
        for idx, c in enumerate(classes):
            classes_formatted += f"**{c.get("index").capitalize()}**"
            if idx != len(classes) - 1:
                classes_formatted += ", "

        if query == None:
            await logger.reply_error(ctx, f"No class provided.\nAvailable classes are: {classes_formatted}.")
            return
        
        match = next((c for c in classes if c.get("index") == query), None)
        if match == None:
            await logger.reply_error(ctx, f"Unknown class name \"{query}\".\nAvailable classes are: {classes_formatted}.")
            return

        url = match.get("url")
        if url == None:
            await logger.reply_error(ctx, "Could not find class URL.")
            return

        if match:
            try:
                class_res = await api.get(BASE_ENDPOINT + match.get("url"))
                if options:
                    if options.lower() == "abilities" or options.lower() == "ability":
                        await show_abilities(ctx, query, class_res.json())
                    else:
                        await show_class(ctx, query, class_res.json())
                else:
                    await show_class(ctx, query, class_res.json())
            except Exception as err:
                await logger.reply_error(ctx, f"Could not fetch class.\n**{type(err).__name__}**: {err}")
                return
    except Exception as err:
        await logger.reply_error(ctx, f"Could not fetch classes.\n**{type(err).__name__}**: {err}")
        return