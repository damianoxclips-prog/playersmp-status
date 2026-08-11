import os
import discord
from discord.ext import commands, tasks
import aiohttp

TOKEN = os.environ["DISCORD_TOKEN"]

SERVER = "PlayerSMP.aternos.me"

IP_CHANNEL_ID = 123456789012345678
PLAYERS_CHANNEL_ID = 123456789012345678

intents = discord.Intents.default()

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)


async def get_server_status():
    url = f"https://api.mcsrvstat.us/3/{SERVER}"

    headers = {
        "User-Agent": "PlayerSMP-Status-Bot/1.0"
    }

    try:
        timeout = aiohttp.ClientTimeout(total=15)

        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url, headers=headers) as response:

                print(f"API HTTP: {response.status}")

                if response.status != 200:
                    print("API nie odpowiedziało poprawnie.")
                    return None

                data = await response.json()

                print(f"API odpowiedź: {data}")

                return data

    except Exception as error:
        print(f"Błąd API: {error}")
        return None


@tasks.loop(seconds=60)
async def update_channels():

    ip_channel = bot.get_channel(IP_CHANNEL_ID)
    players_channel = bot.get_channel(PLAYERS_CHANNEL_ID)

    if ip_channel is None:
        print("❌ Nie znaleziono kanału IP!")
        return

    if players_channel is None:
        print("❌ Nie znaleziono kanału graczy!")
        return

    # IP
    await ip_channel.edit(
        name="🌐・ɪᴘ: ᴘʟᴀʏᴇʀsᴍᴘ.ᴀᴛᴇʀɴᴏs.ᴍᴇ"
    )

    data = await get_server_status()

    if data is None:
        await players_channel.edit(
            name="👥・ɢʀᴀᴄᴢᴇ: ?"
        )
        return

    if data.get("online") is True:

        players = data.get("players", {})

        online = players.get("online", 0)
        maximum = players.get("max", 0)

        await players_channel.edit(
            name=f"👥・ɢʀᴀᴄᴢᴇ: {online}/{maximum}"
        )

        print(f"🟢 Gracze: {online}/{maximum}")

    else:

        await players_channel.edit(
            name="👥・ɢʀᴀᴄᴢᴇ: 0"
        )

        print("🔴 Minecraft jest offline")


@bot.event
async def on_ready():

    print("--------------------------------")
    print(f"🤖 Bot: {bot.user}")
    print(f"🌐 Minecraft: {SERVER}")
    print("🟢 Bot działa!")
    print("--------------------------------")

    if not update_channels.is_running():
        update_channels.start()


bot.run(TOKEN)
