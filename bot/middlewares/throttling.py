import time
from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, Message, TelegramObject

from bot.config import THROTTLE_RATE
from bot.locales import t


class ThrottlingMiddleware(BaseMiddleware):
    def __init__(self, rate: float = THROTTLE_RATE) -> None:
        self.rate = rate
        self._last: dict[int, float] = {}

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user_id = None
        lang = "ru"
        if isinstance(event, Message) and event.from_user:
            user_id = event.from_user.id
            lang = data.get("lang", "ru")
        elif isinstance(event, CallbackQuery) and event.from_user:
            user_id = event.from_user.id
            lang = data.get("lang", "ru")

        if user_id is not None:
            now = time.monotonic()
            last = self._last.get(user_id, 0.0)
            if now - last < self.rate:
                if isinstance(event, Message):
                    await event.answer(t(lang, "throttled"))
                elif isinstance(event, CallbackQuery):
                    await event.answer(t(lang, "throttled"), show_alert=True)
                return None
            self._last[user_id] = now

        return await handler(event, data)
