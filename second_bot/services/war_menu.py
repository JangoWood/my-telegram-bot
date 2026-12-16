
from utils.war_keyboard import get_war_keyboard



async def war_menu_callback(update, context):
    query = update.callback_query

    if not query.message:
        await query.answer()
        return

    key = f"{query.message.chat_id}:{query.message.message_id}"
    reports = context.application.bot_data.get("war_reports", {})
    report = reports.get(key)

    if not report:
        await query.answer(
            "Данные этого отчёта недоступны.",
            show_alert=True,
        )
        return

    await query.answer()

    section = query.data.split(":", 1)[1]

    text = report.get(section)

    if not text:
        return

    await query.edit_message_text(
        text=text,
        parse_mode="HTML",
        reply_markup=get_war_keyboard(),
    )
