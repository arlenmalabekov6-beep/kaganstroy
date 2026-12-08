import os
import json
import threading

from flask import Flask, send_file
from dotenv import load_dotenv

from telegram import Update, ReplyKeyboardMarkup, KeyboardButton, WebAppInfo
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
WEBAPP_URL = os.getenv("WEBAPP_URL")
OWNER_ID = os.getenv("OWNER_ID")

if not TOKEN:
    raise RuntimeError("BOT_TOKEN not found")
if not WEBAPP_URL:
    raise RuntimeError("WEBAPP_URL not found")

app = Flask(__name__)


@app.route("/")
def shop():
    return send_file("index.html")


def run_flask():
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = ReplyKeyboardMarkup(
        [[KeyboardButton("\U0001f6d2 \u041e\u0442\u043a\u0440\u044b\u0442\u044c \u043c\u0430\u0433\u0430\u0437\u0438\u043d", web_app=WebAppInfo(url=WEBAPP_URL))]],
        resize_keyboard=True,
    )
    await update.message.reply_text(
        "\u0414\u043e\u0431\u0440\u043e \u043f\u043e\u0436\u0430\u043b\u043e\u0432\u0430\u0442\u044c \u0432 \u041a\u0430\u0433\u0430\u043d\u0441\u0442\u0440\u043e\u0439! \U0001f528\n\n"
        "\u041d\u0430\u0436\u043c\u0438 \u043a\u043d\u043e\u043f\u043a\u0443 \u043d\u0438\u0436\u0435, \u0447\u0442\u043e\u0431\u044b \u0432\u044b\u0431\u0440\u0430\u0442\u044c \u0442\u043e\u0432\u0430\u0440\u044b.",
        reply_markup=keyboard,
    )


async def web_app_data(update: Update, context: ContextTypes.DEFAULT_TYPE):
    order = json.loads(update.message.web_app_data.data)

    lines = []
    for item in order["items"]:
        lines.append("\u2022 %s \u00d7 %d = %d \u0441\u043e\u043c" % (item["name"], item["qty"], item["price"] * item["qty"]))
    text = "\n".join(lines) + "\n\n\u0418\u0442\u043e\u0433\u043e: %d \u0441\u043e\u043c" % order["total"]

    await update.message.reply_text(
        "\u2705 \u0417\u0430\u043a\u0430\u0437 \u043f\u0440\u0438\u043d\u044f\u0442!\n\n" + text + "\n\n\u041c\u044b \u0441\u043a\u043e\u0440\u043e \u0441\u0432\u044f\u0436\u0435\u043c\u0441\u044f \u0441 \u0432\u0430\u043c\u0438."
    )

    if OWNER_ID:
        user = update.effective_user
        name = user.full_name
        if user.username:
            name += " (@%s)" % user.username
        await context.bot.send_message(
            chat_id=int(OWNER_ID),
            text="\U0001f6ce \u041d\u043e\u0432\u044b\u0439 \u0437\u0430\u043a\u0430\u0437 \u043e\u0442 " + name + ":\n\n" + text,
        )


def main():
    threading.Thread(target=run_flask, daemon=True).start()
    application = Application.builder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.StatusUpdate.WEB_APP_DATA, web_app_data))
    print("Bot started")
    application.run_polling()


if __name__ == "__main__":
    main()
