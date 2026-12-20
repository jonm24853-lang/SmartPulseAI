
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

from config import (
    BOT_NAME,
    FREE_DAILY_LIMIT,
    PREMIUM_DAILY_LIMIT,
)

BOT_TOKEN = os.getenv("BOT_TOKEN")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

WELCOME = f"""
مرحباً بك في {BOT_NAME} 🤖

مساعدك الذكي للكتابة والترجمة والتلخيص.

اختر الخدمة التي تريد استخدامها:
"""

SERVICES = {
    "translate": "🌍 الترجمة",
    "write": "✍️ كتابة النصوص",
    "summarize": "📝 تلخيص النصوص",
}

PROMPTS = {
    "translate": "🌍 أرسل النص الذي تريد ترجمته.",
    "write": "✍️ اكتب موضوع النص الذي تريد إنشاءه.",
    "summarize": "📝 أرسل النص الذي تريد تلخيصه.",
}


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
        await query.message.reply_text(PROMPTS[choice])
        return

    if choice == "plans":
        await query.message.reply_text(
            "💎 باقات SmartPulse AI:\n\n"
            "الخطة المجانية: 10 طلبات يومياً.\n"
            "الخطة المدفوعة: 100 طلب يومياً.\n\n"
            "سيتم تفعيل الدفع والاشتراكات قريباً."
        )
        return

    if choice == "help":
        await query.message.reply_text(
            "ℹ️ اختر خدمة من القائمة ثم أرسل طلبك.\n"
            "لإلغاء الخدمة الحالية أرسل /cancel.\n"
            "للعودة إلى القائمة أرسل /start."
        )


async def receive_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user
    message = update.message.text

    register_user(user.id, user.username)

    service = context.user_data.get("service")

    if not service:
        await update.message.reply_text(
            "اختر خدمة أولاً من القائمة باستخدام /start."
        )
        return

    user_data = get_user(user.id)

    if not user_data:
        await update.message.reply_text(
            "حدث خطأ في حسابك. أرسل /start مرة أخرى."
        )
        return

    plan = user_data[2]

    if plan == "premium":
        daily_limit = PREMIUM_DAILY_LIMIT
    else:
        daily_limit = FREE_DAILY_LIMIT

    if not can_make_request(user.id, daily_limit):
        await update.message.reply_text(
            "⛔ لقد وصلت إلى الحد اليومي لطلباتك.\n\n"
            f"الحد اليومي: {daily_limit} طلبات.\n"
            "يمكنك العودة غداً أو انتظار تفعيل الاشتراكات المدفوعة."
        )
        return

    record_request(user.id)
    context.user_data.pop("service", None)

    await update.message.reply_text(
        "✅ استلمت طلبك بنجاح!\n\n"
        f"الخدمة: {SERVICES[service]}\n"
        f"النص: {message[:1500]}\n\n"
        "⏳ تمت إضافة طلبك إلى النظام.\n"
        "سيتم ربط المعالجة بالذكاء الاصطناعي في المرحلة القادمة."
    )


async def cancel(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    context.user_data.pop("service", None)

    await update.message.reply_text(
        "تم إلغاء الخدمة الحالية.\n"
        "أرسل /start لاختيار خدمة جديدة."
    )


async def help_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    await update.message.reply_text(
        "اختر خدمة من القائمة باستخدام /start."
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
