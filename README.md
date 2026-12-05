# Starlight

An owner-only Discord bot that can send messages and edit your server.

**New here? Follow [SETUP.md](SETUP.md) for a step-by-step guide (create the bot, invite it, host it free 24/7).**

## Setup

1. **Create the bot** at https://discord.com/developers/applications → New Application → **Bot**.
   - Turn on **Message Content Intent** (under Privileged Gateway Intents).
   - Copy the **token**.
2. **Invite it**: OAuth2 → URL Generator → scopes `bot`. Under permissions, pick
   `Manage Server`, `Manage Channels`, `Send Messages`, `Manage Messages`, `Read Message History`, `Add Reactions`.
   Then open the generated URL.
3. **Configure**:
   ```bash
   cp .env.example .env        # paste your token into .env
   ```
   In `config.json`, set `owner_id` to your Discord user ID
   (Settings → Advanced → Developer Mode, then right-click yourself → Copy User ID).
4. **Run**:
   ```bash
   pip install -r requirements.txt
   python bot.py
   ```

## Commands (default names; you can rename them in `config.json`)

| Command | What it does |
|---|---|
| `!say [#channel] <text>` | Send a message |
| `!editmsg <message id/link> <text>` | Edit one of the bot's messages |
| `!seticon [url]` | Change the server icon (attach an image or give a URL) |
| `!setname <name>` | Rename the server |
| `!setdesc <text>` | Change the server description (needs Community) |
| `!setbanner [url]` | Change the server banner (needs Boost level 2) |
| `!renamechannel <#channel> <name>` | Rename a channel |
| `!createchannel <text/voice/category> <name>` | Create a channel |
| `!deletechannel <#channel>` | Delete a channel (asks you to confirm) |
| `!help` | List commands |

To rename a command or add aliases, edit the `commands` section in `config.json`. Change the prefix with `"prefix"`.

The bot's role must sit **above** any channels or roles it edits, and it ignores everyone except `owner_id`.
