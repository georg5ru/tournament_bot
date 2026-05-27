import logging
from datetime import datetime, timedelta, timezone

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError
from aiogram.types import ChatInviteLink
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import INVITE_LINK_EXPIRE_HOURS, PRIVATE_CHANNEL_ID
from bot.database.db import get_game_channel
from bot.services.channels import resolve_channel_chat_id

logger = logging.getLogger(__name__)


async def create_one_time_invite(
    bot: Bot,
    session: AsyncSession,
    game: str,
) -> ChatInviteLink | None:
    target_chat_id = PRIVATE_CHANNEL_ID
    game_channel = await get_game_channel(session, game)
    if game_channel:
        target_chat_id = game_channel.chat_id

    if not target_chat_id:
        logger.error("Target channel is not set for game: %s", game)
        return None

    expire = datetime.now(timezone.utc) + timedelta(hours=INVITE_LINK_EXPIRE_HOURS)
    try:
        chat_id = await resolve_channel_chat_id(
            bot,
            target_chat_id,
            game_channel.url if game_channel else "",
        )
        return await bot.create_chat_invite_link(
            chat_id=chat_id,
            member_limit=1,
            expire_date=expire,
        )
    except TelegramAPIError as e:
        logger.exception("createChatInviteLink failed: %s", e)
        return None
