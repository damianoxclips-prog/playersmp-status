import os
import aiohttp
import discord
from discord.ext import commands, tasks

TOKEN = os.environ["DISCORD_TOKEN"]

SERVER = "PlayerrSMP.aternos.me:57976"

IP_CHANNEL_ID = 1536732447440511027
PLAYERS_CHANNEL_ID = 1536733649183973396

intents = discord.Intents.default()

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)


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

                print(f"MCSTATUS HTTP: {response.status}")

                if response.status != 200:
                    print("❌ mcstatus.io zwróciło błąd")
                    return None

                data = await response.json()

                print(
                    f"MCSTATUS ONLINE: "
                    f"{data.get('online')}"
                )

                return data

    except Exception as error:

        print(f"❌ Błąd mcstatus.io: {error}")

        return None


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

        print("❌ Nie znaleziono kanału!")
        return None, None

    except discord.Forbidden:

        print("❌ Bot nie ma dostępu do kanału!")
        return None, None

    except Exception as error:

        print(f"❌ Discord error: {error}")
        return None, None


@tasks.loop(seconds=300)
async def update_players():

    print("🔄 Sprawdzam graczy...")

    ip_channel, players_channel = await get_channels()

    if players_channel is None:
        return

    data = await get_server_status()

    if data is None:

        print("🔴 Brak odpowiedzi serwera")

        try:

            await players_channel.edit(
                name="👥・ɢʀᴀᴄᴢᴇ: offline"
            )

        except discord.HTTPException as error:

            print(f"❌ Discord: {error}")

        return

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
                f"🟢 ONLINE | GRACZE: "
                f"{online}/{maximum}"
            )

        except discord.HTTPException as error:

            print(f"❌ Discord: {error}")

    else:

        print("🔴 SERWER OFFLINE")

        try:

            await players_channel.edit(
                name="👥・ɢʀᴀᴄᴢᴇ: offline"
            )

        except discord.HTTPException as error:

            print(f"❌ Discord: {error}")


@bot.event
async def on_ready():

    print("--------------------------------")
    print(f"🤖 Bot: {bot.user}")
    print(f"🌐 Serwer: {SERVER}")
    print("🟢 BOT DZIAŁA!")
    print("--------------------------------")

    # IP ustawiamy tylko raz
    ip_channel, players_channel = await get_channels()

    if ip_channel:

        try:

            await ip_channel.edit(
                name="🌐・ɪᴘ: ᴘʟᴀʏᴇʀʀsᴍᴘ.ᴀᴛᴇʀɴᴏs.ᴍᴇ"
            )

            print("✅ Kanał IP ustawiony.")

        except discord.HTTPException as error:

            print(
                f"❌ Nie można zmienić kanału IP: {error}"
            )

    if not update_players.is_running():

        update_players.start()


bot.run(TOKEN)
