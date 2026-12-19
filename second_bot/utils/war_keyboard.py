
from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def get_war_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📊", callback_data="war:main"),
            InlineKeyboardButton("⚠️", callback_data="war:actions"),
            InlineKeyboardButton("📜", callback_data="war:combos"),
            InlineKeyboardButton("🎯", callback_data="war:zones"),
            InlineKeyboardButton("🛡️", callback_data="war:outcomes"),
        ]
    ])