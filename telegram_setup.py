"""Check the bot token, find your chat ID and send a test alert."""
import json
import re
import urllib.error
import urllib.parse
import urllib.request


def call(token, method, **params):
    url = f"https://api.telegram.org/bot{token}/{method}"
    data = urllib.parse.urlencode(params).encode() if params else None
    with urllib.request.urlopen(url, data=data, timeout=20) as response:
        return json.load(response)["result"]


def main():
    try:
        with open("token.txt", encoding="utf-8-sig") as f:
            match = re.search(r"\d{6,}:[\w-]{30,}", f.read())
    except FileNotFoundError:
        return print("token.txt not found. Run: notepad token.txt")
    if not match:
        return print("No token found in token.txt. Paste it there and save.")
    token = match.group()

    try:
        print("Token works for bot:", call(token, "getMe")["username"])
        chats = [u["message"]["chat"]["id"] for u in call(token, "getUpdates") if "message" in u]
        if not chats:
            return print("Send 'hi' to your bot in Telegram, then run this again.")
        with open("telegram_chat.txt", "w") as f:
            f.write(str(chats[-1]))
        call(token, "sendMessage", chat_id=chats[-1], text="Test alert from your Email Assistant")
        print("Test alert sent. Check Telegram.")
    except urllib.error.HTTPError as error:
        print("Telegram rejected the request:", error.code)
    except urllib.error.URLError:
        print("Cannot reach Telegram. Check your internet or try a mobile hotspot.")


if __name__ == "__main__":
    main()
