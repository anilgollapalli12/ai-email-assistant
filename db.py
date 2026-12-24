"""SQLite storage for the email assistant."""
from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

engine = create_engine("sqlite:///emails.db")


class Base(DeclarativeBase):
    pass


class Email(Base):
    __tablename__ = "emails"
    message_id: Mapped[str] = mapped_column(primary_key=True)
    sender: Mapped[str]
    subject: Mapped[str]
    summary: Mapped[str]
    important: Mapped[bool]
    reason: Mapped[str]
    needs_reply: Mapped[bool]
    draft: Mapped[str] = mapped_column(default="")
    status: Mapped[str] = mapped_column(default="new")  # new, pending, sent


Base.metadata.create_all(engine)


def save_email(**fields) -> bool:
    """Save a new email. Returns False if it was already saved."""
    with Session(engine) as db:
        if db.get(Email, fields["message_id"]):
            return False
        db.add(Email(**fields))
        db.commit()
        return True


def list_emails() -> list[Email]:
    with Session(engine) as db:
        return list(db.scalars(select(Email)))


if __name__ == "__main__":
    added = save_email(
        message_id="test-1", sender="hr@example.com", subject="Interview",
        summary="Interview tomorrow at 10 AM.", important=True,
        reason="Needs confirmation", needs_reply=True,
    )
    print("Saved" if added else "Already saved")
    for mail in list_emails():
        print(mail.subject, "|", mail.important, "|", mail.status)