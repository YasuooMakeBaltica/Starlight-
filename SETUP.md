# Starlight – Step-by-step setup

## Part 1: Create the bot on Discord (about 2 minutes)

1. Go to https://discord.com/developers/applications and log in.
2. Click **New Application** (top right), name it `Starlight`, tick the box, then click **Create**.
3. On the **General Information** page, you can upload a bot avatar and add a description. Copy the **Application ID**, because you'll need it in Part 2.
4. In the left menu, click **Bot**.
   - Click **Reset Token**, then **Yes, do it!**, then **Copy**.
     **Keep this token secret.** Anyone who has it controls your bot. Don't post it on Discord, in GitHub, or in a chat.
   - Scroll down to **Privileged Gateway Intents** and turn on **Message Content Intent**. Then click **Save Changes**.
   - (Optional) Turn off **Public Bot** so only you can invite it.

## Part 2: Invite it to your server

Paste this link in your browser, replacing `YOUR_APP_ID` with the Application ID from step 3:

```
https://discord.com/oauth2/authorize?client_id=YOUR_APP_ID&scope=bot&permissions=76912
```

Pick your server, then click **Authorize**. The link gives the bot only the permissions it needs:
View Channels, Send Messages, Manage Messages, Read Message History, Add Reactions, Manage Channels and Manage Server.

Then go to **Server Settings → Roles** and drag the **Starlight** role near the top. The bot can only edit channels and settings below its own role.

## Part 3: Host it 24/7 (free)

Free Discord-bot hosts usually give you a "panel". The steps are the same on most of them:

1. Make a free account and create a **Python** server/bot (Python 3.10 or newer).
2. Upload these files (from GitHub: **Code → Download ZIP**, then unzip):
   `bot.py`, `config.json`, `requirements.txt`
3. Create a file called `.env` on the host with this one line:
   ```
   DISCORD_TOKEN=paste-your-token-here
   ```
   If the panel has an **Environment variables** / **Startup** tab, you can add `DISCORD_TOKEN` there instead.
4. Set the startup / main file to `bot.py`. Most panels install `requirements.txt` automatically; if not, run `pip install -r requirements.txt` in the console.
5. Click **Start**. When the console shows `Logged in as Starlight#...`, the bot is online.
6. In your server, type `!help`.

Some free hosts need you to click **Renew** every few days, or the bot stops. Check your host's rules.

### Updating the bot later
When you change the code on GitHub, upload the changed files to the host again and click **Restart**.
