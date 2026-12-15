import logging
import smtplib
import ssl
from email.message import EmailMessage

from fastapi import HTTPException

from app.core.config import settings

log = logging.getLogger(__name__)


def send_email(to: str, subject: str, body: str) -> None:
    # Development mode: no SMTP configured -> print the email in the console
    if not settings.smtp_user:
        print(f"\n===== DEV EMAIL (SMTP not configured) =====\nTo: {to}\nSubject: {subject}\n\n{body}\n===========================================\n")
        return

    msg = EmailMessage()
    msg["From"] = f"{settings.smtp_from_name} <{settings.smtp_user}>"
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)

    try:
        context = ssl.create_default_context()
        if settings.smtp_port == 465:
            with smtplib.SMTP_SSL(settings.smtp_host, settings.smtp_port, context=context, timeout=15) as s:
                s.login(settings.smtp_user, settings.smtp_password)
                s.send_message(msg)
        else:  # 587 -> STARTTLS
            with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=15) as s:
                s.starttls(context=context)
                s.login(settings.smtp_user, settings.smtp_password)
                s.send_message(msg)
    except (smtplib.SMTPException, OSError):
        log.exception("Failed to send email to %s", to)
        raise HTTPException(status_code=502, detail="Could not send the email. Please try again.")


def send_otp_email(to: str, name: str, otp: str, purpose_label: str) -> None:
    send_email(
        to,
        f"Your {purpose_label} code: {otp}",
        f"Hi {name},\n\nYour one-time code for {purpose_label} is: {otp}\n\n"
        f"It is valid for {settings.otp_expiry_minutes} minutes. Never share this code with anyone.\n",
    )

def send_seller_welcome(to: str, name: str, seller_id: str, temp_password: str) -> None:
    send_email(
        to,
        "Your seller account is ready",
        f"Hi {name},\n\nAn administrator created a seller account for you.\n\n"
        f"Seller ID: {seller_id}\nLogin email: {to}\nTemporary password: {temp_password}\n\n"
        f"Log in at {settings.frontend_url}/login. We will also email you a one-time code at every login.\n"
        f"You must change this temporary password the first time you log in.\n",
    )

