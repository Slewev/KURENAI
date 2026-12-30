
from database.database import get_connection


def get_absence_config(guild_id: int):
    with get_connection() as connection:
        return connection.execute(
            "SELECT * FROM absence_config WHERE guild_id = ?",
            (str(guild_id),)
        ).fetchone()


def save_absence_config(
    guild_id: int,
    role_absent: int = None,
    role_gerant: int = None,
    salon_absence: int = None
):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO absence_config (
                guild_id,
                role_absent,
                role_gerant,
                salon_absence
            )
            VALUES (?, ?, ?, ?)
            ON CONFLICT(guild_id) DO UPDATE SET
                role_absent = COALESCE(excluded.role_absent, role_absent),
                role_gerant = COALESCE(excluded.role_gerant, role_gerant),
                salon_absence = COALESCE(excluded.salon_absence, salon_absence)
            """,
            (
                str(guild_id),
                str(role_absent) if role_absent else None,
                str(role_gerant) if role_gerant else None,
                str(salon_absence) if salon_absence else None
            )
        )


def create_absence_request(
    discord_id: int,
    date_debut: str,
    date_retour: str,
    motif: str
):
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO absences (
                discord_id,
                date_debut,
                date_retour,
                motif
            )
            VALUES (?, ?, ?, ?)
            """,
            (str(discord_id), date_debut, date_retour, motif)
        )

        return cursor.lastrowid
