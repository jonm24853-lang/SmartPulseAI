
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

اختر الخدمة التي تريدها من القائمة:
"""

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🌍 الترجمة", callback_data="translate")],
        [InlineKeyboardButton("✍️ كتابة النصوص", callback_data="write")],
        [InlineKeyboardButton("📝 تلخيص النصوص", callback_data="summarize")],
        [InlineKeyboardButton("💎 الاشتراكات", callback_data="plans")],
        [InlineKeyboardButton("ℹ️ المساعدة", callback_data="help")],
    ]

    await update.message.reply_text(
        WELCOME,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    services = {
        "translate": "🌍 أرسل النص الذي تريد ترجمته.",
        "write": "✍️ أرسل موضوع النص الذي تريد كتابته.",
        "summarize": "📝 أرسل النص الذي تريد تلخيصه.",
        "plans": "💎 الاشتراكات المدفوعة ستتوفر قريباً.",
        "help": "ℹ️ اختر خدمة من القائمة وأرسل طلبك.",
    }

    await query.message.reply_text(
        services.get(query.data, "اختر خدمة من القائمة.")
    )

async def receive_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "وصلت رسالتك بنجاح! 🤖\n"
        "سيتم تفعيل الذكاء الاصطناعي لهذه الخدمة قريباً."
    )

def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is missing")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, receive_message)
    )

    print("SmartPulse AI is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
