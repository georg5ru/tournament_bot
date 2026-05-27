from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from bot.database.models import RequiredChannel
from bot.locales import t


def start_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_register"), callback_data="register"
                )
            ],
            [
                InlineKeyboardButton(text=t(lang, "btn_lang_en"), callback_data="lang:en"),
                InlineKeyboardButton(text=t(lang, "btn_lang_ru"), callback_data="lang:ru"),
            ],
        ]
    )


def games_keyboard(lang: str) -> InlineKeyboardMarkup:
    games = t(lang, "games")
    rows = [
        [InlineKeyboardButton(text=game, callback_data=f"game:{game}")]
        for game in games
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def channels_keyboard(lang: str, channels: list[RequiredChannel]) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    for ch in channels:
        rows.append(
            [InlineKeyboardButton(text=f"📢 {ch.title}", url=ch.url)]
        )
    rows.append(
        [
            InlineKeyboardButton(
                text=t(lang, "btn_check_sub"), callback_data="check_subscription"
            )
        ]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)
