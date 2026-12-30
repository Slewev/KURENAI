
import discord
from discord.ext import commands
from dotenv import load_dotenv
import os

from database.database import init_database
from systems.absences import get_absence_config

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")


class KurenaiBot(commands.Bot):

    async def setup_hook(self):

        init_database()
        print("Base de données KURENAI initialisée.")

        extensions = [
            "commands.verifier",
            "commands.unlink",
            "commands.myself",
            "commands.config_absence"
        ]

        for extension in extensions:
            try:
                await self.load_extension(extension)
                print(f"[OK] {extension}")

            except Exception as error:
                print(f"[ERREUR] {extension} : {error}")

        try:
            synced = await self.tree.sync()
            print(f"{len(synced)} commandes synchronisées.")

        except Exception as error:
            print(f"Erreur de synchronisation : {error}")

    async def on_ready(self):

        print("--------------------------------")
        print(f"KURENAI est connecté : {self.user}")
        print("--------------------------------")

    async def on_message(self, message):

        if message.author.bot or not message.guild:
            return

        try:
            config = get_absence_config(message.guild.id)

            if config and config["salon_absence"]:

                salon_id = int(config["salon_absence"])

                if message.channel.id == salon_id:

                    content = message.content.strip()

                    if content.lower().endswith("+abs"):

                        await message.add_reaction("✅")

                        formulaire = content[:-4].strip()

                        embed = discord.Embed(
                            title="Nouvelle demande d'absence",
                            description=formulaire,
                            color=discord.Color.from_rgb(139, 0, 0)
                        )

                        embed.add_field(
                            name="Membre",
                            value=message.author.mention,
                            inline=False
                        )

                        role_id = config["role_gerant"]

                        mention = (
                            f"<@&{role_id}>"
                            if role_id else None
                        )

                        await message.channel.send(
                            content=mention,
                            embed=embed,
                            allowed_mentions=discord.AllowedMentions(
                                roles=True
                            )
                        )

                    else:
                        await message.add_reaction("❌")

                        try:
                            await message.author.send(
                                "Ta demande d'absence n'a pas été "
                                "transmise : tu as oublié +abs."
                            )
                        except discord.Forbidden:
                            pass

        except Exception as error:
            print(f"[ABSENCES] Erreur : {error}")

        await self.process_commands(message)


intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = KurenaiBot(
    command_prefix="+",
    intents=intents
)


if not TOKEN:
    raise RuntimeError(
        "Token Discord absent du fichier .env"
    )


bot.run(TOKEN)
