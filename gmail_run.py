"""Read recent Gmail inbox messages, analyse them, save them and send alerts."""
import base64
import os

from google import genai
from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from sqlalchemy.orm import Session

from alerts import send_alert
from db import Email, engine, save_email
from triage import triage

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]  # read only


def sign_in():
    creds = None
    if os.path.exists("gmail_token.json"):
        creds = Credentials.from_authorized_user_file("gmail_token.json", SCOPES)
    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
        except RefreshError:
            creds = None  # sign in again
    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
        creds = flow.run_local_server(port=0)
    with open("gmail_token.json", "w") as f:
        f.write(creds.to_json())
    return build("gmail", "v1", credentials=creds)


def plain_text(part: dict) -> str:
    data = part.get("body", {}).get("data")
    if part.get("mimeType") == "text/plain" and data:
        padded = data + "=" * (-len(data) % 4)
        return base64.urlsafe_b64decode(padded).decode("utf-8", errors="replace")
    return "".join(plain_text(p) for p in part.get("parts", []))


def main():
    messages = sign_in().users().messages()
    found = messages.list(userId="me", q="in:inbox newer_than:2d", maxResults=10).execute()
    client = genai.Client()

    for item in found.get("messages", []):
        message_id = f"gmail-{item['id']}"
        with Session(engine) as db:
            if db.get(Email, message_id):
                continue
        message = messages.get(userId="me", id=item["id"], format="full").execute()
        headers = {h["name"].lower(): h["value"] for h in message["payload"]["headers"]}
        mail = {
            "from": headers.get("from", ""),
            "subject": headers.get("subject", "(no subject)"),
            "body": (plain_text(message["payload"]) or message.get("snippet", ""))[:5000],
        }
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


if __name__ == "__main__":
    main()