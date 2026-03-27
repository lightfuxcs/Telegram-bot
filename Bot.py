import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler

# ====== CONFIG ======
BOT_TOKEN = "8682590310:AAFWOq9qOPjURFaHh_Tm2sZp5TiH4O3nrHA"
ADMIN_ID = 7824185710   # tera ID (minus hata diya)
CHANNEL_ID = -1003857258534  # apna channel ID yaha daal

# ====================

logging.basicConfig(level=logging.INFO)

user_data_store = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Welcome!\nUse /report to report a scammer.")

async def report(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_data_store[update.effective_user.id] = {}
    await update.message.reply_text("Send scammer username or ID:")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id not in user_data_store:
        return

    data = user_data_store[user_id]

    if "username" not in data:
        data["username"] = update.message.text
        await update.message.reply_text("Send reason:")
    
    elif "reason" not in data:
        data["reason"] = update.message.text
        await update.message.reply_text("Send proof (image):")
    
    elif "proof" not in data:
        if update.message.photo:
            data["proof"] = update.message.photo[-1].file_id

            keyboard = [
                [
                    InlineKeyboardButton("✅ Approve", callback_data=f"approve_{user_id}"),
                    InlineKeyboardButton("❌ Reject", callback_data=f"reject_{user_id}")
                ]
            ]

            text = f"🚨 New Report\n\n👤 {data['username']}\n📝 {data['reason']}"

            await context.bot.send_photo(
                chat_id=ADMIN_ID,
                photo=data["proof"],
                caption=text,
                reply_markup=InlineKeyboardMarkup(keyboard)
            )

            await update.message.reply_text("✅ Report sent for review")
        else:
            await update.message.reply_text("❗ Please send an image as proof")

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    action, user_id = query.data.split("_")
    user_id = int(user_id)

    data = user_data_store.get(user_id)

    if not data:
        return

    if action == "approve":
        text = f"⚠️ SCAM ALERT ⚠️\n\n👤 {data['username']}\n📝 {data['reason']}"

        await context.bot.send_photo(
            chat_id=CHANNEL_ID,
            photo=data["proof"],
            caption=text
        )

        await query.edit_message_caption(caption="✅ Approved & Posted")

    elif action == "reject":
        await query.edit_message_caption(caption="❌ Rejected")

    user_data_store.pop(user_id)

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("report", report))
    app.add_handler(MessageHandler(filters.TEXT | filters.PHOTO, handle_message))
    app.add_handler(CallbackQueryHandler(button))

    app.run_polling()

if __name__ == "__main__":
    main()