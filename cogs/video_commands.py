import io
import logging

import discord
from discord.ext import commands
from moviepy.editor import VideoFileClip
from PIL import Image

from utils.image_utils import cleanup_file, save_attachment

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VideoCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_command()
    async def gifitize(self, ctx):
        try:
            video_attachment = None

            # Check if the command is replying to a message
            if ctx.message.reference:
                try:
                    replied_message = await ctx.fetch_message(ctx.message.reference.message_id)
                    if replied_message.attachments:
                        video_attachment = replied_message.attachments[0]
                except discord.NotFound:
                    logger.error("Referenced message not found.")
                except Exception as e:
                    logger.error(f"Error fetching referenced message: {str(e)}")

            # If no video in reply, check the command message itself
            if not video_attachment and ctx.message.attachments:
                video_attachment = ctx.message.attachments[0]

            # If still no video, search for the last video in the channel
            if not video_attachment:
                async for message in ctx.channel.history(limit=100):
                    if message.attachments:
                        for attachment in message.attachments:
                            if attachment.filename.lower().endswith(
                                (".mp4", ".mov", ".avi", ".webm")
                            ):
                                video_attachment = attachment
                                break
                    if video_attachment:
                        break

            if not video_attachment:
                await ctx.send("❌ No video found. Reply to one or attach one.")
                return

            if video_attachment.size > MAX_FILE_SIZE_MB * 1024 * 1024:
                await ctx.send(f"❌ Video too big! Max **{MAX_FILE_SIZE_MB}MB**.")
                return

            async with heavy_semaphore:
                await ctx.defer()
                await ctx.send("🎥 Converting to GIF... (first 20s only)")

                file_path = await save_attachment(video_attachment)

                try:
                    result_buffer = await asyncio.to_thread(self._convert_to_gif, file_path)
                    await ctx.send(file=discord.File(result_buffer, filename="converted.gif"))
                except Exception as e:
                    logger.error(f"Gifitize error: {e}")
                    await ctx.send("❌ Failed to convert video.")
                finally:
                    await cleanup_file(file_path)

                def _convert_to_gif(self, file_path: str):
                    """Heavy sync function — run in thread."""
                    video = VideoFileClip(file_path)
                    if video.duration > 20:
                        video = video.subclip(0, 20)
                    video = video.set_fps(10)

                    frames = [Image.fromarray(frame) for frame in video.iter_frames()]
                    output = io.BytesIO()
                    frames[0].save(output, format="GIF", save_all=True, append_images=frames[1:], loop=0, duration=100)
                    output.seek(0)
                    video.close()
                    return output

async def setup(bot):
    await bot.add_cog(VideoCommands(bot))