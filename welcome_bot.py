"""
Discord Welcome Bot
--------------------
Greets new members with:
  1. A message posted in a welcome channel (mentions the user, shows member count)
  2. A direct message (DM) sent to the new member (gracefully handles DMs-off)

Requirements:
  pip install discord.py

Environment variables:
  DISCORD_BOT_TOKEN     - required. Your bot's token from the Discord Developer Portal.
  WELCOME_CHANNEL_NAME  - optional. Name of the text channel to post in (default: "welcome").

Run:
  python welcome_bot.py
"""

import os
import discord
from discord.ext import commands

DISCORD_BOT_TOKEN = os.environ.get("DISCORD_BOT_TOKEN")
WELCOME_CHANNEL_NAME = os.environ.get("WELCOME_CHANNEL_NAME", "welcome")

if not DISCORD_BOT_TOKEN:
    raise SystemExit(
        "Missing DISCORD_BOT_TOKEN environment variable. "
        "Set it before running: export DISCORD_BOT_TOKEN=your_token_here"
    )

# Intents: we need members intent to receive on_member_join events.
intents = discord.Intents.default()
intents.members = True
intents.message_content = False

bot = commands.Bot(command_prefix="!", intents=intents)


def build_channel_embed(member: discord.Member) -> discord.Embed:
    embed = discord.Embed(
        title=f"Welcome to {member.guild.name}! 🎉",
        description=(
            f"Hey {member.mention}, we're glad you're here!\n\n"
            f"You're member **#{member.guild.member_count}**.\n"
            "Take a moment to check out the rules and introduce yourself."
        ),
        color=discord.Color.blurple(),
    )
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.set_footer(text=f"Joined {member.guild.name}")
    return embed


def build_dm_embed(member: discord.Member) -> discord.Embed:
    embed = discord.Embed(
        title=f"Welcome to {member.guild.name}!",
        description=(
            f"Hi {member.name}, thanks for joining **{member.guild.name}**!\n\n"
            "If you have any questions, feel free to reach out to the moderators. "
            "We hope you enjoy your stay!"
        ),
        color=discord.Color.green(),
    )
    return embed


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")
    print(f"Watching for new members. Welcome channel name: '{WELCOME_CHANNEL_NAME}'")


@bot.event
async def on_member_join(member: discord.Member):
    guild = member.guild

    # 1. Post in the welcome channel
    channel = discord.utils.get(guild.text_channels, name=WELCOME_CHANNEL_NAME)
    if channel is not None:
        try:
            await channel.send(embed=build_channel_embed(member))
        except discord.Forbidden:
            print(f"[WARN] Missing permission to send messages in #{channel.name}")
    else:
        print(f"[WARN] No channel named '{WELCOME_CHANNEL_NAME}' found in guild '{guild.name}'")

    # 2. Send a DM to the new member (may fail if they have DMs disabled)
    try:
        await member.send(embed=build_dm_embed(member))
    except discord.Forbidden:
        print(f"[INFO] Could not DM {member} — they may have DMs disabled.")


if __name__ == "__main__":
    bot.run(DISCORD_BOT_TOKEN)
