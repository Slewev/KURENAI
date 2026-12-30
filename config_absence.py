
import discord
from discord import app_commands
from discord.ext import commands

from systems.absences import save_absence_config, get_absence_config


class ConfigAbsence(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(
        name="config_absence",
        description="Configurer le système des absences"
    )
    @app_commands.checks.has_permissions(administrator=True)
    @app_commands.describe(
        role_absent="Rôle attribué aux membres absents",
        role_gerant="Rôle des gérants absence à mentionner",
        salon_absence="Salon de réception des demandes"
    )
    async def config_absence(
        self,
        interaction: discord.Interaction,
        role_absent: discord.Role,
        role_gerant: discord.Role,
        salon_absence: discord.TextChannel
    ):

        save_absence_config(
            guild_id=interaction.guild_id,
            role_absent=role_absent.id,
            role_gerant=role_gerant.id,
            salon_absence=salon_absence.id
        )

        embed = discord.Embed(
            title="Configuration des absences",
            description="La configuration a bien été enregistrée.",
            color=discord.Color.dark_red()
        )

        embed.add_field(
            name="Rôle absent",
            value=role_absent.mention,
            inline=True
        )

        embed.add_field(
            name="Gérants absence",
            value=role_gerant.mention,
            inline=True
        )

        embed.add_field(
            name="Salon des demandes",
            value=salon_absence.mention,
            inline=False
        )

        await interaction.response.send_message(
            embed=embed,
            ephemeral=True
        )


async def setup(bot):
    await bot.add_cog(ConfigAbsence(bot))
