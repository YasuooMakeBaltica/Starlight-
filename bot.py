"""Starlight - an owner-only Discord bot for sending messages and editing the server.

Every command name and the prefix are set in config.json.
"""

import json
import os
from pathlib import Path

import aiohttp
import discord
from discord.ext import commands
from dotenv import load_dotenv

# ---------- Config ----------
BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR / ".env")

with open(BASE_DIR / "config.json", encoding="utf-8") as f:
    CONFIG = json.load(f)

TOKEN = os.getenv("DISCORD_TOKEN")
OWNER_ID = int(CONFIG.get("owner_id", 0))
PREFIX = CONFIG.get("prefix", "!")


def cmd(key: str) -> dict:
    """Return the name and aliases for a command from config.json."""
    entry = CONFIG.get("commands", {}).get(key, {})
    return {"name": entry.get("name", key), "aliases": entry.get("aliases", [])}


# ---------- Bot setup ----------
intents = discord.Intents.default()
intents.message_content = True  # needed for prefix commands

bot = commands.Bot(
    command_prefix=PREFIX,
    intents=intents,
    owner_id=OWNER_ID or None,
    help_command=None,
)


@bot.check
async def only_owner(ctx: commands.Context) -> bool:
    """Every command is locked to the owner in config.json."""
    return ctx.author.id == OWNER_ID


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (ID: {bot.user.id}) | prefix: {PREFIX}")
    if not OWNER_ID:
        print("WARNING: owner_id is 0 in config.json, so nobody can use commands.")


@bot.event
async def on_command_error(ctx: commands.Context, error: commands.CommandError):
    if isinstance(error, (commands.CheckFailure, commands.CommandNotFound)):
        return  # silently ignore non-owners and unknown commands
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.reply(f"Missing argument: `{error.param.name}`. Try `{PREFIX}{cmd('help')['name']}`.")
        return
    if isinstance(error, commands.BadArgument):
        await ctx.reply(f"Bad argument: {error}")
        return
    original = getattr(error, "original", error)
    if isinstance(original, discord.Forbidden):
        await ctx.reply("I don't have permission to do that (check my role permissions/position).")
        return
    await ctx.reply(f"Error: `{original}`")
    raise error


# ---------- Helpers ----------
async def get_image_bytes(ctx: commands.Context, url: str | None) -> bytes | None:
    """Get image bytes from an attachment on the message, or from a URL."""
    if ctx.message.attachments:
        return await ctx.message.attachments[0].read()
    if url:
        async with aiohttp.ClientSession() as session:
            async with session.get(url.strip("<>")) as resp:
                if resp.status != 200:
                    raise commands.BadArgument(f"Couldn't download image (HTTP {resp.status}).")
                return await resp.read()
    return None


def guild_only(ctx: commands.Context) -> discord.Guild:
    if ctx.guild is None:
        raise commands.NoPrivateMessage()
    return ctx.guild


# ---------- Messages ----------
@bot.command(**cmd("say"))
async def say(ctx: commands.Context, channel: discord.TextChannel | None = None, *, text: str):
    """Send a message. Usage: !say [#channel] <text>"""
    target = channel or ctx.channel
    await target.send(text)
    if target != ctx.channel:
        await ctx.message.add_reaction("✅")
    else:
        try:
            await ctx.message.delete()  # hide your command so it looks like the bot spoke
        except discord.Forbidden:
            pass


@bot.command(**cmd("editmsg"))
async def editmsg(ctx: commands.Context, message: discord.Message, *, text: str):
    """Edit one of the bot's messages. Usage: !editmsg <message_id or link> <new text>"""
    if message.author != bot.user:
        await ctx.reply("I can only edit my own messages.")
        return
    await message.edit(content=text)
    await ctx.message.add_reaction("✅")


# ---------- Server editing ----------
@bot.command(**cmd("seticon"))
async def seticon(ctx: commands.Context, url: str | None = None):
    """Change the server icon. Attach an image or give a URL."""
    guild = guild_only(ctx)
    data = await get_image_bytes(ctx, url)
    if data is None:
        await ctx.reply("Attach an image or give an image URL.")
        return
    await guild.edit(icon=data)
    await ctx.reply("Server icon updated.")


@bot.command(**cmd("setname"))
async def setname(ctx: commands.Context, *, name: str):
    """Rename the server. Usage: !setname <new name>"""
    guild = guild_only(ctx)
    await guild.edit(name=name)
    await ctx.reply(f"Server renamed to **{name}**.")


@bot.command(**cmd("setdesc"))
async def setdesc(ctx: commands.Context, *, description: str):
    """Change the server description (requires a Community server)."""
    guild = guild_only(ctx)
    if "COMMUNITY" not in guild.features:
        await ctx.reply("Server descriptions need Community enabled (Server Settings → Enable Community).")
        return
    await guild.edit(description=description)
    await ctx.reply("Server description updated.")


@bot.command(**cmd("setbanner"))
async def setbanner(ctx: commands.Context, url: str | None = None):
    """Change the server banner (requires Boost level 2). Attach an image or give a URL."""
    guild = guild_only(ctx)
    if "BANNER" not in guild.features:
        await ctx.reply("This server can't have a banner yet (needs Boost level 2).")
        return
    data = await get_image_bytes(ctx, url)
    if data is None:
        await ctx.reply("Attach an image or give an image URL.")
        return
    await guild.edit(banner=data)
    await ctx.reply("Server banner updated.")


# ---------- Channels ----------
@bot.command(**cmd("renamechannel"))
async def renamechannel(ctx: commands.Context, channel: discord.abc.GuildChannel, *, name: str):
    """Rename a channel. Usage: !renamechannel <#channel or id> <new name>"""
    old = channel.name
    await channel.edit(name=name)
    await ctx.reply(f"Renamed **{old}** → **{channel.name}**.")


@bot.command(**cmd("createchannel"))
async def createchannel(ctx: commands.Context, kind: str, *, name: str):
    """Create a channel. Usage: !createchannel <text|voice|category> <name>"""
    guild = guild_only(ctx)
    kind = kind.lower()
    category = getattr(ctx.channel, "category", None)
    if kind == "text":
        ch = await guild.create_text_channel(name, category=category)
    elif kind == "voice":
        ch = await guild.create_voice_channel(name, category=category)
    elif kind == "category":
        ch = await guild.create_category(name)
    else:
        await ctx.reply("Type must be `text`, `voice` or `category`.")
        return
    await ctx.reply(f"Created {kind} channel {ch.mention if kind != 'category' else ch.name}.")


@bot.command(**cmd("deletechannel"))
async def deletechannel(ctx: commands.Context, channel: discord.abc.GuildChannel):
    """Delete a channel (asks for confirmation). Usage: !deletechannel <#channel or id>"""
    confirm_msg = await ctx.reply(f"Delete **{channel.name}**? Type `yes` within 15 seconds.")

    def check(m: discord.Message) -> bool:
        return m.author == ctx.author and m.channel == ctx.channel and m.content.lower() == "yes"

    try:
        await bot.wait_for("message", check=check, timeout=15)
    except TimeoutError:
        await confirm_msg.edit(content="Cancelled.")
        return
    name = channel.name
    await channel.delete(reason=f"Deleted by {ctx.author}")
    if channel != ctx.channel:
        await ctx.reply(f"Deleted **{name}**.")


# ---------- Help ----------
@bot.command(**cmd("help"))
async def help_cmd(ctx: commands.Context):
    """Show all commands."""
    lines = []
    for c in sorted(bot.commands, key=lambda c: c.name):
        alias = f" (aliases: {', '.join(c.aliases)})" if c.aliases else ""
        lines.append(f"`{PREFIX}{c.name}`{alias} - {c.help or ''}")
    await ctx.reply("\n".join(lines))


if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit("DISCORD_TOKEN missing. Copy .env.example to .env and add your token.")
    bot.run(TOKEN)
