import os
from dotenv import load_dotenv

load_dotenv()

# Configuration Discord
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")

# Identité du bot
BOT_NAME = "KURENAI"

# Configuration Roblox
ROBLOX_GROUP_ID = 735202550
ROBLOX_GROUP_URL = "https://www.roblox.com/fr/communities/735202550/Findora-FR#!/about"

# Couleurs des embeds
COLOR_RED = 0x8B0000
COLOR_DARK_RED = 0x4B0000
COLOR_BLACK = 0x121212

# Préfixe des commandes classiques
PREFIX = "+" 
