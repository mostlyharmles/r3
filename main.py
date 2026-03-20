import asyncio
import logging
import os
import traceback

import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

from utils.database import init_db

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

# === LOGGING SETUP ===
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[logging.FileHandler("retardbot.log"), logging.StreamHandler()],
)
logger = logging.getLogger(__name__)

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)


@bot.event
async def on_ready():
    logger.info(f"{bot.user} is online and watching OMEGA-RETARD")
    activity = discord.Activity(type=discord.ActivityType.watching, name="OMEGA-RETARD")
    await bot.change_presence(activity=activity)


# === OWNER SYNC COMMAND (run this after changes) ===
@bot.hybrid_command(name="sync", description="Sync slash commands")
@app_commands.describe(guild="Sync only to this server (faster for testing)")
@commands.is_owner()
async def sync(ctx: commands.Context, guild: bool = False):
    await ctx.defer()
    if guild:
        await bot.tree.sync(guild=ctx.guild)
        await ctx.send("✅ Synced to this server only!")
    else:
        await bot.tree.sync()
        await ctx.send("✅ Synced globally (may take up to 1 hour)")
    logger.info("Command tree synced.")


async def load_extensions():
    extensions = [
        "cogs.image_commands",
        "cogs.text_commands",
        "cogs.message_listener",
        "cogs.image_processing",
        "cogs.blackjack",
        "cogs.video_commands",
        "cogs.face_detection",
        "cogs.token_management",
    ]
    for ext in extensions:
        try:
            await bot.load_extension(ext)
            logger.info(f"Loaded {ext}")
        except Exception as e:
            logger.error(f"Failed to load {ext}: {e}")
            traceback.print_exc()


async def setup_bot():
    logger.info("Initializing database...")
    await init_db()  # ← now async!
    logger.info("Database ready.")
    await load_extensions()


@bot.event
async def setup_hook():
    await setup_bot()


async def main():
    async with bot:
        await bot.start(TOKEN)


if __name__ == "__main__":
    asyncio.run(main())
