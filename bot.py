import os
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

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)


def split_text(text, size=1900):
    return [text[i:i + size] for i in range(0, len(text), size)]


async def build_context(msg, limit=10):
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
            except Exception:
                data = {}
            return r.status, data


@tree.command(name="myid", description="Xem ID của bạn")
async def myid(interaction: discord.Interaction):
    await interaction.response.send_message(
        f"ID của bạn: `{interaction.user.id}`", ephemeral=True
    )


@tree.command(name="give-money", description="Chuyển tiền cho người khác")
@app_commands.describe(user="Người nhận", amount="Số tiền")
async def give_money(
    interaction: discord.Interaction,
    user: discord.Member,
    amount: app_commands.Range[int, 1, 1000000],
):
    if user.bot or user.id == interaction.user.id:
        await interaction.response.send_message("Không chuyển được.", ephemeral=True)
        return
    await interaction.response.defer()
    g = interaction.guild_id
    st, me = await unb("GET", g, interaction.user.id)
    if st != 200:
        await interaction.followup.send(f"Không đọc được số dư (mã {st}).")
        return
    if me.get("cash", 0) < amount:
        await interaction.followup.send("Bạn không đủ tiền mặt.")
        return
    reason = f"give-money: {interaction.user} -> {user}"
    st1, _ = await unb("PATCH", g, interaction.user.id, {"cash": -amount, "reason": reason})
    if st1 != 200:
        await interaction.followup.send(f"Lỗi khi trừ tiền (mã {st1}).")
        return
    st2, _ = await unb("PATCH", g, user.id, {"cash": amount, "reason": reason})
    if st2 == 200:
        await interaction.followup.send(
            f"{interaction.user.mention} đã chuyển {amount} cho {user.mention}."
        )
    else:
        await unb("PATCH", g, interaction.user.id, {"cash": amount, "reason": "hoàn tiền"})
        await interaction.followup.send(f"Lỗi khi cộng tiền (mã {st2}), đã hoàn lại.")


@tree.command(name="bot-give", description="Bot chuyển tiền của bot cho bạn (chỉ chủ bot)")
@app_commands.describe(amount="Số tiền")
async def bot_give(
    interaction: discord.Interaction,
    amount: app_commands.Range[int, 1, 1000000],
):
    if OWNER_ID == 0 or interaction.user.id != OWNER_ID:
        await interaction.response.send_message("Bạn không có quyền.", ephemeral=True)
        return
    await interaction.response.defer(ephemeral=True)
    g = interaction.guild_id
    bot_id = client.user.id
    st, me = await unb("GET", g, bot_id)
    if st != 200:
        await interaction.followup.send(f"Không đọc được số dư của bot (mã {st}).")
        return
    if me.get("cash", 0) < amount:
        await interaction.followup.send(f"Bot chỉ có {me.get('cash', 0)} tiền mặt.")
        return
    st1, _ = await unb("PATCH", g, bot_id, {"cash": -amount, "reason": "bot-give"})
    st2, _ = await unb("PATCH", g, interaction.user.id, {"cash": amount, "reason": "bot-give"})
    if st1 == 200 and st2 == 200:
        await interaction.followup.send(f"Đã chuyển {amount} từ bot cho bạn.")
    else:
        await interaction.followup.send(f"Có lỗi (mã {st1}/{st2}), kiểm tra lại số dư.")


@client.event
async def on_ready():
    await tree.sync()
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