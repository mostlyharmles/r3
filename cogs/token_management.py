import asyncio
import logging
from datetime import datetime, timedelta

import discord
from discord import app_commands
from discord.ext import commands

from config import POOR_ROLE_ID
from utils.database import get_user_tokens, reset_all_user_tokens, set_user_tokens

logger = logging.getLogger(__name__)


class TokenManagement(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.poor_role_id: int = POOR_ROLE_ID
        self.bot.loop.create_task(self.schedule_daily_tokens())

    @commands.Cog.listener()
    async def on_ready(self):
        logger.info("✅ TokenManagement cog loaded")

    # ====================== HELPER ======================
    async def update_poor_role(self, member: discord.Member, is_poor: bool):
        """Add or remove the Poor role based on token count."""
        guild = member.guild
        poor_role = guild.get_role(self.poor_role_id)
        if not poor_role:
            logger.warning(f"Poor role ID {self.poor_role_id} not found in {guild.name}")
            return

        try:
            if is_poor and poor_role not in member.roles:
                await member.add_roles(poor_role)
            elif not is_poor and poor_role in member.roles:
                await member.remove_roles(poor_role)
        except discord.Forbidden:
            logger.error("Missing permissions to manage Poor role!")

    # ====================== DAILY WELFARE ======================
    async def schedule_daily_tokens(self):
        await self.bot.wait_until_ready()
        while not self.bot.is_closed():
            now = datetime.now()
            midnight = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
            sleep_seconds = (midnight - now).total_seconds()

            await asyncio.sleep(sleep_seconds)
            await self.give_daily_tokens()

    async def give_daily_tokens(self, amount: int = 100):
        """Give daily welfare (+100 tokens) to everyone in the database."""
        logger.info(f"Running daily welfare payout of {amount} tokens...")
        async with aiosqlite.connect("bot_database.sqlite") as db:  # direct for mass update (fast)
            await db.execute("UPDATE user_tokens SET tokens = tokens + ?", (amount,))
            await db.commit()
        logger.info("✅ Daily welfare complete")

    # ====================== USER COMMANDS ======================
    @commands.hybrid_command(name="check_tokens", aliases=["tokens", "balance"])
    @app_commands.describe()
    async def check_tokens(self, ctx: commands.Context):
        """Show your current Gumby Token balance."""
        tokens = await get_user_tokens(ctx.author.id)
        embed = discord.Embed(
            title="💰 Your Gumby Tokens",
            description=f"You currently have **{tokens}** tokens.",
            color=0xFFD700,
        )
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="next_welfare")
    async def next_welfare(self, ctx: commands.Context):
        """Show time until next daily welfare payout."""
        now = datetime.now()
        midnight = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0)
        time_left = midnight - now
        hours, remainder = divmod(time_left.seconds, 3600)
        minutes, _ = divmod(remainder, 60)

        await ctx.send(f"⏰ Next welfare in **{hours}h {minutes}m**.")

    # ====================== ADMIN COMMANDS ======================
    @commands.hybrid_command(name="give_tokens")
    @app_commands.describe(member="Member to give tokens to", amount="Amount of tokens")
    @commands.is_owner()  # ← change to .has_permissions(administrator=True) if you prefer
    async def give_tokens(self, ctx: commands.Context, member: discord.Member, amount: int):
        """Give tokens to a user."""
        if amount <= 0:
            await ctx.send("❌ Amount must be positive.")
            return

        current = await get_user_tokens(member.id)
        new = current + amount
        is_poor = await set_user_tokens(member.id, new)

        await self.update_poor_role(member, is_poor)

        embed = discord.Embed(
            title="✅ Tokens Given",
            description=f"Gave **{amount}** tokens to {member.mention}.\nNew balance: **{new}**",
            color=0x00FF00,
        )
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="remove_tokens")
    @app_commands.describe(member="Member to remove tokens from", amount="Amount of tokens")
    @commands.is_owner()
    async def remove_tokens(self, ctx: commands.Context, member: discord.Member, amount: int):
        """Remove tokens from a user."""
        if amount <= 0:
            await ctx.send("❌ Amount must be positive.")
            return

        current = await get_user_tokens(member.id)
        new = max(0, current - amount)
        is_poor = await set_user_tokens(member.id, new)

        await self.update_poor_role(member, is_poor)

        await ctx.send(
            f"✅ Removed **{amount}** tokens from {member.mention}. New balance: **{new}**"
        )

    @commands.hybrid_command(name="give_all_tokens")
    @app_commands.describe(amount="Amount of tokens to give everyone")
    @commands.is_owner()
    async def give_all_tokens(self, ctx: commands.Context, amount: int):
        """Give tokens to EVERYONE in the database."""
        if amount <= 0:
            await ctx.send("❌ Amount must be positive.")
            return

        async with aiosqlite.connect("bot_database.sqlite") as db:
            await db.execute("UPDATE user_tokens SET tokens = tokens + ?", (amount,))
            await db.commit()

        await ctx.send(f"✅ Gave **{amount}** tokens to all users!")

    @commands.hybrid_command(name="reset_tokens")
    @app_commands.describe()
    @commands.is_owner()
    async def reset_tokens(self, ctx: commands.Context):
        """Reset ALL tokens to 0 and give everyone the Poor role."""
        await ctx.defer()
        await reset_all_user_tokens()
        await ctx.send("🔄 All tokens reset to 0.")

        # Optional: loop through members and apply poor role (uncomment if you want)
        # for member in ctx.guild.members:
        #     await self.update_poor_role(member, True)


async def setup(bot: commands.Bot):
    await bot.add_cog(TokenManagement(bot))
