import json

from google import genai
from sqlalchemy.orm import Session

from alerts import send_alert
from db import Email, engine, save_email
from triage import triage

client = genai.Client()
with open("samples.json", encoding="utf-8") as f:
    mails = json.load(f)

for number, mail in enumerate(mails, 1):
    message_id = f"sample-{number}"
    with Session(engine) as db:
        if db.get(Email, message_id):
            continue  # already processed, so no API call
    result = triage(client, mail)
    save_email(message_id=message_id, sender=mail["from"], subject=mail["subject"],
               **result.model_dump(exclude={"suspicious"}))
    print("Saved:", mail["subject"])
    if result.important:
        try:
            send_alert(mail["subject"], result.summary, result.reason)
            print("  Telegram alert sent")
        except Exception as error:
            print("  Alert failed:", type(error).__name__)