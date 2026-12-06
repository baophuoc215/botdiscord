<div align="center">

# 🤖 Discord Gemini Bot

**Chat with Gemini in Discord, and let your members ask the bot for money in plain language.**

*"give me 5k"* → confirm button → done.

[![License: MIT](https://img.shields.io/github/license/baophuoc215/botdiscord?color=1d6b58)](LICENSE)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![discord.py](https://img.shields.io/badge/discord.py-2.x-5865F2?logo=discord&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-API-4285F4?logo=google&logoColor=white)
![Railway](https://img.shields.io/badge/deploy-Railway-0B0D0E?logo=railway&logoColor=white)

[**Setup guide**](https://discordgemini.vercel.app) · [Report a bug](../../issues) · [Request a feature](../../issues)

</div>

---

## ✨ Features

- 💬 **Gemini chat**: mention the bot or DM it. It reads the last few messages so replies stay in context.
- 💸 **Ask for money in plain words**: say `@bot give me 5k` and the bot understands it with Gemini function calling.
- ✅ **Confirm button**: only the person who asked can press it, so nobody can be tricked into sending money.
- 🧾 **Money log**: every request can be posted to a log channel for moderators.
- ⚡ **Slash commands**: `/give-money`, `/bot-give`, `/myid`.
- ☁️ **24/7 on Railway**: a few variables and one deploy.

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

## 🚀 Quick start

1. **Fork** this repository.
2. Create your Discord bot at the [Developer Portal](https://discord.com/developers/applications) and turn on **Message Content Intent**.
3. Get a key at [Google AI Studio](https://aistudio.google.com/apikey).
4. Create an UnbelievaBoat token at [unbelievaboat.com/applications](https://unbelievaboat.com/applications) and authorize it for your server (otherwise you get a 403 error).
5. Deploy your fork on [Railway](https://railway.com) (**Deploy from GitHub repo**) and add the variables below.
6. Open **View logs**. When you see `Bot online`, you are done.

Full walkthrough with screenshots: **https://discordgemini.vercel.app**

### Environment variables

| Variable | Required | Description |
| --- | :---: | --- |
| `DISCORD_TOKEN` | ✅ | Discord bot token |
| `GEMINI_API_KEY` | ✅ | Gemini API key |
| `UNB_TOKEN` | for money features | UnbelievaBoat API token |
| `OWNER_ID` | for `/bot-give` | Your Discord user ID (run `/myid`) |
| `LOG_CHANNEL_ID` | optional | Channel that logs money requests |

Copy `.env.example` to `.env` to run locally:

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

- **Never commit tokens or keys.** If one leaks, reg
## 💬 A small request

If you like this project, please share it by linking to this repository
instead of re-uploading the code, so everyone gets the latest version.
Thanks! 
