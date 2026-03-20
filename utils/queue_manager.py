import asyncio

from config import MAX_CONCURRENT_HEAVY_COMMANDS

heavy_semaphore = asyncio.Semaphore(MAX_CONCURRENT_HEAVY_COMMANDS)
