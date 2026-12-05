import os
import time
import discord
import aiohttp
from discord import app_commands
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()
ai = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = "gemini-3.5-flash-lite"
SYSTEM = (
    "Bạn là trợ lý trong Discord, trả lời bằng tiếng Việt, thân thiện, ngắn gọn. "
    "Bạn được cung cấp các tin nhắn gần đây trong kênh để nắm ngữ cảnh."
)

UNB = "https://unbelievaboat.com/api/v1"
UNB_HEADERS = {"Authorization": os.getenv("UNB_TOKEN", "")}
OWNER_ID = int(os.getenv("OWNER_ID") or 0)
LOG_CHANNEL_ID = int(os.getenv("LOG_CHANNEL_ID") or 0)

MAX_PER_REQUEST = 10**9
MAX_PER_DAY = 10**12
COOLDOWN = 0  # giây
usage = {}  # user_id -> {"day", "total", "last"}

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)


def split_text(text, size=1900):
    return [text[i:i + size] for i in range(0, len(text), size)]


async def build_context(msg, limit=7):
    lines = []
    async for m in msg.channel.history(limit=limit):
        name = "Bot" if m.author == client.user else m.author.display_name
        text = m.clean_content.strip()
        if text:
            lines.append(f"{name}: {text}")
    lines.reverse()
    return "\n".join(lines)


async def unb(method, guild_id, user_id, json=None):
    async with aiohttp.ClientSession() as s:
        async with s.request(
            method,
            f"{UNB}/guilds/{guild_id}/users/{user_id}",
            headers=UNB_HEADERS,
            json=json,
        ) as r:
            try:
                data = await r.json()
            except Exc