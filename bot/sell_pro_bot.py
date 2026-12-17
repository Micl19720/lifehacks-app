#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Бот продажи Pro-кодов «Лайфхаки для жизни».
Покупатель платит Telegram Stars -> бот автоматически выдаёт код активации.

Запуск:
    pip install python-telegram-bot
    python3 sell_pro_bot.py

ВАЖНО:
  - PRO_SECRET ДОЛЖЕН совпадать с PRO_SECRET в app/src/main/java/com/lifehacks/app/MainActivity.java
  - Вставь свой BOT_TOKEN от @BotFather
"""
import hashlib
import json
import logging
import os
import secrets
import string

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, LabeledPrice, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    PreCheckoutQueryHandler,
    filters,
)

# ================= НАСТРОЙКИ =================
# Токен берётся из переменной окружения BOT_TOKEN или из файла bot/bot_token.txt.
# НЕ храни токен в git — репозиторий публичный!
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
if not BOT_TOKEN:
    _token_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bot_token.txt")
    if os.path.exists(_token_file):
        with open(_token_file, encoding="utf-8") as f:
            BOT_TOKEN = f.read().strip()

PRO_SECRET = "LifehacksPro2026#dsh"            # <- ДОЛЖЕН совпадать с MainActivity.java
PRICE_STARS = 99                               # цена в Telegram Stars
SOLD_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sold_codes.json")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
log = logging.getLogger(__name__)

# ================= Генератор кода (как в приложении) =================
def make_code() -> str:
    token = "".join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(10))
    sig = hashlib.sha256((PRO_SECRET + token).encode("utf-8")).hexdigest()[:6].upper()
    return token + sig


def load_sold() -> dict:
    if os.path.exists(SOLD_FILE):
        try:
            with open(SOLD_FILE, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_sold(sold: dict) -> None:
    with open(SOLD_FILE, "w", encoding="utf-8") as f:
        json.dump(sold, f, ensure_ascii=False, indent=2)


# ================= Обработчики =================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (
        "💡 <b>Лайфхаки для жизни</b>\n\n"
        "Приложение <b>бесплатное</b>. Pro-версия открывает:\n"
        "• Без рекламы\n"
        "• 10 бонусных лайфхаков\n"
        "• Навсегда\n\n"
        f"Цена: <b>{PRICE_STARS} ⭐ Stars</b> (одноразово)\n\n"
        "Жми «Купить Pro» — оплата пройдёт прямо в Telegram."
    )
    await update.message.reply_text(
        text,
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton("⭐ Купить Pro", callback_data="buy")]]
        ),
        parse_mode="HTML",
    )


async def buy_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    chat_id = update.effective_chat.id
    await context.bot.send_invoice(
        chat_id=chat_id,
        title="Pro-версия «Лайфхаки для жизни»",
        description="Без рекламы + 10 бонусных лайфхаков. Навсегда.",
        payload="pro_purchase",
        provider_token="",
        currency="XTR",
        prices=[LabeledPrice("Pro навсегда", PRICE_STARS)],
    )


async def pre_checkout(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    # подтверждаем, что всё ок, оплату принимаем
    await update.pre_checkout_query.answer(ok=True)


async def successful_payment(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    chat_id = update.effective_chat.id
    # генерируем и сохраняем код
    code = make_code()
    sold = load_sold()
    sold[code] = {
        "user_id": user.id,
        "username": user.username,
        "first_name": user.first_name,
        "amount": PRICE_STARS,
    }
    save_sold(sold)

    await context.bot.send_message(
        chat_id=chat_id,
        text=(
            "✅ <b>Оплата получена! Спасибо!</b>\n\n"
            "Твой код активации Pro:\n"
            f"<code>{code}</code>\n\n"
            "Открой приложение → нажми «⭐ Купить Pro» → введи этот код.\n"
            "Реклама исчезнет, бонусы откроются. Навсегда! 🎉"
        ),
        parse_mode="HTML",
    )


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    sold = load_sold()
    await update.message.reply_text(f"📊 Продано Pro: <b>{len(sold)}</b>", parse_mode="HTML")


def main() -> None:
    if not BOT_TOKEN:
        print("❌ Токен не найден. Положи его в bot/bot_token.txt или задай переменную BOT_TOKEN.")
        return
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CallbackQueryHandler(buy_callback, pattern="^buy$"))
    app.add_handler(PreCheckoutQueryHandler(pre_checkout))
    app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, successful_payment))

    log.info("Бот запущен. Нажми Ctrl+C для остановки.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
