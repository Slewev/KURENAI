
import asyncio
import discord
from discord import app_commands
from discord.ext import commands

from systems.roblox import get_roblox_user, is_group_member
from database.database import get_connection

ROBLOX_GROUP_URL = "https://www.roblox.com/fr/communities/735202550/Findora-FR#!/about"


class Verification(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(
        name="verifier",
        description="Associer ton compte Roblox à Discord"
    )
    async def verifier(self, interaction: discord.Interaction):

        embed = discord.Embed(
            title="Vérification Roblox",
            description=(
                "1. Rejoins notre groupe Roblox.\n\n"
                f"[Rejoindre le groupe Findora FR]({ROBLOX_GROUP_URL})\n\n"
                "2. Clique sur le bouton ci-dessous.\n"
                "3. Entre ton nom d'utilisateur Roblox."
            ),
            color=discord.Color.dark_red()
        )

        await interaction.response.send_message(
            embed=embed,
            view=VerificationView(),
            ephemeral=True
        )


class VerificationView(discord.ui.View):

    def __init__(self):
        super().__init__(timeout=300)

    @discord.ui.button(
        label="J'ai rejoint le groupe",
        style=discord.ButtonStyle.success
    )
    async def joined(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ):
        await interaction.response.send_modal(
            RobloxUsernameModal()
        )


class RobloxUsernameModal(discord.ui.Modal):

    def __init__(self):
        super().__init__(title="Vérification Roblox")

        self.username = discord.ui.TextInput(
            label="Ton @ Roblox",
            placeholder="Exemple : Jules123",
            max_length=20
        )

        self.add_item(self.username)

    async def on_submit(self, interaction: discord.Interaction):

        username = self.username.value.strip().lstrip("@")

        await interaction.response.defer(
            ephemeral=True,
            thinking=True
        )

        try:
            user = await asyncio.wait_for(
                get_roblox_user(username),
                timeout=20
            )

            if not user:
                return await interaction.followup.send(
                    "Compte Roblox introuvable. Vérifie ton @.",
                    ephemeral=True
                )

            member = await asyncio.wait_for(
                is_group_member(user["id"]),
                timeout=20
            )

            if not member:
                return await interaction.followup.send(
                    "Je n'ai pas trouvé ce compte dans le groupe Findora FR. "
                    "Vérifie que tu as rejoint le groupe avec ce compte.",
                    ephemeral=True
                )

            with get_connection() as connection:
                connection.execute(
                    """
                    INSERT INTO accounts (
                        discord_id,
                        roblox_id,
                        roblox_username,
                        roblox_display_name
                    )
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(discord_id) DO UPDATE SET
                        roblox_id = excluded.roblox_id,
                        roblox_username = excluded.roblox_username,
                        roblox_display_name = excluded.roblox_display_name
                    """,
                    (
                        str(interaction.user.id),
                        str(user["id"]),
                        user["name"],
                        user["displayName"]
                    )
                )

            await interaction.followup.send(
                f"✅ Ton compte **@{user['name']}** est maintenant lié à Discord !",
                ephemeral=True
            )

        except asyncio.TimeoutError:
            await interaction.followup.send(
                "La vérification Roblox prend trop de temps. Réessaie dans quelques instants.",
                ephemeral=True
            )

        except Exception as error:
            print(f"[VERIFICATION] Erreur : {error}")

            await interaction.followup.send(
                "Une erreur est survenue pendant la vérification. "
                "Réessaie plus tard.",
                ephemeral=True
            )


async def setup(bot):
    await bot.add_cog(Verification(bot))
