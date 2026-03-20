# utils/database.py
import aiosqlite

from config import DATABASE_PATH


async def init_db():
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            """CREATE TABLE IF NOT EXISTS user_tokens
                     (user_id INTEGER PRIMARY KEY, tokens INTEGER)"""
        )
        await db.commit()


async def get_user_tokens(user_id: int) -> int:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        async with db.execute(
            "SELECT tokens FROM user_tokens WHERE user_id = ?", (user_id,)
        ) as cursor:
            result = await cursor.fetchone()
            return result[0] if result else 0


async def set_user_tokens(user_id: int, tokens: int) -> bool:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO user_tokens (user_id, tokens) VALUES (?, ?)",
            (user_id, tokens),
        )
        await db.commit()
        return tokens == 0


async def reset_all_user_tokens() -> int:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute("UPDATE user_tokens SET tokens = 0")
        affected = cursor.rowcount
        await db.commit()
        return affected
