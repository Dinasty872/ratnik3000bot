
import os
import requests
from datetime import datetime, timezone
from flask import Flask, request

app = Flask(__name__)

BOT_TOKEN = os.environ["BOT_TOKEN"]
OWNER_ID = int(os.environ["OWNER_ID"])
WEBHOOK_SECRET = os.environ["WEBHOOK_SECRET"]

API = f"https://api.telegram.org/bot{BOT_TOKEN}"


def send_message(chat_id, text):
    requests.post(
        f"{API}/sendMessage",
        json={"chat_id": chat_id, "text": text},
        timeout=15
    )


@app.route("/")
def home():
    return "Ratnik3000Bot is running!"


@app.route("/webhook", methods=["POST"])
def webhook():
    if request.headers.get("X-Telegram-Bot-Api-Secret-Token") != WEBHOOK_SECRET:
        return "Forbidden", 403

    update = request.get_json(silent=True) or {}
    message = update.get("message", {})
    chat = message.get("chat", {})
    user_id = chat.get("id")
    text = message.get("text", "").strip()

    if not user_id or user_id != OWNER_ID:
        return "OK", 200

    if text == "/start":
        send_message(user_id,
            "Привет! Это Ratnik3000Bot.\n\n"
            "Выбери команду:\n"
            "/help — помощь\n"
            "/ping — проверка работы\n"
            "/time — время\n"
            "/profile — профиль\n"
            "/about — информация"
        )

    elif text == "/help":
        send_message(user_id,
            "Команды:\n"
            "/start — главное меню\n"
            "/help — помощь\n"
            "/ping — проверка\n"
            "/time — время UTC\n"
            "/profile — профиль\n"
            "/about — о боте"
        )

    elif text == "/ping":
        send_message(user_id, "Бот работает!")

    elif text == "/time":
        now = datetime.now(timezone.utc)
        send_message(user_id, "Время UTC: " + now.strftime("%H:%M:%S"))

    elif text == "/profile":
        send_message(user_id, f"Твой Telegram ID: {user_id}")

    elif text == "/about":
        send_message(user_id,
            "Ratnik3000Bot — личный Telegram-помощник."
        )

    else:
        send_message(user_id, "Неизвестная команда. Напиши /help.")

    return "OK", 200


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
