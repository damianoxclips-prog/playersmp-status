import os
import aiohttp
import discord
from discord.ext import commands, tasks

# ==========================================
# KONFIGURACJA
# ==========================================

TOKEN = os.environ["DISCORD_TOKEN"]

SERVER = "PlayerrSMP.aternos.me:57976"

IP_CHANNEL_ID = 1536732447440511027
PLAYERS_CHANNEL_ID = 1536733649183973396


# ==========================================
# DISCORD
# ==========================================

intents = discord.Intents.default()

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)


# ==========================================
# SPRAWDZANIE MINECRAFTA
# ==========================================

async def get_server_status():

    url = (
        "https://api.mcstatus.io/v2/status/java/"
        + SERVER
        + "?query=false&timeout=10"
    )

    try:

        timeout = aiohttp.ClientTimeout(total=15)

        async with aiohttp.ClientSession(
            timeout=timeout
        ) as session:

            async with session.get(url) as response:

                print(
                    f"MCSTATUS HTTP: {response.status}"
                )

                if response.status != 200:

                    print(
                        "❌ mcstatus.io zwróciło błąd."
                    )

                    return None

                data = await response.json()

                print(
                    f"MCSTATUS ONLINE: "
                    f"{data.get('online')}"
                )

                return data

    except Exception as error:

        print(
            f"❌ Błąd mcstatus.io: {error}"
        )

        return None


# ==========================================
# POBIERANIE KANAŁÓW
# ==========================================

async def get_channels():

    try:

        ip_channel = await bot.fetch_channel(
            IP_CHANNEL_ID
        )

        players_channel = await bot.fetch_channel(
            PLAYERS_CHANNEL_ID
        )

        return ip_channel, players_channel

    except discord.NotFound:

        print(
            "❌ Nie znaleziono kanału!"
        )

        return None, None

    except discord.Forbidden:

        print(
            "❌ Bot nie ma dostępu do kanału!"
        )

        return None, None

    except discord.HTTPException as error:

        print(
            f"❌ Discord API error: {error}"
        )

        return None, None


# ==========================================
# AKTUALIZACJA GRACZY
# ==========================================

@tasks.loop(seconds=300)
async def update_players():

    print(
        "🔄 Sprawdzam graczy..."
    )

    ip_channel, players_channel = (
        await get_channels()
    )

    if players_channel is None:

        return

    data = await get_server_status()

    # ======================================
    # BRAK ODPOWIEDZI
    # ======================================

    if data is None:

        new_name = "👥・ɢʀᴀᴄᴢᴇ: offline"

        if players_channel.name != new_name:

            try:

                await players_channel.edit(
                    name=new_name
                )

                print(
                    f"✅ Zmieniono kanał na: {new_name}"
                )

            except discord.HTTPException as error:

                print(
                    f"❌ Discord: {error}"
                )

        return

    # ======================================
    # SERWER ONLINE
    # ======================================

    if data.get("online") is True:

        players = data.get(
            "players",
            {}
        )

        online = players.get(
            "online",
            0
        )

        maximum = players.get(
            "max",
            0
        )

        new_name = (
            f"👥・ɢʀᴀᴄᴢᴇ: "
            f"{online}/{maximum}"
        )

        if players_channel.name != new_name:

            try:

                await players_channel.edit(
                    name=new_name
                )

                print(
                    f"✅ Zmieniono kanał na: {new_name}"
                )

            except discord.HTTPException as error:

                print(
                    f"❌ Discord: {error}"
                )

        else:

            print(
                f"ℹ️ Kanał już ma nazwę: {new_name}"
            )

    # ======================================
    # SERWER OFFLINE
    # ======================================

    else:

        print(
            "🔴 SERWER OFFLINE"
        )

        new_name = (
            "👥・ɢʀᴀᴄᴢᴇ: offline"
        )

        if players_channel.name != new_name:

            try:

                await players_channel.edit(
                    name=new_name
                )

                print(
                    f"✅ Zmieniono kanał na: {new_name}"
                )

            except discord.HTTPException as error:

                print(
                    f"❌ Discord: {error}"
                )


# ==========================================
# BOT GOTOWY
# ==========================================

@bot.event
async def on_ready():

    print(
        "--------------------------------"
    )

    print(
        f"🤖 Bot: {bot.user}"
    )

    print(
        f"🌐 Serwer: {SERVER}"
    )

    print(
        "🟢 BOT DZIAŁA!"
    )

    print(
        "--------------------------------"
    )

    # ======================================
    # KANAŁ IP — USTAWIAMY TYLKO RAZ
    # ======================================

    ip_channel, players_channel = (
        await get_channels()
    )

    if ip_channel:

        new_ip_name = (
            "🌐・ɪᴘ: ᴘʟᴀʏᴇʀʀsᴍᴘ.ᴀᴛᴇʀɴᴏs.ᴍᴇ"
        )

        if ip_channel.name != new_ip_name:

            try:

                await ip_channel.edit(
                    name=new_ip_name
                )

                print(
                    "✅ Kanał IP ustawiony."
                )

            except discord.HTTPException as error:

                print(
                    f"❌ Nie można zmienić kanału IP: "
                    f"{error}"
                )

        else:

            print(
                "ℹ️ Kanał IP już jest ustawiony."
            )

    # ======================================
    # START
    # ======================================

    if not update_players.is_running():

        update_players.start()


# ==========================================
# START BOTA
# ==========================================

if not TOKEN:

    raise RuntimeError(
        "❌ Brakuje DISCORD_TOKEN w Railway!"
    )

bot.run(TOKEN)
