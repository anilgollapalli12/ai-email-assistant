# AI Email Assistant

Important emails, such as interview calls and deadlines, are easy to miss. This assistant summarises each email, decides whether it is important (with a reason), sends a Telegram alert and drafts a reply for human review.

## Flow
Sample email → Gemini analysis → SQLite → Telegram alert → draft → human approval

## Features
- Summary and importance decision with a reason
- Telegram alerts for important emails
- Editable reply drafts with an Approve button (nothing is sent)
- "Not important" button that records your correction
- Prompt tells the model to treat email text as untrusted data

## Tech stack
Python, Gemini API, SQLite (SQLAlchemy), Streamlit, Telegram Bot API

## Run it
1. `python -m pip install -r requirements.txt`
2. Set the `GEMINI_API_KEY` environment variable
3. Put your bot token in `token.txt`, send your bot "hi", then run `python telegram_setup.py`
4. `python run.py`
5. `python -m streamlit run app.py`

## Accuracy
Tested on 14 made-up emails labelled by hand (run `python triage.py`).

| Measure | Result |
|---|---|
| Important emails caught | _add result_ |
| False alarms | _add result_ |
| Overall correct | _add result_ |

## Limitations and next steps
- Uses fake sample emails; Gmail is not connected yet
- 14 samples is a small test; 50–100 would be more reliable
- Corrections are saved but not yet used to improve later decisions