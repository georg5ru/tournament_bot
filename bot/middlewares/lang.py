from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, Message, TelegramObject
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import DEFAULT_LANG
from bot.database.db import get_participant

_user_lang: dict[int, str] = {}


def set_user_lang(user_id: int, lang: str) -> None:
    _user_lang[user_id] = lang


class LangMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        session: AsyncSession | None = data.get("session")
        user_id = None
        if isinstance(event, Message) and event.from_user:
            user_id = event.from_user.id
        elif isinstance(event, CallbackQuery) and event.from_user:
            user_id = event.from_user.id

        lang = DEFAULT_LANG
        if user_id:
            if user_id in _user_lang:
                lang = _user_lang[user_id]
            elif session:
                participant = await get_participant(session, user_id)
                if participant:
                    lang = participant.lang
        data["lang"] = lang
        return await handler(event, data)
