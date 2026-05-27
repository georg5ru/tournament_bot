import logging
from collections.abc import AsyncGenerator

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from bot.config import DATABASE_URL
from bot.database.models import (
    ActionLog,
    Base,
    GameChannel,
    Participant,
    RegistrationStatus,
    RequiredChannel,
)

logger = logging.getLogger(__name__)

engine = create_async_engine(DATABASE_URL, echo=False)
async_session = async_sessionmaker(engine, expire_on_commit=False)


async def init_db() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        yield session


async def log_action(
    session: AsyncSession,
    action: str,
    user_id: int | None = None,
    details: str | None = None,
) -> None:
    session.add(ActionLog(user_id=user_id, action=action, details=details))
    await session.commit()


async def get_participant(session: AsyncSession, user_id: int) -> Participant | None:
    result = await session.execute(
        select(Participant).where(Participant.user_id == user_id)
    )
    return result.scalar_one_or_none()


async def get_active_channels(session: AsyncSession) -> list[RequiredChannel]:
    result = await session.execute(
        select(RequiredChannel)
        .where(RequiredChannel.is_active.is_(True))
        .order_by(RequiredChannel.sort_order, RequiredChannel.id)
    )
    return list(result.scalars().all())


async def get_game_channel(session: AsyncSession, game: str) -> GameChannel | None:
    result = await session.execute(
        select(GameChannel).where(
            GameChannel.game == game,
            GameChannel.is_active.is_(True),
        )
    )
    return result.scalar_one_or_none()


async def get_stats(session: AsyncSession) -> dict[str, int]:
    result = await session.execute(select(Participant))
    participants = list(result.scalars().all())
    total = len(participants)
    approved = sum(1 for p in participants if p.status == RegistrationStatus.APPROVED.value)
    pending = sum(
        1
        for p in participants
        if p.status == RegistrationStatus.PENDING_SUBSCRIPTION.value
    )
    not_subscribed = pending
    return {
        "total": total,
        "approved": approved,
        "pending": pending,
        "not_subscribed": not_subscribed,
    }
