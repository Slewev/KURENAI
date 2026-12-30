
import discord
from discord import app_commands
from discord.ext import commands

from database.database import get_connection


class Unlink(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(
        name="unlink",
        description="Dissocier ton compte Roblox de Discord"
    )
    async def unlink(self, interaction: discord.Interaction):

        with get_connection() as connection:
            cursor = connection.execute(
                "DELETE FROM accounts WHERE discord_id = ?",
                (str(interaction.user.id),)
            )

        if cursor.rowcount == 0:
            return await interaction.response.send_message(
                "Tu n'as aucun compte Roblox lié.",
                ephemeral=True
            )

        await interaction.response.send_message(
            "Ton compte Roblox a bien été dissocié de Discord.",
            ephemeral=True
        )


async def setup(bot):
    await bot.add_cog(Unlink(bot))
