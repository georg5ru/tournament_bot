from aiogram import F, Router
from aiogram.types import CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import INVITE_LINK_EXPIRE_HOURS
from bot.database.db import get_active_channels, get_participant, log_action
from bot.database.models import RegistrationStatus
from bot.keyboards.inline import channels_keyboard
from bot.locales import t
from bot.services.invite import create_one_time_invite
from bot.services.subscription import check_user_subscriptions

router = Router(name="subscription")


@router.callback_query(F.data == "check_subscription")
async def check_subscription(
    callback: CallbackQuery, session: AsyncSession, lang: str
) -> None:
    if not callback.from_user:
        return

    participant = await get_participant(session, callback.from_user.id)
    if not participant:
        await callback.answer(t(lang, "not_registered"), show_alert=True)
        return

    if participant.invite_link_issued and participant.invite_link:
        await callback.message.answer(
            t(lang, "invite_already", link=participant.invite_link)
        )
        await callback.answer()
        return

    channels = await get_active_channels(session)
    if not channels:
        await callback.answer(t(lang, "no_channels"), show_alert=True)
        return

    result = await check_user_subscriptions(
        callback.bot, callback.from_user.id, channels
    )

    if result.bot_config_errors:
        errors_text = "\n".join(f"• {e}" for e in result.bot_config_errors)
        await callback.message.answer(t(lang, "subscription_bot_error", errors=errors_text))
        await log_action(
            session,
            "subscription_check_config_error",
            callback.from_user.id,
            details=errors_text,
        )
        await callback.answer()
        return

    if not result.all_subscribed:
        missing_text = "\n".join(f"• {title}" for title in result.missing_channels)
        await callback.message.answer(
            t(lang, "subscribe_required", missing=missing_text),
            reply_markup=channels_keyboard(lang, channels),
        )
        await log_action(
            session,
            "subscription_check_failed",
            callback.from_user.id,
            details=missing_text,
        )
        await callback.answer()
        return

    invite = await create_one_time_invite(
        callback.bot,
        session,
        participant.game,
    )
    if not invite:
        await callback.message.answer(t(lang, "error_config"))
        await callback.answer()
        return

    participant.subscription_verified = True
    participant.status = RegistrationStatus.APPROVED.value
    participant.invite_link_issued = True
    participant.invite_link = invite.invite_link
    await session.commit()
    await log_action(session, "subscription_verified", callback.from_user.id)
    await log_action(
        session,
        "invite_issued",
        callback.from_user.id,
        details=invite.invite_link,
    )

    await callback.message.answer(
        t(
            lang,
            "subscription_ok",
            link=invite.invite_link,
            hours=INVITE_LINK_EXPIRE_HOURS,
        )
    )
    await callback.answer("✅")
