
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


def telegram(method, data=None, files=None):
    response = requests.post(
        f"{API}/{method}",
        json=data if files is None else None,
        data=data if files is not None else None,
        files=files,
        timeout=30
    )
    response.raise_for_status()
    return response.json()


def send_message(chat_id, text, keyboard=None):
    data = {
        "chat_id": chat_id,
        "text": text
    }

    if keyboard:
        data["reply_markup"] = keyboard

    telegram("sendMessage", data)


def main_keyboard():
    return {
        "keyboard": [
            [{"text": "🖥 Мои устройства"},
             {"text": "📊 Статус"}],
            [{"text": "💬 Написать на экран"},
             {"text": "🖼 Сменить обои"}],
            [{"text": "🔄 Перезагрузка"},
             {"text": "⚙️ Настройки"}],
            [{"text": "📦 Скачать ZIP"}]
        ],
        "resize_keyboard": True
    }


def send_archive(chat_id):
    archive = requests.get(ZIP_URL, timeout=30)
    archive.raise_for_status()

    telegram(
        "sendDocument",
        {"chat_id": chat_id},
        {
            "document": (
                "Ratnik3000.zip",
                archive.content,
                "application/zip"
            )
        }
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
    command = (message.get("text") or "").strip()

    if not user_id or user_id != OWNER_ID:
        return "OK", 200

    if command in ("/start", "🏠 Главное меню"):
        send_message(
            user_id,
            "Ratnik3000\nПанель управления",
            main_keyboard()
        )

    elif command in ("/help",):
        send_message(
            user_id,
            "Команды:\n/start\n/help\n/ping\n/time\n/profile\n/about\n/download\n/status\n/devices"
        )

    elif command in ("/ping",):
        send_message(user_id, "Бот работает!")

    elif command == "/time":
        now = datetime.now(timezone.utc)
        send_message(
            user_id,
            "Время UTC: " + now.strftime("%H:%M:%S")
        )

    elif command == "/profile":
        send_message(
            user_id,
            f"Твой Telegram ID: {user_id}"
        )

    elif command == "/about":
        send_message(
            user_id,
            "Ratnik3000 — личный помощник."
        )

    elif command in ("/download", "📦 Скачать ZIP"):
        try:
            send_archive(user_id)
        except Exception:
            send_message(
                user_id,
                "Не удалось отправить архив. Проверь ZIP на GitHub."
            )

    elif command in ("/status", "📊 Статус"):
        send_message(
            user_id,
            "Статус бота: Онлайн\n"
            "Статус Windows-клиентов пока не подключён.",
            main_keyboard()
        )

    elif command in ("/devices", "🖥 Мои устройства"):
        send_message(
            user_id,
            "Устройства пока не зарегистрированы.\n"
            "Регистрация Windows-клиента будет добавлена отдельно.",
            main_keyboard()
        )

    elif command == "💬 Написать на экран":
        send_message(
            user_id,
            "Функция вывода сообщения на Windows пока не подключена."
        )

    elif command == "🖼 Сменить обои":
        send_message(
            user_id,
            "Функция смены обоев пока не подключена."
        )

    elif command == "🔄 Перезагрузка":
        send_message(
            user_id,
            "Перезагрузка пока не подключена. "
            "Для безопасности она потребует подтверждения на самом ПК."
        )

    elif command == "⚙️ Настройки":
        send_message(
            user_id,
            "Настройки Ratnik3000\n"
            "Windows-клиент пока не подключён.",
            main_keyboard()
        )

    else:
        send_message(
            user_id,
            "Неизвестная команда. Нажми /start."
        )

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
