
import os
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
RESIMI_API_KEY = os.getenv("RESIMI_API_KEY")
API_URL = "https://resimismm.com/api/v2.php"


def resimi_request(action):
    response = requests.get(
        API_URL,
        params={"key": RESIMI_API_KEY, "action": action},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📋 Услуги", callback_data="services")],
    ]

    await update.message.reply_text(
        "🚀 Добро пожаловать в ALIK BOOST!\n\n"
        "Продвижение социальных сетей:\n"
        "❤️ Лайки\n"
        "👥 Подписчики\n"
        "👁 Просмотры\n\n"
        "Выбери действие:",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def services(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text("⏳ Загружаю список услуг...")

    try:
        data = await __import__("asyncio").to_thread(
            resimi_request, "services"
        )

        if isinstance(data, dict) and data.get("error"):
            await query.edit_message_text(
                "Ошибка Resimi: " + str(data["error"])
            )
            return

        if not isinstance(data, list):
            await query.edit_message_text("Не удалось получить список услуг.")
            return

        lines = ["📋 Услуги ALIK BOOST:\n"]

        for item in data[:15]:
            lines.append(
                f"ID: {item.get('service')}\n"
                f"{item.get('name', 'Услуга')}\n"
                f"Цена за 1000: ${item.get('rate')}\n"
                f"Минимум: {item.get('min')} | Максимум: {item.get('max')}\n"
            )

        await query.edit_message_text(
            "\n".join(lines),
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔄 Обновить", callback_data="services")]
            ]),
        )

    except Exception:
        await query.edit_message_text(
            "Не удалось загрузить услуги. Проверь API Key и настройки Railway."
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Команды ALIK BOOST:\n"
        "/start — главное меню\n"
        "/services — список услуг"
    )


async def services_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("📋 Показать услуги", callback_data="services")]]
    await update.message.reply_text(
        "Нажми кнопку, чтобы загрузить услуги:",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


def main():
    if not BOT_TOKEN or not RESIMI_API_KEY:
        raise RuntimeError("Не заданы переменные Railway Variables")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("services", services_command))
    app.add_handler(CallbackQueryHandler(services, pattern="^services$"))

    print("ALIK BOOST запущен!")
    app.run_polling()


if __name__ == "__main__":
    main()
