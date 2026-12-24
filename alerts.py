"""Send a Telegram alert for an important email."""
import re

from telegram_setup import call


def send_alert(subject: str, summary: str, reason: str):
    with open("token.txt", encoding="utf-8-sig") as f:
        token = re.search(r"\d{6,}:[\w-]{30,}", f.read()).group()
    with open("telegram_chat.txt") as f:
        chat_id = f.read().strip()
    text = f"Important email: {subject}\n\n{summary}\n\nWhy: {reason}"
    call(token, "sendMessage", chat_id=chat_id, text=text)