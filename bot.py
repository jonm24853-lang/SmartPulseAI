
import os
import logging

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

from database import (
    initialize_db,
    register_user,
    get_user,
    can_make_request,
    record_request,
)

from config import BOT_NAME, FREE_DAILY_LIMIT, PREMIUM_DAILY_LIMIT
from ai_service import generate_response

BOT_TOKEN = os.getenv("BOT_TOKEN")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

SERVICES = {
    "translate": "🌍 الترجمة",
    "write": "✍️ كتابة النصوص",
    "summarize": "📝 تلخيص النصوص",
}

WELCOME = f"""
مرحباً بك في {BOT_NAME} 🤖

مساعدك الذكي للترجمة والكتابة والتلخيص.

اختر الخدمة التي تريدها:
"""


def main_menu():
    keyboard = [
        [InlineKeyboardButton("🌍 الترجمة", callback_data="translate")],
        [InlineKeyboardButton("✍️ كتابة النصوص", callback_data="write")],
        [InlineKeyboardButton("📝 تلخيص النصوص", callback_data="summarize")],
        [InlineKeyboardButton("💎 الاشتراكات", callback_data="plans")],
        [InlineKeyboardButton("ℹ️ المساعدة", callback_data="help")],
    ]
    return InlineKeyboardMarkup(keyboard)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    register_user(user.id, user.username)
    context.user_data.clear()

    await update.message.reply_text(
        WELCOME,
        reply_markup=main_menu()
    )


async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    choice = query.data

    if choice in SERVICES:
        context.user_data["service"] = choice

        prompts = {
            "translate": "🌍 أرسل النص وحدد اللغة التي تريد الترجمة إليها.",
            "write": "✍️ اكتب موضوع النص الذي تريد إنشاءه.",
            "summarize": "📝 أرسل النص الذي تريد تلخيصه.",
        }

        await query.message.reply_text(prompts[choice])
        return

    if choice == "plans":
        await query.message.reply_text(
            "💎 الاشتراكات:\n\n"
            "الخطة المجانية: 10 طلبات يومياً.\n"
            "الخطة المدفوعة: 100 طلب يومياً.\n\n"
            "الدفع والاشتراكات ستُفعّل لاحقاً."
        )
        return

    if choice == "help":
        await query.message.reply_text(
            "اختر خدمة من القائمة وأرسل طلبك.\n"
            "لإلغاء الطلب الحالي أرسل /cancel."
        )


async def receive_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_text = update.message.text

    register_user(user.id, user.username)

    service = context.user_data.get("service")

    if not service:
        await update.message.reply_text(
            "اختر خدمة أولاً باستخدام /start."
        )
        return

    user_data = get_user(user.id)

    if not user_data:
        await update.message.reply_text(
            "حدث خطأ في حسابك. أرسل /start."
        )
        return

    plan = user_data[2]
    daily_limit = (
        PREMIUM_DAILY_LIMIT if plan == "premium"
        else FREE_DAILY_LIMIT
    )

    if not can_make_request(user.id, daily_limit):
        await update.message.reply_text(
            f"⛔ وصلت إلى الحد اليومي ({daily_limit} طلبات)."
        )
        return

    if len(user_text) > 12000:
        await update.message.reply_text(
            "النص طويل جداً. أرسل نصاً أقصر من 12000 حرف."
        )
        return

    status_message = await update.message.reply_text(
        "⏳ جارٍ تنفيذ طلبك بالذكاء الاصطناعي..."
    )

    try:
        result = await generate_response(service, user_text)

        if not result:
            raise RuntimeError("Empty AI response")

        record_request(user.id)
        context.user_data.pop("service", None)

        await status_message.edit_text(result[:4000])

    except Exception:
        logging.exception("AI request failed")

        await status_message.edit_text(
            "عذراً، حدث خطأ أثناء معالجة طلبك.\n"
            "حاول مرة أخرى بعد قليل."
        )


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.pop("service", None)

    await update.message.reply_text(
        "تم إلغاء الخدمة. أرسل /start للعودة للقائمة."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "SmartPulse AI 🤖\n"
        "استخدم /start لاختيار خدمة.\n"
        "استخدم /cancel لإلغاء الخدمة الحالية."
    )


def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is missing")

    initialize_db()

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("cancel", cancel))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CallbackQueryHandler(buttons))

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            receive_message
        )
    )

    logging.info("SmartPulse AI is starting...")
    app.run_polling()


if __name__ == "__main__":
    main()
