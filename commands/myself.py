
import discord
from discord import app_commands
from discord.ext import commands

from database.database import get_connection
from systems.roblox import get_roblox_avatar
from config.config import BANNER_URL, COLOR_RED, BOT_NAME


class Myself(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(
        name="myself",
        description="Afficher ton profil personnel"
    )
    async def myself(self, interaction: discord.Interaction):

        with get_connection() as connection:
            account = connection.execute(
                "SELECT * FROM accounts WHERE discord_id = ?",
                (str(interaction.user.id),)
            ).fetchone()

        if not account:
            return await interaction.response.send_message(
                "Tu dois d'abord lier ton compte Roblox avec /verifier.",
                ephemeral=True
            )

        avatar = await get_roblox_avatar(int(account["roblox_id"]))

        embed = discord.Embed(
            title="Espace personnel",
            description="Voici les informations de ton compte lié.",
            color=COLOR_RED
        )

        embed.add_field(
            name="Pseudo Roblox",
            value=f"@{account['roblox_username']}",
            inline=True
        )

        embed.add_field(
            name="Nom d'affichage",
            value=account["roblox_display_name"],
            inline=True
        )

        if avatar:
            embed.set_thumbnail(url=avatar)

        embed.set_image(url=BANNER_URL)
        embed.set_footer(text=f"{BOT_NAME} • Espace personnel")

        await interaction.response.send_message(
            embed=embed,
            ephemeral=True
        )


async def setup(bot):
    await bot.add_cog(Myself(bot))
