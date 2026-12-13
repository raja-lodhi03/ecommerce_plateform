import math
from datetime import timedelta

from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.email import send_otp_email
from app.core.security import generate_otp, hash_otp, verify_otp_hash
from app.core.utils import utcnow
from app.models.otp import OtpCode, OtpPurpose

LABELS = {
    OtpPurpose.SIGNUP: "email verification",
    OtpPurpose.LOGIN: "login",
    OtpPurpose.FORGOT_PASSWORD: "password reset",
}


def issue_otp(db: Session, email: str, purpose: OtpPurpose, name: str) -> None:
    """Create a new OTP and email it. Does NOT commit: the caller commits, so if the
    email fails nothing is saved."""
    now = utcnow()

    last = db.scalars(
        select(OtpCode)
        .where(OtpCode.email == email, OtpCode.purpose == purpose)
        .order_by(OtpCode.id.desc())
        .limit(1)
    ).first()

    # Resend only after 60 seconds (applies while the previous OTP is still pending)
    if last and not last.is_used:
        wait = settings.otp_resend_seconds - (now - last.last_sent_at).total_seconds()
        if wait > 0:
            secs = math.ceil(wait)
            raise HTTPException(
                status_code=429,
                detail=f"Please wait {secs} seconds before requesting a new OTP.",
                headers={"Retry-After": str(secs)},
            )

    # Invalidate older pending OTPs for this email + purpose
    db.execute(
        update(OtpCode)
        .where(OtpCode.email == email, OtpCode.purpose == purpose, OtpCode.is_used.is_(False))
        .values(is_used=True)
    )

    otp = generate_otp()
    db.add(
        OtpCode(
            email=email,
            purpose=purpose,
            code_hash=hash_otp(email, purpose.value, otp),
            expires_at=now + timedelta(minutes=settings.otp_expiry_minutes),
            last_sent_at=now,
        )
    )
    db.flush()
    send_otp_email(email, name, otp, LABELS[purpose])


def verify_otp(db: Session, email: str, purpose: OtpPurpose, code: str) -> None:
    """Checks the OTP rules. On success marks it used (caller commits).
    On failure it commits the attempt counter BEFORE raising, otherwise the rollback
    would erase the failed attempt."""
    row = db.scalars(
        select(OtpCode)
        .where(OtpCode.email == email, OtpCode.purpose == purpose, OtpCode.is_used.is_(False))
        .order_by(OtpCode.id.desc())
        .limit(1)
        .with_for_update()  # stops parallel requests from guessing faster than 3 attempts
    ).first()

    if row is None:
        raise HTTPException(400, "No active OTP. Please request a new one.")

    if row.expires_at < utcnow():
        row.is_used = True
        db.commit()
        raise HTTPException(400, "OTP has expired. Please request a new one.")

    if row.attempts >= settings.otp_max_attempts:
        raise HTTPException(400, "Too many wrong attempts. Please request a new OTP.")

    if not verify_otp_hash(email, purpose.value, code, row.code_hash):
        row.attempts += 1
        db.commit()
        left = settings.otp_max_attempts - row.attempts
        if left > 0:
            raise HTTPException(400, f"Invalid OTP. {left} attempt(s) left.")
        raise HTTPException(400, "Invalid OTP. No attempts left, please request a new OTP.")

    row.is_used = True