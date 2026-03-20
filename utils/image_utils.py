import logging
import os
import random
from io import BytesIO

import requests
from discord.ext import commands
from PIL import Image

CUM_DIR = "cum"
MAX_FILE_SIZE_MB = 8


logger = logging.getLogger(__name__)


async def get_image_url(ctx: commands.Context) -> str | None:
    """Get image URL from reply or attachments."""
    if ctx.message.reference:
        try:
            ref = await ctx.fetch_message(ctx.message.reference.message_id)
            if ref.attachments:
                return ref.attachments[0].url
        except Exception as e:
            logger.error(f"Failed to fetch replied message: {e}")

    if ctx.message.attachments:
        return ctx.message.attachments[0].url

    # fallback: last image in channel
    async for msg in ctx.channel.history(limit=50):
        if msg.attachments:
            return msg.attachments[0].url
    return None


def get_random_overlay(overlay_folder: str = CUM_DIR):
    overlay_files = [
        f
        for f in os.listdir(overlay_folder)
        if f.lower().endswith((".png", ".jpg", ".jpeg", ".gif"))
    ]
    if not overlay_files:
        raise ValueError(f"No overlay images in {overlay_folder}")
    return os.path.join(overlay_folder, random.choice(overlay_files))


def overlay_image(image_url: str, overlay_folder: str = CUM_DIR):
    """Heavy sync function — called via to_thread."""
    # Size check already done in cog, but double-check
    response = requests.get(image_url)
    if len(response.content) > MAX_FILE_SIZE_MB * 1024 * 1024:
        raise ValueError(f"Image too big (> {MAX_FILE_SIZE_MB}MB)")

    original = Image.open(BytesIO(response.content)).convert("RGBA")
    overlay_path = get_random_overlay(overlay_folder)
    overlay = Image.open(overlay_path).convert("RGBA")

    bg_w, bg_h = original.size

    # Get dimensions
    bg_width, bg_height = original_image.size
    overlay_width, overlay_height = overlay_image.size

    # Calculate minimum size based on background image
    min_width = int(bg_width * min_size_ratio)
    min_height = int(bg_height * min_size_ratio)

    # Calculate scale to achieve minimum size
    width_scale = min_width / overlay_width
    height_scale = min_height / overlay_height
    min_scale = max(width_scale, height_scale)

    # Random scaling (min_scale to 50% of background size)
    max_scale = min(0.5, bg_width / overlay_width, bg_height / overlay_height)
    scale = random.uniform(min_scale, max_scale)

    new_width = int(overlay_width * scale)
    new_height = int(overlay_height * scale)

    overlay_image = overlay_image.resize((new_width, new_height), Image.LANCZOS)

    # Random rotation
    rotation = random.randint(0, 360)
    overlay_image = overlay_image.rotate(rotation, expand=True)

    # Random position
    max_x = bg_width - new_width
    max_y = bg_height - new_height
    random_x = random.randint(0, max(0, max_x))
    random_y = random.randint(0, max(0, max_y))

    # Create a new transparent image for rotated overlay
    rotated_overlay = Image.new("RGBA", (bg_width, bg_height), (0, 0, 0, 0))
    rotated_overlay.paste(overlay_image, (random_x, random_y), overlay_image)

    # Combine the original image with the overlay
    combined_image = Image.alpha_composite(original_image, rotated_overlay)

    # Save the resulting image to a buffer
    buffer = BytesIO()
    original.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer


async def save_attachment(attachment):
    file_path = attachment.filename
    await attachment.save(file_path)
    return file_path


async def cleanup_file(file_path):
    if os.path.exists(file_path):
        os.remove(file_path)
