import os
import discord
from google import genai
from dotenv import load_dotenv

load_dotenv()
ai = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = "gemini-3.5-flash-lite"

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

chats = {}  # nhớ lịch sử theo từng kênh / DM

def split_text(text, size=1900):
    return [text[i:i + size] for i in range(0, len(text), size)]

@client.event
async def on_ready():
    print(f"Bot online: {client.user}")

@client.event
async def on_message(msg):
    if msg.author == client.user:
        return
    if client.user in msg.mentions or isinstance(msg.channel, discord.DMChannel):
        prompt = msg.clean_content.replace(f"@{client.user.name}", "").strip()
        if not prompt:
            return
        chat = chats.setdefault(msg.channel.id, ai.aio.chats.create(model=MODEL))
        async with msg.channel.typing():
            try:
                r = await chat.send_message(prompt)
                for part in split_text(r.text or "(không có phản hồi)"):
                    await msg.reply(part)
            except Exception as e:
                await msg.reply(f"Lỗi: {e}")

client.run(os.getenv("DISCORD_TOKEN"))