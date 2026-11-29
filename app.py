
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

ZIP_URL = (
    "https://raw.githubusercontent.com/"
    "Dinasty872/ratnik3000bot/main/Ratnik3000.zip"
)


def send_message(chat_id, text):
    requests.post(
        f"{API}/sendMessage",
        json={"chat_id": chat_id, "text": text},
        timeout=15
    ).raise_for_status()


def send_archive(chat_id):
    archive = requests.get(ZIP_URL, timeout=30)
    archive.raise_for_status()

    requests.post(
        f"{API}/sendDocument",
        data={"chat_id": chat_id},
        files={
            "document": (
                "Ratnik3000.zip",
                archive.content,
                "application/zip"
            )
        },
        timeout=60
    ).raise_for_status()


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
    "/help": (
        "Команды:\n"
        "/start\n"
        "/help\n"
        "/ping\n"
        "/time\n"
        "/profile\n"
        "/about\n"
        "/download\n"
        "/status\n"
        "/devices"
    ),
    "/ping": "Бот работает!",
    "/profile": f"Твой Telegram ID: {user_id}",
    "/about": "Ratnik3000Bot — личный помощник.",
    "/status": "Статус бота: работает.\nСтатус компьютеров пока не отслеживается.",
    "/devices": (
        "Список компьютеров:\n"
        "Автоматическая регистрация устройств пока не настроена.\n"
        "Для подключения используй RustDesk с подтверждением на каждом ПК."
    )
}
    if command == "/time":
        now = datetime.now(timezone.utc)
        answer = "Время UTC: " + now.strftime("%H:%M:%S")
        send_message(user_id, answer)

    elif command == "/download":
        try:
            send_archive(user_id)
        except Exception:
            send_message(
                user_id,
                "Не удалось отправить архив. Проверь ZIP на GitHub."
            )

    else:
        answer = replies.get(
            command,
            "Неизвестная команда. Напиши /help."
        )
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
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
