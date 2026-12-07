<div align="center">

# 🤖 Discord Gemini Bot

**Chat with Gemini in Discord, and let your members ask the bot for money in plain language.**

*"give me 5k"* → confirm button → done.

[![License: MIT](https://img.shields.io/badge/license-MIT-1d6b58)](LICENSE)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![discord.py](https://img.shields.io/badge/discord.py-2.x-5865F2?logo=discord&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-API-4285F4?logo=google&logoColor=white)
![Cost](https://img.shields.io/badge/hosting-free-2ea44f)

[**Setup guide**](https://discordgemini.vercel.app) · [Report a bug](../../issues) · [Request a feature](../../issues)

</div>

---

## ✨ Features

- 💬 **Gemini chat**: mention the bot or DM it. It reads the last few messages so replies stay in context.
- 💸 **Ask for money in plain words**: say `@bot give me 5k` and the bot understands it with Gemini function calling.
- ✅ **Confirm button**: only the person who asked can press it, so nobody can be tricked into sending money.
- 🧾 **Money log**: every request can be posted to a log channel for moderators.
- ⚡ **Slash commands**: `/give-money`, `/bot-give`, `/myid`.
- 🆓 **Runs 24/7 for free** on Render with UptimeRobot. No credit card needed.

## 🎬 Demo

```text
You    ▸ @bot give me 5k
Bot    ▸ Send 5000 from the bot to @You?   [ Confirm ] [ Cancel ]
You    ▸ (presses Confirm)
Bot    ▸ Sent 5000 to you.
```

> 📸 Add a screenshot or GIF here: `![demo](docs/demo.gif)`

## 🧠 How it works

```mermaid
flowchart LR
    A[Member message] --> B{Asks for money?}
    B -- no --> C[Gemini replies in chat]
    B -- yes --> D[Gemini calls the transfer function]
    D --> E[Confirm button]
    E --> F[UnbelievaBoat API moves the money]
    F --> G[Log channel]
```

## 🚀 Quick start (free)

You do **not** need to edit any code.

1. **Fork** this repository.
2. Create a Discord bot at the [Developer Portal](https://discord.com/developers/applications) and turn on **Message Content Intent**.
3. Get a key at [Google AI Studio](https://aistudio.google.com/apikey).
4. Create an UnbelievaBoat token at [unbelievaboat.com/applications](https://unbelievaboat.com/applications), then open the **Authorization URL** on that page and pick your server (otherwise you get a 403 error).
5. On [Render](https://render.com), create a **Web Service** from your fork:
   - Language: **Python 3**
   - Build command: `pip install -r requirements.txt`
   - Start command: `python bot.py`
   - Region: **Ohio** or **Virginia** (Gemini may reject the Singapore IP range)
   - Instance type: **Free**
   - Add the environment variables below
6. Open the **Logs** tab. When you see `Bot online`, it is running.
7. On [UptimeRobot](https://uptimerobot.com), add an **HTTP(s)** monitor for your `https://your-service.onrender.com` address, every **5 minutes**, so Render does not put the bot to sleep.

Full walkthrough: **https://discordgemini.vercel.app**

### Environment variables

| Variable | Required | Description |
| --- | :---: | --- |
| `DISCORD_TOKEN` | ✅ | Discord bot token |
| `GEMINI_API_KEY` | ✅ | Gemini API key |
| `UNB_TOKEN` | for money features | UnbelievaBoat API token |
| `OWNER_ID` | for `/bot-give` | Your Discord user ID (run `/myid`) |
| `LOG_CHANNEL_ID` | optional | Channel that logs money requests |
| `GEMINI_MODEL` | optional | Model name, default `gemini-3.5-flash-lite` |

To run locally, copy `.env.example` to `.env`, then:

```bash
pip install -r requirements.txt
python bot.py
```

## ⌨️ Commands

| Command | Description |
| --- | --- |
| `@bot give me 5k` | Ask the bot for money (with confirm button) |
| `/give-money` | Send money to another member |
| `/bot-give` | Owner only: move money from the bot to yourself |
| `/myid` | Show your Discord user ID |

## ⚠️ Good to know

- **Never commit tokens or keys.** If one leaks, regenerate it right away.
- **Free tier limits:** Render's free plan has about 750 instance hours per month, enough for one bot running 24/7. The bot may restart now and then, and daily request counters reset when it does.
- By default there is almost no limit on requests. Tune `MAX_PER_REQUEST`, `MAX_PER_DAY` and `COOLDOWN` at the top of `bot.py` to fit your server rules.
- The bot can only give out money it actually holds in UnbelievaBoat. Transfer some to the bot first.
- Never run the same bot token in two places, or the bot will answer several times.
- UptimeRobot's free plan is for personal, non-commercial use. Read the terms of Render and UptimeRobot before relying on this setup.

## 🗺️ Roadmap

- [ ] Persistent daily limits (database)
- [ ] Per-server settings through slash commands
- [ ] English / Vietnamese language switch

## 🤝 Contributing

Issues and pull requests are welcome. For big changes, open an issue first to discuss it.

## 💬 A small request

If you like this project, please share it by linking to this repository instead of re-uploading the code, so everyone gets the latest version. A ⭐ also helps other people find it.

## 📄 License

[MIT](LICENSE)

## See Rust version: https://github.com/baophuoc215/botdiscord-rust
