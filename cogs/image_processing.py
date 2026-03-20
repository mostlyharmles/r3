import asyncio
import logging

import discord
from discord import app_commands
from discord.ext import commands

from config import MAX_FILE_SIZE_MB
from utils.image_utils import get_image_url, overlay_image
from utils.queue_manager import heavy_semaphore

logger = logging.getLogger(__name__)


class ImageProcessing(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_command()
    @app_commands.describe()
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def glaze(self, ctx: commands.Context):
        image_url = await get_image_url(ctx)
        if not image_url:
            await ctx.send("No image found.")
            return

        # NEW: size check + async queue
        if (
            ctx.message.attachments
            and ctx.message.attachments[0].size > MAX_FILE_SIZE_MB * 1024 * 1024
        ):
            await ctx.send(f"❌ File too big! Max {MAX_FILE_SIZE_MB}MB.")
            return

        async with heavy_semaphore:
            await ctx.send("🖼️ Glazing... (this can take a few seconds)")
            try:
                result_buffer = await asyncio.to_thread(overlay_image, image_url, "cum/")
                await ctx.send(file=discord.File(result_buffer, filename="glazed.png"))
            except Exception as e:
                logger.error(f"Glaze error: {e}")
                await ctx.send("❌ Glaze failed (probably bad image).")


async def setup(bot):
    await bot.add_cog(ImageProcessing(bot))
