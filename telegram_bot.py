from logging import Handler
from telegram import Document, Update
from telegram.ext import Application, CommandHandler, ContextTypes
from config import TELEGRAM_BOT_TOKEN
token = TELEGRAM_BOT_TOKEN

async def start(update, context):
    user = update.effective_user.first_name
    await update.message.reply_text('test')
    await update.message.reply_text(user)

def main():
    application = Application.builder().token(token=token).build()
    handler = CommandHandler("start", start)
    application.add_handler(handler)
    application.run_polling()

if __name__ == "__main__":
    main()
