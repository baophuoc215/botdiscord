# Discord Gemini Bot + UnbelievaBoat

A Discord bot that chats using Gemini and lets members request money from the bot in plain language ("give me 5k") or with slash commands: `/give-money`, `/bot-give`, `/myid`. Open source (MIT).

**Step-by-step setup guide:** https://discordgemini.vercel.app

## What you need

- A GitHub account and a [Railway](https://railway.com) account
- A Discord server where you have Administrator permission, with the UnbelievaBoat bot already added
- A Discord bot token from the [Developer Portal](https://discord.com/developers/applications) (turn on **Message Content Intent**)
- A Gemini API key from [aistudio.google.com/apikey](https://aistudio.google.com/apikey)
- An UnbelievaBoat API token from [unbelievaboat.com/applications](https://unbelievaboat.com/applications). You must also authorize your application for your server using the Authorization URL on that page, otherwise requests fail with a 403 error.

## Quick start

1. Click **Fork** on this repository.
2. Deploy your fork on Railway (**Deploy from GitHub repo**).
3. Add these variables in the **Variables** tab (see `.env.example`):
   - `DISCORD_TOKEN`: your Discord bot token
   - `GEMINI_API_KEY`: your Gemini API key
   - `UNB_TOKEN`: your UnbelievaBoat API token
   - `OWNER_ID`: your Discord user ID (run `/myid` to find it), needed for `/bot-give`
   - `LOG_CHANNEL_ID`: a channel ID where money requests are logged (optional)
4. Open **View logs**. When you see `Bot online`, it is running.

## Commands

| Command | What it does |
| --- | --- |
| `@bot give me 5k` | The bot asks you to confirm, then sends you 5,000 from its own balance |
| `/give-money` | Send money to another member |
| `/bot-give` | Bot owner only: move money from the bot to yourself |
| `/myid` | Show your Discord user ID |

## Notes

- **Never commit tokens or API keys.** If one leaks, regenerate it immediately.
- By default there is almost no limit on how much a member can request. Adjust `MAX_PER_REQUEST`, `MAX_PER_DAY` and `COOLDOWN` at the top of `bot.py` to match your server rules.
- The bot can only give out the money it holds in UnbelievaBoat. Transfer some to the bot first.
- Do not run the same bot token in two places, or the bot will reply multiple times.

## License

MIT. See the `LICENSE` file.
