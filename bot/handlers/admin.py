from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile, Message
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import ADMIN_IDS
from bot.database.db import get_active_channels, get_stats, log_action
from bot.database.models import GameChannel, Participant, RequiredChannel
from bot.locales import t
from bot.services.export import (
    fetch_all_participants,
    participants_to_csv,
    participants_to_xlsx,
)
from bot.services.channels import resolve_channel_chat_id, verify_bot_can_check_members
from bot.states import AdminStates

router = Router(name="admin")


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


@router.message(Command("admin"))
async def cmd_admin(message: Message, session: AsyncSession, lang: str) -> None:
    if not message.from_user or not is_admin(message.from_user.id):
        await message.answer(t(lang, "admin_only"))
        return
    stats = await get_stats(session)
    await message.answer(
        t(
            lang,
            "admin_menu",
            total=stats["total"],
            approved=stats["approved"],
            pending=stats["pending"],
        )
    )


@router.message(Command("stats"))
async def cmd_stats(message: Message, session: AsyncSession, lang: str) -> None:
    if not message.from_user or not is_admin(message.from_user.id):
        await message.answer(t(lang, "admin_only"))
        return
    stats = await get_stats(session)
    await message.answer(
        f"📊 Статистика / Stats\n\n"
        f"Всего регистраций: {stats['total']}\n"
        f"Прошли проверку: {stats['approved']}\n"
        f"Не подписались (ожидают): {stats['not_subscribed']}"
    )


@router.message(Command("participants"))
async def cmd_participants(message: Message, session: AsyncSession, lang: str) -> None:
    if not message.from_user or not is_admin(message.from_user.id):
        await message.answer(t(lang, "admin_only"))
        return
    result = await session.execute(
        select(Participant).order_by(Participant.registration_date.desc()).limit(20)
    )
    rows = list(result.scalars().all())
    if not rows:
        await message.answer("Список пуст / Empty list")
        return
    lines = []
    for p in rows:
        lines.append(
            f"#{p.user_id} @{p.username or '—'} | {p.nickname} | {p.game} | "
            f"{p.status} | sub:{p.subscription_verified} | invite:{p.invite_link_issued}"
        )
    await message.answer("Последние 20 участников:\n\n" + "\n".join(lines))


@router.message(Command("export_csv"))
async def cmd_export_csv(message: Message, session: AsyncSession, lang: str) -> None:
    if not message.from_user or not is_admin(message.from_user.id):
        await message.answer(t(lang, "admin_only"))
        return
    participants = await fetch_all_participants(session)
    data = participants_to_csv(participants)
    await message.answer_document(
        BufferedInputFile(data, filename="participants.csv"),
        caption=f"Экспорт: {len(participants)} записей",
    )


@router.message(Command("export_xlsx"))
async def cmd_export_xlsx(message: Message, session: AsyncSession, lang: str) -> None:
    if not message.from_user or not is_admin(message.from_user.id):
        await message.answer(t(lang, "admin_only"))
        return
    participants = await fetch_all_participants(session)
    data = participants_to_xlsx(participants)
    await message.answer_document(
        BufferedInputFile(data, filename="participants.xlsx"),
        caption=f"Экспорт: {len(participants)} записей",
    )


@router.message(Command("broadcast"))
async def cmd_broadcast(message: Message, session: AsyncSession, lang: str) -> None:
    if not message.from_user or not is_admin(message.from_user.id):
        await message.answer(t(lang, "admin_only"))
        return
    if not message.reply_to_message:
        await message.answer(t(lang, "admin_broadcast_usage"))
        return

    result = await session.execute(select(Participant.user_id))
    user_ids = [row[0] for row in result.all()]
    sent = 0
    failed = 0
    for uid in user_ids:
        try:
            await message.bot.copy_message(
                chat_id=uid,
                from_chat_id=message.chat.id,
                message_id=message.reply_to_message.message_id,
            )
            sent += 1
        except Exception:
            failed += 1
    await log_action(session, "broadcast", message.from_user.id, f"sent={sent} failed={failed}")
    await message.answer(t(lang, "admin_broadcast_done", sent=sent, failed=failed))


@router.message(Command("channels"))
async def cmd_channels(message: Message, session: AsyncSession, lang: str) -> None:
    if not message.from_user or not is_admin(message.from_user.id):
        await message.answer(t(lang, "admin_only"))
        return
    channels = await get_active_channels(session)
    if not channels:
        await message.answer("Каналы не настроены.")
        return
    text = "Обязательные каналы:\n" + "\n".join(
        f"{c.id}. {c.title} ({c.chat_id}) — {c.url}" for c in channels
    )
    await message.answer(text)


@router.message(Command("game_channels"))
async def cmd_game_channels(message: Message, session: AsyncSession, lang: str) -> None:
    if not message.from_user or not is_admin(message.from_user.id):
        await message.answer(t(lang, "admin_only"))
        return

    result = await session.execute(
        select(GameChannel).where(GameChannel.is_active.is_(True)).order_by(GameChannel.game)
    )
    channels = list(result.scalars().all())
    if not channels:
        await message.answer(t(lang, "admin_game_channels_empty"))
        return

    text = t(lang, "admin_game_channels_list_header") + "\n" + "\n".join(
        f"{c.id}. {c.game} -> {c.title} ({c.chat_id})"
        for c in channels
    )
    await message.answer(text)


@router.message(Command("set_game_channel"))
async def cmd_set_game_channel(message: Message, state: FSMContext, lang: str) -> None:
    if not message.from_user or not is_admin(message.from_user.id):
        await message.answer(t(lang, "admin_only"))
        return
    await state.set_state(AdminStates.set_game_channel)
    await message.answer(t(lang, "admin_set_game_channel"))


@router.message(AdminStates.set_game_channel)
async def process_set_game_channel(
    message: Message, state: FSMContext, session: AsyncSession, lang: str
) -> None:
    if not message.from_user or not is_admin(message.from_user.id):
        return
    if not message.text or "|" not in message.text:
        await message.answer(t(lang, "admin_set_game_channel"))
        return

    parts = message.text.split("|", 3)
    if len(parts) != 4:
        await message.answer(t(lang, "admin_set_game_channel"))
        return

    game, chat_id, title, url = [p.strip() for p in parts]
    try:
        resolved_id = await resolve_channel_chat_id(message.bot, chat_id, url)
    except Exception as e:
        await message.answer(t(lang, "admin_channel_resolve_error", error=str(e)))
        return

    result = await session.execute(select(GameChannel).where(GameChannel.game == game))
    existing = result.scalar_one_or_none()
    if existing:
        existing.chat_id = str(resolved_id)
        existing.title = title
        existing.url = url
        existing.is_active = True
    else:
        session.add(
            GameChannel(
                game=game,
                chat_id=str(resolved_id),
                title=title,
                url=url,
                is_active=True,
            )
        )
    await session.commit()
    await log_action(
        session,
        "game_channel_set",
        message.from_user.id,
        f"{game}->{resolved_id}",
    )
    await state.clear()
    await message.answer(
        t(lang, "admin_game_channel_set_done", game=game, chat_id=resolved_id, title=title)
    )


@router.message(Command("remove_game_channel"))
async def cmd_remove_game_channel(message: Message, state: FSMContext, lang: str) -> None:
    if not message.from_user or not is_admin(message.from_user.id):
        await message.answer(t(lang, "admin_only"))
        return
    await state.set_state(AdminStates.remove_game_channel)
    await message.answer(t(lang, "admin_remove_game_channel"))


@router.message(AdminStates.remove_game_channel)
async def process_remove_game_channel(
    message: Message, state: FSMContext, session: AsyncSession, lang: str
) -> None:
    if not message.from_user or not is_admin(message.from_user.id):
        return
    if not message.text:
        await message.answer(t(lang, "admin_remove_game_channel"))
        return

    key = message.text.strip()
    if key.isdigit():
        result = await session.execute(
            select(GameChannel).where(GameChannel.id == int(key))
        )
    else:
        result = await session.execute(
            select(GameChannel).where(GameChannel.game == key)
        )
    channel = result.scalar_one_or_none()
    if not channel:
        await message.answer(t(lang, "admin_game_channel_not_found"))
        return

    channel.is_active = False
    await session.commit()
    await log_action(session, "game_channel_removed", message.from_user.id, key)
    await state.clear()
    await message.answer(t(lang, "admin_game_channel_removed", game=channel.game))


@router.message(Command("add_channel"))
async def cmd_add_channel(message: Message, state: FSMContext, lang: str) -> None:
    if not message.from_user or not is_admin(message.from_user.id):
        await message.answer(t(lang, "admin_only"))
        return
    await state.set_state(AdminStates.add_channel)
    await message.answer(t(lang, "admin_add_channel"))


@router.message(AdminStates.add_channel)
async def process_add_channel(
    message: Message, state: FSMContext, session: AsyncSession, lang: str
) -> None:
    if not message.from_user or not is_admin(message.from_user.id):
        return
    if not message.text or "|" not in message.text:
        await message.answer(t(lang, "admin_add_channel"))
        return
    parts = message.text.split("|", 2)
    if len(parts) != 3:
        await message.answer(t(lang, "admin_add_channel"))
        return
    chat_id, title, url = [p.strip() for p in parts]
    try:
        resolved_id = await resolve_channel_chat_id(message.bot, chat_id, url)
    except Exception as e:
        await message.answer(t(lang, "admin_channel_resolve_error", error=str(e)))
        return

    can_check, check_error = await verify_bot_can_check_members(message.bot, resolved_id)
    if not can_check:
        await message.answer(t(lang, "admin_channel_bot_error", error=check_error))
        return

    channel = RequiredChannel(
        chat_id=str(resolved_id),
        title=title,
        url=url,
    )
    session.add(channel)
    await session.commit()
    await log_action(session, "channel_added", message.from_user.id, title)
    await state.clear()
    await message.answer(
        t(lang, "admin_channel_added", title=title, chat_id=resolved_id)
    )


@router.message(Command("verify_channels"))
async def cmd_verify_channels(message: Message, session: AsyncSession, lang: str) -> None:
    if not message.from_user or not is_admin(message.from_user.id):
        await message.answer(t(lang, "admin_only"))
        return

    channels = await get_active_channels(session)
    if not channels:
        await message.answer("Каналы не настроены.")
        return

    lines: list[str] = []
    for ch in channels:
        try:
            resolved = await resolve_channel_chat_id(message.bot, ch.chat_id, ch.url)
            ok, err = await verify_bot_can_check_members(message.bot, resolved)
            if ok:
                lines.append(f"✅ {ch.title} ({resolved}) — проверка доступна")
            else:
                lines.append(f"❌ {ch.title} ({resolved}) — {err}")
        except Exception as e:
            lines.append(f"❌ {ch.title} — {e}")

    await message.answer("Проверка каналов:\n\n" + "\n".join(lines))


@router.message(Command("remove_channel"))
async def cmd_remove_channel(message: Message, state: FSMContext, lang: str) -> None:
    if not message.from_user or not is_admin(message.from_user.id):
        await message.answer(t(lang, "admin_only"))
        return
    await state.set_state(AdminStates.remove_channel)
    await message.answer("Отправьте ID канала из /channels для удаления:")


@router.message(AdminStates.remove_channel)
async def process_remove_channel(
    message: Message, state: FSMContext, session: AsyncSession, lang: str
) -> None:
    if not message.from_user or not is_admin(message.from_user.id):
        return
    if not message.text or not message.text.strip().isdigit():
        await message.answer("Укажите числовой ID.")
        return
    channel_id = int(message.text.strip())
    result = await session.execute(
        select(RequiredChannel).where(RequiredChannel.id == channel_id)
    )
    channel = result.scalar_one_or_none()
    if not channel:
        await message.answer("Канал не найден.")
        return
    channel.is_active = False
    await session.commit()
    await log_action(session, "channel_removed", message.from_user.id, str(channel_id))
    await state.clear()
    await message.answer(t(lang, "admin_channel_removed"))
