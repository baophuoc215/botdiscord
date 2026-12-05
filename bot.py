import os
import discord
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

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

def split_text(text, size=1900):
    return [text[i:i + size] for i in range(0, len(text), size)]

async def build_context(msg, limit=20):
    lines = []
    async for m in msg.channel.history(limit=limit):
        name = "Bot" if m.author == client.user else m.author.display_name
        text = m.clean_content.strip()
        if text:
            lines.append(f"{name}: {text}")
    lines.reverse()
    return "\n".join(lines)

@client.event
async def on_ready():
    print(f"Bot online: {client.user}")

@client.event
async def on_message(msg):
    if msg.author == client.user:
        return
    if client.user in msg.mentions or isinstance(msg.channel, discord.DMChannel):
        async with msg.channel.typing():
            try:
                context = await build_context(msg)
                r = await ai.aio.models.generate_content(
                    model=MODEL,
                    contents=f"Tin nhắn gần đây:\n{context}\n\n"
                             f"Hãy trả lời tin nhắn cuối cùng của {msg.author.display_name}.",
                    config=types.GenerateContentConfig(system_instruction=SYSTEM),
                )
                for part in split_text(r.text or "(không có phản hồi)"):
                    await msg.reply(part)
            except Exception as e:
                await msg.reply(f"Lỗi: {e}")

client.run(os.getenv("DISCORD_TOKEN"))
