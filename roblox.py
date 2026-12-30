
import aiohttp


# CONFIGURATION ROBLOX
ROBLOX_GROUP_ID = 735202550

ROBLOX_API = "https://users.roblox.com/v1"
GROUP_API = "https://groups.roblox.com/v2"
THUMBNAILS_API = "https://thumbnails.roblox.com/v1"


# RÉCUPÉRER UN UTILISATEUR ROBLOX
async def get_roblox_user(username: str):
    username = username.strip().lstrip("@")

    if not username:
        return None

    url = f"{ROBLOX_API}/usernames/users"

    payload = {
        "usernames": [username],
        "excludeBannedUsers": True
    }

    try:
        timeout = aiohttp.ClientTimeout(total=15)

        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(url, json=payload) as response:
                if response.status != 200:
                    print(f"[ROBLOX] Erreur utilisateur : {response.status}")
                    print(await response.text())
                    return None

                data = await response.json()

        users = data.get("data", [])

        if not users:
            print(f"[ROBLOX] Utilisateur introuvable : {username}")
            return None

        user = users[0]

        return {
            "id": user["id"],
            "name": user["name"],
            "displayName": user.get("displayName", user["name"])
        }

    except Exception as error:
        print(f"[ROBLOX] Erreur utilisateur : {error}")
        return None


# VÉRIFIER SI L'UTILISATEUR EST DANS LE GROUPE
async def is_group_member(
    user_id: int,
    group_id: int = ROBLOX_GROUP_ID
):
    url = f"{GROUP_API}/users/{user_id}/groups/roles"

    params = {
        "includeLocked": "false",
        "includeNotificationPreferences": "false",
        "discoveryType": "0"
    }

    try:
        timeout = aiohttp.ClientTimeout(total=15)

        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url, params=params) as response:

                print("--------------------------------")
                print(f"[ROBLOX] Vérification du compte : {user_id}")
                print(f"[ROBLOX] Statut API : {response.status}")

                if response.status != 200:
                    print(f"[ROBLOX] Réponse : {await response.text()}")
                    print("--------------------------------")
                    return False

                data = await response.json()

        groups = data.get("data", [])

        for item in groups:
            group = item.get("group", {})
            detected_id = group.get("id")

            print(
                f"[ROBLOX] Groupe détecté : "
                f"{group.get('name')} | ID : {detected_id}"
            )

            if detected_id is not None and int(detected_id) == int(group_id):
                print("[ROBLOX] GROUPE TROUVÉ !")
                print("--------------------------------")
                return True

        print(f"[ROBLOX] Groupe {group_id} introuvable.")
        print("--------------------------------")
        return False

    except Exception as error:
        print(f"[ROBLOX] Erreur vérification : {error}")
        return False


# RÉCUPÉRER L'AVATAR ROBLOX
async def get_roblox_avatar(user_id: int):
    url = f"{THUMBNAILS_API}/users/avatar-headshot"

    params = {
        "userIds": str(user_id),
        "size": "150x150",
        "format": "Png",
        "isCircular": "false"
    }

    try:
        timeout = aiohttp.ClientTimeout(total=15)

        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url, params=params) as response:
                if response.status != 200:
                    print(f"[ROBLOX] Erreur avatar : {response.status}")
                    return None

                data = await response.json()

        results = data.get("data", [])

        if not results:
            return None

        return results[0].get("imageUrl")

    except Exception as error:
        print(f"[ROBLOX] Erreur avatar : {error}")
        return None
