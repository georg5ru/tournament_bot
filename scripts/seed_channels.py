"""Seed default required channels (edit before run)."""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bot.database.db import async_session, init_db
from bot.database.models import RequiredChannel

DEFAULT_CHANNELS = [
    # ("-1001234567890", "Канал 1", "https://t.me/channel1"),
    # ("-1001234567891", "Канал 2", "https://t.me/channel2"),
    # ("-1001234567892", "Канал 3", "https://t.me/channel3"),
]


async def seed() -> None:
    await init_db()
    async with async_session() as session:
        for i, (chat_id, title, url) in enumerate(DEFAULT_CHANNELS):
            session.add(
                RequiredChannel(
                    chat_id=chat_id, title=title, url=url, sort_order=i
                )
            )
        await session.commit()
    print(f"Added {len(DEFAULT_CHANNELS)} channels")


if __name__ == "__main__":
    asyncio.run(seed())
