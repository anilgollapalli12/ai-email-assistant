"""Streamlit dashboard for the saved emails."""
import streamlit as st
from sqlalchemy.orm import Session

from db import Email, engine, list_emails
from draft import write_draft


def mark_not_important(message_id: str):
    with Session(engine) as db:
        mail = db.get(Email, message_id)
        mail.important = False
        mail.status = "not_important"  # remembers that you corrected the AI
        db.commit()


def approve(message_id: str):
    update_draft(message_id, st.session_state[f"text-{message_id}"], "approved")


def update_draft(message_id: str, text: str, status: str):
    with Session(engine) as db:
        mail = db.get(Email, message_id)
        mail.draft = text
        mail.status = status
        db.commit()


st.title("AI Email Assistant")

emails = list_emails()
if not emails:
    st.info("No emails yet. Run python run.py, then refresh this page.")

only_important = st.toggle("Show only important emails")

for mail in sorted(emails, key=lambda m: not m.important):
    if only_important and not mail.important:
        continue
    with st.container(border=True):
        st.subheader(mail.subject)
        st.caption(f"From {mail.sender}")
        st.text(mail.summary)
        label = "Important" if mail.important else "Not important"
        st.text(f"{label}: {mail.reason}")
        if mail.important:
            st.button("Not important", key=mail.message_id,
                      on_click=mark_not_important, args=(mail.message_id,))

        if mail.needs_reply and mail.message_id.startswith("sample-"):
            if mail.status == "new" and st.button("Write draft", key=f"write-{mail.message_id}"):
                try:
                    update_draft(mail.message_id, write_draft(mail.message_id), "pending")
                    st.rerun()
                except Exception as error:
                    st.error(f"Could not write a draft: {error}")
            elif mail.status == "pending":
                st.text_area("Draft reply", mail.draft, key=f"text-{mail.message_id}")
                st.button("Approve", key=f"approve-{mail.message_id}",
                          on_click=approve, args=(mail.message_id,))
            elif mail.status == "approved":
                st.success("Approved (not sent yet)")
                st.text(mail.draft)