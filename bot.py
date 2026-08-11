import os
import discord
from discord.ext import commands, tasks
import aiohttp

# =========================
# KONFIGURACJA
# =========================

TOKEN = os.environ["DISCORD_TOKEN"]

SERVER = "PlayerrSMP.aternos.me"

# ID kanałów głosowych
IP_CHANNEL_ID = 1536732447440511027
PLAYERS_CHANNEL_ID = 1536733649183973396

# =========================
# DISCORD
# =========================

intents = discord.Intents.default()

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)

# =========================
# SPRAWDZANIE SERWERA
# =========================

async def get_server_status():
    url = f"https://api.mcsrvstat.us/3/{SERVER}"

    try:
        timeout = aiohttp.ClientTimeout(total=10)

        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url) as response:

                if response.status != 200:
                    print(f"API error: {response.status}")
                    return None

                return await response.json()

    except Exception as error:
        print(f"Błąd API: {error}")
        return None


# =========================
# AKTUALIZACJA
# =========================

@tasks.loop(seconds=60)
async def update_channels():

    ip_channel = bot.get_channel(IP_CHANNEL_ID)
    players_channel = bot.get_channel(PLAYERS_CHANNEL_ID)

    if ip_channel is None:
        print("Nie znaleziono IP_CHANNEL_ID!")
        return

    if players_channel is None:
        print("Nie znaleziono PLAYERS_CHANNEL_ID!")
        return

    # Stałe IP
    await ip_channel.edit(
        name="🌐・ɪᴘ: ᴘʟᴀʏᴇʀsᴍᴘ.ᴀᴛᴇʀɴᴏs.ᴍᴇ"
    )

    data = await get_server_status()

    # Brak odpowiedzi
    if data is None or not data.get("online", False):

        await players_channel.edit(
            name="👥・ɢʀᴀᴄᴢᴇ: 0"
        )

        print("Serwer offline albo API nie odpowiedziało.")
        return

    # Liczba graczy
    players = data.get("players", {})

    online = players.get("online", 0)
    maximum = players.get("max", 0)

    await players_channel.edit(
        name=f"👥・ɢʀᴀᴄᴢᴇ: {online}/{maximum}"
    )

    print(f"Gracze: {online}/{maximum}")


# =========================
# BOT GOTOWY
# =========================

@bot.event
async def on_ready():

    print("--------------------------------")
    print(f"🤖 Zalogowano jako: {bot.user}")
    print(f"🌐 Serwer: {SERVER}")
    print("🟢 Bot działa!")
    print("--------------------------------")

    if not update_channels.is_running():
        update_channels.start()


# =========================
# START
# =========================

bot.run(TOKEN)
