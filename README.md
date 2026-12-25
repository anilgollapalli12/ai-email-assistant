# AI Email Assistant

Important emails, such as interview calls and deadlines, are easy to miss. This assistant summarises each email, decides whether it is important (with a reason), sends a Telegram alert and drafts replies for human review.

## Flow
Email (sample file or Gmail) → Gemini analysis → SQLite → Telegram alert → dashboard

On the dashboard: reply draft → human approval

## Features
- Summary and importance decision with a reason
- Telegram alerts for important emails
- Gmail inbox reading with read-only access
- Editable reply drafts for sample and Gmail messages, with an Approve button (nothing is sent)
- "Not important" button that records your correction
- Prompt tells the model to treat email text as untrusted data

## Tech stack
Python, Gemini API, Gmail API, SQLite (SQLAlchemy), Streamlit, Telegram Bot API

## Setup
1. Install the libraries: `python -m pip install -r requirements.txt`
2. Set the `GEMINI_API_KEY` environment variable
3. Create a Telegram bot with BotFather, put its token in `token.txt`, send the bot "hi", then run `python telegram_setup.py`
4. For Gmail: enable the Gmail API in Google Cloud, create a Desktop app OAuth client and save it as `credentials.json`. Add your test account as a test user.

## Run
- Sample emails: `python run.py`
- Test Gmail inbox: `python gmail_run.py`
- Dashboard: `python -m streamlit run app.py`

## Accuracy
`python triage.py` checks the decisions against hand-labelled, made-up emails in `samples.json`.

## Security and privacy
- Do not commit `token.txt`, `telegram_chat.txt`, `credentials.json`, `gmail_token.json` or any `.db` file
- Use test emails only: email text is sent to Gemini, and summaries of important emails to Telegram

## Limitations and next steps
- Approved replies are not sent; Gmail access is read-only
- New mail is checked only when the script is run
- Corrections are saved but not yet used to improve later decisions
- A larger labelled set (50–100 emails) is needed to measure accuracy properly
