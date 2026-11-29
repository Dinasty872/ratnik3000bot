import os
import requests
from datetime import datetime, timezone
from flask import Flask, request

app = Flask(__name__)

BOT_TOKEN = os.environ["BOT_TOKEN"]
OWNER_ID = int(os.environ["OWNER_ID"])
WEBHOOK_SECRET = os.environ["WEBHOOK_SECRET"]
BASE_URL = os.environ.get("RENDER_EXTERNAL_URL")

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
    if request.headers.get(
        "X-Telegram-Bot-Api-Secret-Token"
    ) != WEBHOOK_SECRET:
        return "Forbidden", 403

    update = request.get_json(silent=True) or {}
    message = update.get("message", {})
    chat = message.get("chat", {})
    user_id = chat.get("id")
    command = message.get("text", "").strip()

    if not user_id or user_id != OWNER_ID:
        return "OK", 200

    replies = {
        "/start": "Привет! Ratnik3000Bot запущен.\nНапиши /help.",
        "/help": "Команды:\n/start\n/help\n/ping\n/time\n/profile\n/about",
        "/ping": "Бот работает!",
        "/profile": f"Твой Telegram ID: {user_id}",
        "/about": "Ratnik3000Bot — личный помощник."
    }

    if command == "/time":
        now = datetime.now(timezone.utc)
        answer = "Время UTC: " + now.strftime("%H:%M:%S")
    else:
        answer = replies.get(command, "Неизвестная команда. Напиши /help.")

    send_message(user_id, answer)
    return "OK", 200


if BASE_URL:
    requests.post(
        f"{API}/setWebhook",
        json={
            "url": BASE_URL.rstrip("/") + "/webhook",
            "secret_token": WEBHOOK_SECRET
        },
        timeout=15
    ).raise_for_status()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
