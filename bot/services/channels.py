import logging
import re
from typing import Any

from aiogram import Bot
from aiogram.enums import ChatMemberStatus, ChatType
from aiogram.exceptions import TelegramAPIError, TelegramBadRequest
from aiogram.types import ChatMemberRestricted

logger = logging.getLogger(__name__)

SUBSCRIBED_STATUSES = frozenset(
    {
        ChatMemberStatus.MEMBER.value,
        ChatMemberStatus.ADMINISTRATOR.value,
        ChatMemberStatus.CREATOR.value,
    }
)

BOT_ADMIN_ERRORS = (
    "member list is inaccessible",
    "chat admin required",
    "not enough rights",
    "need administrator",
)


def username_from_url(url: str) -> str | None:
    if not url:
        return None
    match = re.search(r"(?:https?://)?(?:t\.me|telegram\.me)/([A-Za-z0-9_]+)/?", url)
    if not match:
        return None
    name = match.group(1)
    if name.lower() in {"joinchat", "c", "s", "+", "share"}:
        return None
    return f"@{name}"


def normalize_chat_id_candidates(chat_id: str, url: str = "") -> list[int | str]:
    candidates: list[int | str] = []
    raw = (chat_id or "").strip()

    if raw:
        if raw.startswith("@"):
            candidates.append(raw)
        elif raw.lstrip("-").isdigit():
            candidates.append(int(raw))
            candidates.append(raw)
        else:
            candidates.append(raw)

    username = username_from_url(url)
    if username and username not in candidates:
        candidates.append(username)

    # Deduplicate while preserving order
    seen: set[Any] = set()
    unique: list[int | str] = []
    for item in candidates:
        if item not in seen:
            seen.add(item)
            unique.append(item)
    return unique


async def resolve_channel_chat_id(bot: Bot, chat_id: str, url: str = "") -> int:
    last_error: Exception | None = None
    for candidate in normalize_chat_id_candidates(chat_id, url):
        try:
            chat = await bot.get_chat(candidate)
            if chat.type not in (ChatType.CHANNEL, ChatType.SUPERGROUP, ChatType.GROUP):
                logger.warning("Chat %s is type %s, expected channel/group", candidate, chat.type)
            return chat.id
        except TelegramAPIError as e:
            last_error = e
            logger.debug("get_chat failed for %s: %s", candidate, e)

    if last_error:
        raise last_error
    raise ValueError("Cannot resolve channel chat_id")


def is_user_subscribed(member: Any) -> bool:
    status = member.status
    if isinstance(status, ChatMemberStatus):
        status = status.value

    if status in SUBSCRIBED_STATUSES:
        return True

    if status == ChatMemberStatus.RESTRICTED.value:
        return isinstance(member, ChatMemberRestricted) and member.is_member

    return False


def is_bot_admin_error(error: TelegramAPIError) -> bool:
    message = str(error).lower()
    return any(fragment in message for fragment in BOT_ADMIN_ERRORS)


async def verify_bot_can_check_members(bot: Bot, chat_id: int | str) -> tuple[bool, str]:
    me = await bot.get_me()
    try:
        bot_member = await bot.get_chat_member(chat_id=chat_id, user_id=me.id)
        status = bot_member.status
        if isinstance(status, ChatMemberStatus):
            status = status.value
        if status not in (ChatMemberStatus.ADMINISTRATOR.value, ChatMemberStatus.CREATOR.value):
            return (
                False,
                "Бот должен быть администратором канала с правом просмотра участников.",
            )
        return True, ""
    except TelegramBadRequest as e:
        if is_bot_admin_error(e):
            return (
                False,
                "Telegram не даёт проверять подписку: добавьте бота админом канала.",
            )
        return False, str(e)
    except TelegramAPIError as e:
        return False, str(e)
