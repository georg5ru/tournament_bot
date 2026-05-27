import logging
from dataclasses import dataclass, field
from typing import Any

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError, TelegramBadRequest

from bot.database.models import RequiredChannel
from bot.services.channels import (
    is_bot_admin_error,
    is_user_subscribed,
    normalize_chat_id_candidates,
    resolve_channel_chat_id,
)

logger = logging.getLogger(__name__)


@dataclass
class SubscriptionCheckResult:
    all_subscribed: bool
    missing_channels: list[str] = field(default_factory=list)
    bot_config_errors: list[str] = field(default_factory=list)


async def _get_member_with_fallback(
    bot: Bot, channel: RequiredChannel, user_id: int
) -> tuple[Any | None, TelegramAPIError | None]:
    last_error: TelegramAPIError | None = None

    # Prefer resolved numeric id from DB + URL username fallback
    candidates = normalize_chat_id_candidates(channel.chat_id, channel.url)
    try:
        resolved = await resolve_channel_chat_id(bot, channel.chat_id, channel.url)
        if resolved not in candidates:
            candidates.insert(0, resolved)
    except TelegramAPIError as e:
        last_error = e
        logger.warning("Could not resolve chat_id for %s: %s", channel.title, e)

    seen: set[int | str] = set()
    for chat_id in candidates:
        if chat_id in seen:
            continue
        seen.add(chat_id)
        try:
            return await bot.get_chat_member(chat_id=chat_id, user_id=user_id), None
        except TelegramBadRequest as e:
            last_error = e
            logger.info(
                "getChatMember failed channel=%s chat_id=%s user=%s: %s",
                channel.title,
                chat_id,
                user_id,
                e,
            )
        except TelegramAPIError as e:
            last_error = e
            logger.warning(
                "getChatMember error channel=%s chat_id=%s user=%s: %s",
                channel.title,
                chat_id,
                user_id,
                e,
            )

    return None, last_error


async def check_user_subscriptions(
    bot: Bot, user_id: int, channels: list[RequiredChannel]
) -> SubscriptionCheckResult:
    missing: list[str] = []
    config_errors: list[str] = []

    for channel in channels:
        member, error = await _get_member_with_fallback(bot, channel, user_id)

        if error is not None:
            if is_bot_admin_error(error):
                config_errors.append(
                    f"«{channel.title}»: бот не может проверить подписку "
                    f"(нужны права администратора в канале)."
                )
            else:
                config_errors.append(f"«{channel.title}»: {error}")
            continue

        if member is None or not is_user_subscribed(member):
            missing.append(channel.title)
            logger.info(
                "User %s not subscribed to %s (status=%s)",
                user_id,
                channel.title,
                getattr(member, "status", "unknown"),
            )

    if config_errors:
        return SubscriptionCheckResult(
            all_subscribed=False,
            missing_channels=missing,
            bot_config_errors=config_errors,
        )

    return SubscriptionCheckResult(
        all_subscribed=len(missing) == 0,
        missing_channels=missing,
    )
