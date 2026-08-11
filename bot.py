import os
import discord
from discord.ext import commands, tasks
import aiohttp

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

    url = f"https://api.mcsrvstat.us/3/{SERVER}"

    headers = {
        "User-Agent": "PlayerSMP-Status-Bot/1.0"
    }

    try:

        timeout = aiohttp.ClientTimeout(total=15)

        async with aiohttp.ClientSession(timeout=timeout) as session:

            async with session.get(
                url,
                headers=headers
            ) as response:

                print(f"API HTTP: {response.status}")

                if response.status != 200:
                    print("❌ API nie odpowiedziało poprawnie.")
                    return None

                data = await response.json()

                print("✅ Otrzymano odpowiedź API.")

                return data

    except Exception as error:

        print(f"❌ Błąd API: {error}")

        return None


# ==========================================
# AKTUALIZACJA KANAŁÓW
# ==========================================

@tasks.loop(seconds=60)
async def update_channels():

    print("🔄 Aktualizuję kanały...")

    try:

        ip_channel = await bot.fetch_channel(
            IP_CHANNEL_ID
        )

        players_channel = await bot.fetch_channel(
            PLAYERS_CHANNEL_ID
        )

    except discord.NotFound:

        print("❌ Nie znaleziono kanału. Sprawdź ID!")

        return

    except discord.Forbidden:

        print("❌ Bot nie ma dostępu do kanału!")

        return

    except discord.HTTPException as error:

        print(f"❌ Discord API error: {error}")

        return

    # ======================================
    # KANAŁ IP
    # ======================================

    try:

        await ip_channel.edit(
            name="🌐・ɪᴘ: ᴘʟᴀʏᴇʀʀsᴍᴘ.ᴀᴛᴇʀɴᴏs.ᴍᴇ"
        )

        print("✅ Kanał IP został zaktualizowany.")

    except discord.Forbidden:

        print("❌ Brak Manage Channels dla kanału IP!")

        return

    # ======================================
    # SPRAWDZENIE SERWERA
    # ======================================

    data = await get_server_status()

    if data is None:

        try:

            await players_channel.edit(
                name="👥・ɢʀᴀᴄᴢᴇ: ?"
            )

        except discord.Forbidden:

            print(
                "❌ Brak Manage Channels dla kanału graczy!"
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

        try:

            await players_channel.edit(
                name=f"👥・ɢʀᴀᴄᴢᴇ: {online}/{maximum}"
            )

            print(
                f"🟢 SERWER ONLINE | GRACZE: {online}/{maximum}"
            )

        except discord.Forbidden:

            print(
                "❌ Brak Manage Channels dla kanału graczy!"
            )

    # ======================================
    # SERWER OFFLINE
    # ======================================

    else:

        try:

            await players_channel.edit(
                name="👥・ɢʀᴀᴄᴢᴇ: 0"
            )

            print("🔴 SERWER OFFLINE")

        except discord.Forbidden:

            print(
                "❌ Brak Manage Channels dla kanału graczy!"
            )


# ==========================================
# BOT GOTOWY
# ==========================================

@bot.event
async def on_ready():

    print("--------------------------------------")
    print(f"🤖 Bot: {bot.user}")
    print(f"🌐 Minecraft: {SERVER}")
    print(f"🆔 Bot ID: {bot.user.id}")
    print("🟢 BOT DZIAŁA!")
    print("--------------------------------------")

    if not update_channels.is_running():

        update_channels.start()


# ==========================================
# START
# ==========================================

if not TOKEN:

    raise RuntimeError(
        "❌ Brakuje DISCORD_TOKEN w Railway!"
    )

bot.run(TOKEN)
