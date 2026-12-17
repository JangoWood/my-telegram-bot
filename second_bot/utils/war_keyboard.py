
from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def get_war_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📊 Главное", callback_data="war:main")],
        [InlineKeyboardButton("⚠️ Действия", callback_data="war:actions")],
        [
            InlineKeyboardButton("📜 Приёмы", callback_data="war:combos"),
            InlineKeyboardButton("🎯 Атаки", callback_data="war:zones"),
        ],
    ])
