
import sqlite3
from pathlib import Path

# Chemin de la base de données
DATABASE_PATH = Path("data/kurenai.sqlite3")


def get_connection():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def init_database():
    with get_connection() as connection:

        # Comptes Roblox liés aux comptes Discord
        connection.execute("""
            CREATE TABLE IF NOT EXISTS accounts (
                discord_id TEXT PRIMARY KEY,
                roblox_id TEXT NOT NULL,
                roblox_username TEXT NOT NULL,
                roblox_display_name TEXT,
                verified INTEGER DEFAULT 1
            )
        """)

        # Configuration des absences
        connection.execute("""
            CREATE TABLE IF NOT EXISTS absence_config (
                guild_id TEXT PRIMARY KEY,
                role_absent TEXT,
                role_gerant TEXT,
                salon_absence TEXT
            )
        """)

        # Statut des membres
        connection.execute("""
            CREATE TABLE IF NOT EXISTS member_status (
                discord_id TEXT PRIMARY KEY,
                status TEXT DEFAULT 'active'
            )
        """)

        # Demandes d'absence
        connection.execute("""
            CREATE TABLE IF NOT EXISTS absences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                discord_id TEXT NOT NULL,
                date_debut TEXT NOT NULL,
                date_retour TEXT NOT NULL,
                motif TEXT NOT NULL,
                status TEXT DEFAULT 'pending'
            )
        """)

        connection.commit()
