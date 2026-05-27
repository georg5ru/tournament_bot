from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import TOURNAMENT_DESCRIPTION, TOURNAMENT_NAME
from bot.database.db import get_participant, log_action
from bot.database.models import RegistrationStatus
from bot.keyboards.inline import start_keyboard
from bot.locales import t
from bot.middlewares.lang import set_user_lang

router = Router(name="start")


def _status_label(lang: str, status: str) -> str:
    if status == RegistrationStatus.APPROVED.value:
        return t(lang, "status_approved")
    return t(lang, "status_pending")


@router.message(CommandStart())
async def cmd_start(message: Message, session: AsyncSession, lang: str) -> None:
    user = message.from_user
    if not user:
        return

    participant = await get_participant(session, user.id)
    if participant:
        await message.answer(
            t(
                lang,
                "already_registered",
                status=_status_label(lang, participant.status),
            ),
            reply_markup=start_keyboard(lang),
        )
        return

    await message.answer(
        t(
            lang,
            "welcome",
            name=user.first_name,
            tournament=TOURNAMENT_NAME,
            description=TOURNAMENT_DESCRIPTION,
        ),
        reply_markup=start_keyboard(lang),
    )
    await log_action(session, "start", user.id)


@router.callback_query(F.data.startswith("lang:"))
async def set_lang(callback: CallbackQuery, session: AsyncSession) -> None:
    if not callback.from_user or not callback.data:
        return
    new_lang = callback.data.split(":")[1]
    set_user_lang(callback.from_user.id, new_lang)
    participant = await get_participant(session, callback.from_user.id)
    if participant:
        participant.lang = new_lang
        await session.commit()
    await callback.answer()
    await callback.message.answer(
        t(new_lang, "welcome", name=callback.from_user.first_name, tournament=TOURNAMENT_NAME, description=TOURNAMENT_DESCRIPTION),
        reply_markup=start_keyboard(new_lang),
    )


@router.message(Command("lang"))
async def cmd_lang(message: Message, lang: str) -> None:
    await message.answer(
        f"Current language / Текущий язык: {lang}\n"
        "Use buttons on /start to switch."
    )
