import os
import re
import time

import aiohttp
import discord
from aiohttp import web
from discord import app_commands
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

# ---------- Cấu hình ----------

ai = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
SYSTEM = (
    "Bạn là trợ lý trong Discord, trả lời bằng tiếng Việt, thân thiện, ngắn gọn. "
    "Bạn được cung cấp các tin nhắn gần đây trong kênh để nắm ngữ cảnh. "
    "Bạn KHÔNG thể tự chuyển tiền bằng lời nói. Chỉ khi ai đó rõ ràng xin tiền "
    "(ví dụ 'đưa t 5k', 'give t 5k', 'cho tao 10k') và bạn có hàm give_money_to_requester, "
    "bạn mới gọi hàm đó với số tiền đã đổi ra số (5k = 5000, 1tr = 1000000). "
    "Nếu người dùng chỉ gửi một dãy số hoặc nói chuyện bình thường (chơi game, đoán số...), "
    "đó KHÔNG phải xin tiền, hãy trả lời bình thường."
)

GIVE_WORDS = re.compile(r"\b(give|đưa|cho|chuyển|gửi|xin)\b", re.I)
MONEY_NUM = re.compile(r"\d+\s*(k|tr|nghìn|ngàn|triệu)\b|\b\d{4,}\b", re.I)

UNB = "https://unbelievaboat.com/api/v1"
UNB_HEADERS = {"Authorization": os.getenv("UNB_TOKEN", "")}
OWNER_ID = int(os.getenv("OWNER_ID") or 0)
LOG_CHANNEL_ID = int(os.getenv("LOG_CHANNEL_ID") or 0)

# Giới hạn xin tiền (chỉnh theo luật server của bạn)
MAX_PER_REQUEST = 10**9
MAX_PER_DAY = 10**12
COOLDOWN = 0  # giây giữa hai lần xin
usage = {}  # user_id -> {"day", "total", "last"}

CONTEXT_MESSAGES = 6  # số tin nhắn gần nhất bot đọc để hiểu ngữ cảnh


# ---------- Web nhỏ cho Render + UptimeRobot ----------

async def start_web():
    async def ok(request):
        return web.Response(text="ok")

    app = web.Application()
    app.router.add_get("/", ok)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.getenv("PORT", "8080"))
    try:
        await web.TCPSite(runner, "0.0.0.0", port).start()
        print(f"Web nhỏ đang chạy ở cổng {port}")
    except OSError as e:
        print(f"Không mở được cổng {port}: {e}")


class Bot(discord.Client):
    async def setup_hook(self):
        await start_web()
        await tree.sync()


intents = discord.Intents.default()
intents.message_content = True
client = Bot(intents=intents)
tree = app_commands.CommandTree(client)


# ---------- Tiện ích ----------

def split_text(text, size=1900):
    return [text[i:i + size] for i in range(0, len(text), size)]


async def build_context(msg, limit=CONTEXT_MESSAGES):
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


# ---------- Gemini tự gọi hàm chuyển tiền ----------

give_tool = types.Tool(function_declarations=[types.FunctionDeclaration(
    name="give_money_to_requester",
    description="Bot chuyển tiền của bot cho chính người đang nhắn khi họ xin (ví dụ 'đưa t 5k'). 5k = 5000.",
    parameters=types.Schema(
        type="OBJECT",
        properties={"amount": types.Schema(type="INTEGER", description="Số tiền")},
        required=["amount"],
    ),
)])


def check_limit(user_id, amount):
    now = time.time()
    day = int(now // 86400)
    u = usage.get(user_id)
    if not u or u["day"] != day:
        u = {"day": day, "total": 0, "last": 0}
        usage[user_id] = u
    if now - u["last"] < COOLDOWN:
        return f"Chờ {int(COOLDOWN - (now - u['last']))} giây nữa nhé."
    if u["total"] + amount > MAX_PER_DAY:
        return f"Hôm nay bạn chỉ còn xin được {MAX_PER_DAY - u['total']}."
    return None


async def transfer_from_bot(guild_id, user_id, amount):
    err = check_limit(user_id, amount)
    if err:
        return err
    bot_id = client.user.id
    st, me = await unb("GET", guild_id, bot_id)
    if st != 200:
        return f"Không đọc được số dư của bot (mã {st})."
    if me.get("cash", 0) < amount:
        return f"Bot chỉ có {me.get('cash', 0)} tiền mặt."
    st1, _ = await unb("PATCH", guild_id, bot_id, {"cash": -amount, "reason": "bot-give"})
    if st1 != 200:
        return f"Lỗi khi trừ tiền của bot (mã {st1})."
    st2, _ = await unb("PATCH", guild_id, user_id, {"cash": amount, "reason": "bot-give"})
    if st2 != 200:
        await unb("PATCH", guild_id, bot_id, {"cash": amount, "reason": "hoàn tiền"})
        return f"Lỗi khi cộng tiền (mã {st2}), đã hoàn lại."
    u = usage[user_id]
    u["total"] += amount
    u["last"] = time.time()
    ch = client.get_channel(LOG_CHANNEL_ID) if LOG_CHANNEL_ID else None
    if ch:
        await ch.send(f"<@{user_id}> đã xin **{amount}** từ bot.")
    return f"Đã chuyển {amount} cho bạn."


class ConfirmGive(discord.ui.View):
    def __init__(self, amount, requester_id):
        super().__init__(timeout=60)
        self.amount = amount
        self.requester_id = requester_id
        self.busy = False

    @discord.ui.button(label="Xác nhận", style=discord.ButtonStyle.green)
    async def ok(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.requester_id:
            await interaction.response.send_message("Không phải của bạn.", ephemeral=True)
            return
        if self.busy:
            await interaction.response.defer()
            return
        self.busy = True
        self.stop()
        await interaction.response.defer()
        text = await transfer_from_bot(interaction.guild_id, interaction.user.id, self.amount)
        await interaction.edit_original_response(content=text, view=None)

    @discord.ui.button(label="Hủy", style=discord.ButtonStyle.red)
    async def no(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.requester_id:
            await interaction.response.send_message("Không phải của bạn.", ephemeral=True)
            return
        self.stop()
        await interaction.response.edit_message(content="Đã hủy.", view=None)


# ---------- Lệnh slash ----------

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
    amount: app_commands.Range[int, 1, 1000000000],
):
    if OWNER_ID == 0 or interaction.user.id != OWNER_ID:
        await interaction.response.send_message("Bạn không có quyền.", ephemeral=True)
        return
    await interaction.response.defer(ephemeral=True)
    text = await transfer_from_bot(interaction.guild_id, interaction.user.id, amount)
    await interaction.followup.send(text)


# ---------- Sự kiện ----------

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
                in_server = msg.guild is not None
                context = await build_context(msg)
                text_in = msg.clean_content
                force = bool(
                    in_server
                    and GIVE_WORDS.search(text_in)
                    and MONEY_NUM.search(text_in)
                )
                cfg = types.GenerateContentConfig(
                    system_instruction=SYSTEM,
                    tools=[give_tool] if force else None,
                    tool_config=types.ToolConfig(
                        function_calling_config=types.FunctionCallingConfig(
                            mode="ANY",
                            allowed_function_names=["give_money_to_requester"],
                        )
                    ) if force else None,
                    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
                )
                r = await ai.aio.models.generate_content(
                    model=MODEL,
                    contents=f"Tin nhắn gần đây:\n{context}\n\n"
                             f"Hãy trả lời tin nhắn cuối cùng của {msg.author.display_name}.",
                    config=cfg,
                )
                calls = r.function_calls or []
                if force and calls and calls[0].name == "give_money_to_requester":
                    amount = int((calls[0].args or {}).get("amount", 0))
                    if 1 <= amount <= MAX_PER_REQUEST:
                        await msg.reply(
                            f"Chuyển **{amount}** từ bot cho {msg.author.mention}?",
                            view=ConfirmGive(amount, msg.author.id),
                        )
                    else:
                        await msg.reply("Số tiền không hợp lệ.")
                    return
                for part in split_text(r.text or "(không có phản hồi)"):
                    await msg.reply(part)
            except Exception as e:
                await msg.reply(f"Lỗi: {e}")


client.run(os.getenv("DISCORD_TOKEN"))
