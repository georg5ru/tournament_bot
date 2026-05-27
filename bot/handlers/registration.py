from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.db import get_active_channels, get_participant, log_action
from bot.database.models import Participant, RegistrationStatus
from bot.keyboards.inline import channels_keyboard, games_keyboard
from bot.locales import t
from bot.states import RegistrationStates

router = Router(name="registration")


@router.callback_query(F.data == "register")
async def start_registration(
    callback: CallbackQuery, state: FSMContext, session: AsyncSession, lang: str
) -> None:
    if not callback.from_user:
        return
    existing = await get_participant(session, callback.from_user.id)
    if existing:
        if existing.status == RegistrationStatus.PENDING_SUBSCRIPTION.value:
            channels = await get_active_channels(session)
            if not channels:
                await callback.answer(t(lang, "no_channels"), show_alert=True)
                return
            await callback.message.answer(t(lang, "registration_resume_pending"))
            await callback.message.answer(
                t(lang, "channels_header"),
                reply_markup=channels_keyboard(lang, channels),
            )
            await callback.answer()
            await log_action(session, "registration_resumed_pending", callback.from_user.id)
            return

        await callback.answer(
            t(lang, "already_registered", status=existing.status),
            show_alert=True,
        )
        return
    await state.set_state(RegistrationStates.nickname)
    await callback.message.answer(t(lang, "ask_nickname"))
    await callback.answer()
    await log_action(session, "registration_started", callback.from_user.id)


@router.message(RegistrationStates.nickname)
async def process_nickname(message: Message, state: FSMContext, lang: str) -> None:
    if not message.text or len(message.text.strip()) < 2:
        await message.answer(t(lang, "ask_nickname"))
        return
    await state.update_data(nickname=message.text.strip()[:128])
    await state.set_state(RegistrationStates.username)
    current = message.from_user.username if message.from_user else ""
    await message.answer(
        t(lang, "ask_username", current=current or "—"),
        reply_markup=None,
    )


@router.message(RegistrationStates.username)
async def process_username(message: Message, state: FSMContext, lang: str) -> None:
    if not message.text:
        return
    text = message.text.strip()
    if text == "-":
        username = message.from_user.username if message.from_user else None
    else:
        username = text.lstrip("@")[:64]
    await state.update_data(username=username)
    await state.set_state(RegistrationStates.game)
    await message.answer(t(lang, "ask_game"), reply_markup=games_keyboard(lang))


@router.callback_query(RegistrationStates.game, F.data.startswith("game:"))
async def process_game_callback(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    game = callback.data.split(":", 1)[1] if callback.data else ""
    await state.update_data(game=game)
    await state.set_state(RegistrationStates.region)
    await callback.message.answer(t(lang, "ask_region"))
    await callback.answer()


@router.message(RegistrationStates.game)
async def process_game_text(message: Message, state: FSMContext, lang: str) -> None:
    if not message.text:
        return
    await state.update_data(game=message.text.strip()[:128])
    await state.set_state(RegistrationStates.region)
    await message.answer(t(lang, "ask_region"))


@router.message(RegistrationStates.region)
async def process_region(message: Message, state: FSMContext, lang: str) -> None:
    if not message.text:
        return
    await state.update_data(region=message.text.strip()[:128])
    await state.set_state(RegistrationStates.age)
    await message.answer(t(lang, "ask_age"))


@router.message(RegistrationStates.age)
async def process_age(message: Message, state: FSMContext, lang: str) -> None:
    if not message.text or not message.text.strip().isdigit():
        await message.answer(t(lang, "invalid_age"))
        return
    age = int(message.text.strip())
    if age < 10 or age > 99:
        await message.answer(t(lang, "invalid_age"))
        return
    await state.update_data(age=age)
    await state.set_state(RegistrationStates.contact)
    await message.answer(t(lang, "ask_contact"))


@router.message(RegistrationStates.contact)
async def process_contact(
    message: Message, state: FSMContext, session: AsyncSession, lang: str
) -> None:
    if not message.from_user or not message.text:
        return
    contact = None if message.text.strip() == "-" else message.text.strip()[:256]
    data = await state.get_data()
    user = message.from_user

    participant = Participant(
        user_id=user.id,
        username=data.get("username") or user.username,
        nickname=data["nickname"],
        game=data["game"],
        region=data["region"],
        age=data["age"],
        contact=contact,
        lang=lang,
        status=RegistrationStatus.PENDING_SUBSCRIPTION.value,
        subscription_verified=False,
        invite_link_issued=False,
    )
    session.add(participant)
    await session.commit()
    await log_action(session, "registration_completed", user.id)
    await state.clear()

    channels = await get_active_channels(session)
    if not channels:
        await message.answer(t(lang, "no_channels"))
        return

    await message.answer(t(lang, "registration_saved"))
    await message.answer(
        t(lang, "channels_header"),
        reply_markup=channels_keyboard(lang, channels),
    )
