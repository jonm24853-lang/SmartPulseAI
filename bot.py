
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

BOT_TOKEN = os.getenv("BOT_TOKEN")

WELCOME = """
مرحباً بك في SmartPulse AI 🤖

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
            "💎 باقات الاشتراك ستتوفر قريباً."
        )
        return

    if choice == "help":
        await query.message.reply_text(
            "ℹ️ اختر خدمة من القائمة، ثم أرسل النص أو الموضوع المطلوب.\n"
            "لإلغاء الخدمة الحالية أرسل /cancel."
        )


async def receive_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    service = context.user_data.get("service")

    if not service:
        await update.message.reply_text(
            "اختر خدمة أولاً من القائمة باستخدام /start."
        )
        return

    await update.message.reply_text(
        "✅ وصل طلبك بنجاح!\n\n"
        f"الخدمة المختارة: {SERVICES[service]}\n\n"
        "سيتم تفعيل المعالجة بالذكاء الاصطناعي في الخطوة القادمة."
    )

    context.user_data.pop("service", None)


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.pop("service", None)
    await update.message.reply_text(
        "تم إلغاء الخدمة الحالية. أرسل /start لاختيار خدمة جديدة."
    )


def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is missing")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("cancel", cancel))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, receive_message)
    )

    print("SmartPulse AI is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
