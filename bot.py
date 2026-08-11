import os
import asyncio
import json
import struct
import discord
from discord.ext import commands, tasks


# ==========================================
# KONFIGURACJA
# ==========================================

TOKEN = os.environ["DISCORD_TOKEN"]

HOST = "PlayerrSMP.aternos.me"
PORT = 57976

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
# MINECRAFT VARINT
# ==========================================

def write_varint(value):
    data = bytearray()

    while True:
        temp = value & 0x7F
        value >>= 7

        if value != 0:
            temp |= 0x80

        data.append(temp)

        if value == 0:
            break

    return bytes(data)


async def read_varint(reader):
    value = 0
    position = 0

    while True:
        byte = await reader.readexactly(1)
        byte = byte[0]

        value |= (byte & 0x7F) << position

        if not (byte & 0x80):
            break

        position += 7

        if position >= 35:
            raise ValueError("VarInt jest za długi")

    return value


# ==========================================
# STRING
# ==========================================

def write_string(text):
    encoded = text.encode("utf-8")

    return (
        write_varint(len(encoded))
        + encoded
    )


# ==========================================
# MINECRAFT STATUS
# ==========================================

async def get_minecraft_status():

    try:

        print(
            f"🔎 Sprawdzam {HOST}:{PORT}..."
        )

        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(
                HOST,
                PORT
            ),
            timeout=10
        )

        # ----------------------------------
        # HANDSHAKE
        # ----------------------------------

        protocol_version = 767

        handshake_data = (
            write_varint(0)
            + write_varint(protocol_version)
            + write_string(HOST)
            + struct.pack(">H", PORT)
            + write_varint(1)
        )

        handshake_packet = (
            write_varint(len(handshake_data))
            + handshake_data
        )

        writer.write(handshake_packet)

        # ----------------------------------
        # STATUS REQUEST
        # ----------------------------------

        status_request = write_varint(0)

        writer.write(
            write_varint(len(status_request))
            + status_request
        )

        await writer.drain()

        # ----------------------------------
        # ODCZYT ODPOWIEDZI
        # ----------------------------------

        packet_length = await asyncio.wait_for(
            read_varint(reader),
            timeout=10
        )

        packet_data = await asyncio.wait_for(
            reader.readexactly(packet_length),
            timeout=10
        )

        # Pierwszy VarInt = packet ID
        position = 0

        packet_id = 0
        shift = 0

        while True:

            byte = packet_data[position]
            position += 1

            packet_id |= (
                (byte & 0x7F)
                << shift
            )

            if not (byte & 0x80):
                break

            shift += 7

        if packet_id != 0:

            print(
                f"❌ Nieprawidłowe Packet ID: {packet_id}"
            )

            writer.close()
            await writer.wait_closed()

            return None

        # ----------------------------------
        # STRING Z JSON
        # ----------------------------------

        json_length = 0
        shift = 0

        while True:

            byte = packet_data[position]
            position += 1

            json_length |= (
                (byte & 0x7F)
                << shift
            )

            if not (byte & 0x80):
                break

            shift += 7

        json_bytes = packet_data[
            position:position + json_length
        ]

        data = json.loads(
            json_bytes.decode("utf-8")
        )

        writer.close()

        try:
            await writer.wait_closed()
        except:
            pass

        print("✅ Minecraft odpowiedział!")

        return data

    except asyncio.TimeoutError:

        print(
            "❌ Timeout — serwer nie odpowiedział."
        )

        return None

    except ConnectionRefusedError:

        print(
            "❌ Połączenie odrzucone."
        )

        return None

    except Exception as error:

        print(
            f"❌ Błąd Minecraft: {error}"
        )

        return None


# ==========================================
# AKTUALIZACJA DISCORDA
# ==========================================

@tasks.loop(seconds=60)
async def update_channels():

    print("🔄 Aktualizuję kanały...")

    # --------------------------------------
    # KANAŁY
    # --------------------------------------

    try:

        ip_channel = await bot.fetch_channel(
            IP_CHANNEL_ID
        )

        players_channel = await bot.fetch_channel(
            PLAYERS_CHANNEL_ID
        )

    except discord.NotFound:

        print(
            "❌ Nie znaleziono kanału."
        )

        return

    except discord.Forbidden:

        print(
            "❌ Bot nie ma dostępu do kanału."
        )

        return

    # --------------------------------------
    # IP
    # --------------------------------------

    try:

        await ip_channel.edit(
            name="🌐・ɪᴘ: ᴘʟᴀʏᴇʀʀsᴍᴘ.ᴀᴛᴇʀɴᴏs.ᴍᴇ"
        )

        print(
            "✅ Kanał IP został zaktualizowany."
        )

    except discord.Forbidden:

        print(
            "❌ Bot nie ma Manage Channels!"
        )

        return

    # --------------------------------------
    # MINECRAFT
    # --------------------------------------

    data = await get_minecraft_status()

    if data is None:

        await players_channel.edit(
            name="👥・ɢʀᴀᴄᴢᴇ: offline"
        )

        print(
            "🔴 SERWER OFFLINE / BRAK ODPOWIEDZI"
        )

        return

    # --------------------------------------
    # GRACZE
    # --------------------------------------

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

    await players_channel.edit(
        name=f"👥・ɢʀᴀᴄᴢᴇ: {online}/{maximum}"
    )

    print(
        f"🟢 SERWER ONLINE | GRACZE: {online}/{maximum}"
    )


# ==========================================
# BOT GOTOWY
# ==========================================

@bot.event
async def on_ready():

    print("--------------------------------------")
    print(
        f"🤖 Bot: {bot.user}"
    )

    print(
        f"🌐 Minecraft: {HOST}:{PORT}"
    )

    print(
        "🟢 BOT DZIAŁA!"
    )

    print("--------------------------------------")

    if not update_channels.is_running():

        update_channels.start()


# ==========================================
# START
# ==========================================

bot.run(TOKEN)
