
from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def get_war_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "⚔️ Главное",
                callback_data="war:main",
            ),
        ],
        [
            InlineKeyboardButton(
                "📜 Приёмы",
                callback_data="war:combos",
            ),
            InlineKeyboardButton(
                "🎯 Зоны атак",
                callback_data="war:zones",
            ),
        ],
    ])
