
import discord
from discord import app_commands
from discord.ext import commands

from database.database import get_connection
from systems.roblox import get_roblox_avatar
from systems.absences import get_absence_config


# URL PUBLIQUE DE LA BANNIERE KURENAI
BANNER_URL = "URL_DE_TA_BANNIERE"


class AbsenceModal(discord.ui.Modal, title="Demande d'absence"):

    date_debut = discord.ui.TextInput(
        label="Date de début",
        placeholder="Exemple : 30/12/2026",
        max_length=30
    )

    date_retour = discord.ui.TextInput(
        label="Date de retour",
        placeholder="Exemple : 05/01/2027",
        max_length=30
    )

    motif = discord.ui.TextInput(
        label="Motif de l'absence",
        placeholder="Explique brièvement ton absence...",
        style=discord.TextStyle.paragraph,
        max_length=500
    )

    async def on_submit(self, interaction: discord.Interaction):

        config = get_absence_config(interaction.guild_id)

        if not config or not config["role_absent"]:
            return await interaction.response.send_message(
                "Le rôle Absent n'est pas configuré.",
                ephemeral=True
            )

        role = interaction.guild.get_role(
            int(config["role_absent"])
        )

        if not role:
            return await interaction.response.send_message(
                "Le rôle Absent est introuvable.",
                ephemeral=True
            )

        try:
            await interaction.user.add_roles(
                role,
                reason="Demande d'absence"
            )

            with get_connection() as connection:
                account = connection.execute(
                    "SELECT roblox_username FROM accounts WHERE discord_id = ?",
                    (str(interaction.user.id),)
                ).fetchone()

            pseudo = account["roblox_username"] if account else "Non renseigné"

            formulaire = (
                f"Pseudo : @{pseudo}\n"
                f"Date de début : {self.date_debut.value}\n"
                f"Date de retour : {self.date_retour.value}\n"
                f"Motif : {self.motif.value}\n"
                f"+abs"
            )

            await interaction.response.send_message(
                "**Ta demande d'absence est préparée !**\n\n"
                "Copie le formulaire ci-dessous et colle-le dans "
                "le salon des absences :\n\n"
                f"```text\n{formulaire}\n```",
                ephemeral=True
            )

        except discord.Forbidden:
            await interaction.response.send_message(
                "Je n'ai pas la permission de gérer le rôle Absent.",
                ephemeral=True
            )


class MyselfView(discord.ui.View):

    def __init__(self, is_absent: bool):
        super().__init__(timeout=300)
        self.is_absent = is_absent

        if is_absent:
            self.add_item(ResumeButton())
        else:
            self.add_item(AbsenceButton())


class AbsenceButton(discord.ui.Button):

    def __init__(self):
        super().__init__(
            label="Se mettre en absence",
            style=discord.ButtonStyle.danger,
            emoji="📅"
        )

    async def callback(self, interaction: discord.Interaction):
        config = get_absence_config(interaction.guild_id)

        if not config or not config["role_absent"]:
            return await interaction.response.send_message(
                "Le système d'absence n'est pas configuré.",
                ephemeral=True
            )

        await interaction.response.send_modal(AbsenceModal())


class ResumeButton(discord.ui.Button):

    def __init__(self):
        super().__init__(
            label="Reprendre son activité",
            style=discord.ButtonStyle.success,
            emoji="✅"
        )

    async def callback(self, interaction: discord.Interaction):

        config = get_absence_config(interaction.guild_id)

        if not config or not config["role_absent"]:
            return await interaction.response.send_message(
                "Le système d'absence n'est pas configuré.",
                ephemeral=True
            )

        role = interaction.guild.get_role(
            int(config["role_absent"])
        )

        if not role:
            return await interaction.response.send_message(
                "Le rôle Absent est introuvable.",
                ephemeral=True
            )

        if role not in interaction.user.roles:
            return await interaction.response.send_message(
                "Tu n'es actuellement pas en absence.",
                ephemeral=True
            )

        try:
            await interaction.user.remove_roles(
                role,
                reason="Reprise d'activité"
            )

            await interaction.response.send_message(
                "✅ Tu as repris ton activité ! Ton rôle Absent a été retiré.",
                ephemeral=True
            )

        except discord.Forbidden:
            await interaction.response.send_message(
                "Je n'ai pas la permission de retirer ce rôle.",
                ephemeral=True
            )


class Myself(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(
        name="myself",
        description="Afficher ton espace personnel"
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

        await interaction.response.defer(ephemeral=True)

        avatar = await get_roblox_avatar(
            int(account["roblox_id"])
        )

        config = get_absence_config(interaction.guild_id)

        is_absent = False

        if config and config["role_absent"]:
            role = interaction.guild.get_role(
                int(config["role_absent"])
            )

            if role:
                is_absent = role in interaction.user.roles

        embed = discord.Embed(
            title="KURENAI • Espace personnel",
            description=(
                "Bienvenue dans ton espace personnel.\n"
                "Retrouve ici les informations de ton compte Roblox "
                "et la gestion de tes absences."
            ),
            color=discord.Color.from_rgb(139, 0, 0)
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

        embed.add_field(
            name="Statut",
            value="🔴 Absent" if is_absent else "🟢 En activité",
            inline=False
        )

        if avatar:
            embed.set_thumbnail(url=avatar)

        if BANNER_URL.startswith("https://"):
            embed.set_image(url=BANNER_URL)

        embed.set_footer(
            text="KURENAI • Findora FR"
        )

        await interaction.followup.send(
            embed=embed,
            view=MyselfView(is_absent),
            ephemeral=True
        )


async def setup(bot):
    await bot.add_cog(Myself(bot))
