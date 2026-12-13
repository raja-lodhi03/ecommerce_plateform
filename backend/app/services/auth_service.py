from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.id_generator import next_code
from app.core.security import (
    DUMMY_HASH, create_access_token, hash_password, verify_password,
)
from app.models.otp import OtpPurpose
from app.models.user import Role, User
from app.schemas.auth import (
    ChangePasswordRequest, LoginRequest, ResetPasswordRequest, SignupRequest, VerifyOtpRequest,
)
from app.services import otp_service


def _by_email(db: Session, email: str) -> User | None:
    return db.scalars(select(User).where(User.email == email)).first()


def signup(db: Session, data: SignupRequest) -> None:
    user = _by_email(db, data.email)
    if user and (user.is_verified or user.role != Role.CUSTOMER):
        raise HTTPException(409, "This email is already registered.")

    if user:  # earlier signup never verified: update details and send a fresh OTP
        user.name, user.phone = data.name, data.phone
        user.password_hash = hash_password(data.password)
    else:
        user = User(
            id=next_code(db, "CUS"),
            role=Role.CUSTOMER,
            name=data.name,
            email=data.email,
            phone=data.phone,
            password_hash=hash_password(data.password),
            is_verified=False,
            is_active=True,
        )
        db.add(user)
    db.flush()

    otp_service.issue_otp(db, user.email, OtpPurpose.SIGNUP, user.name)
    try:
        db.commit()
    except IntegrityError:  # two signups with the same email at the same moment
        db.rollback()
        raise HTTPException(409, "This email is already registered.")


def verify_signup(db: Session, data: VerifyOtpRequest) -> None:
    otp_service.verify_otp(db, data.email, OtpPurpose.SIGNUP, data.otp)
    user = _by_email(db, data.email)
    if user is None:
        raise HTTPException(400, "Invalid request.")
    user.is_verified = True
    db.commit()


def login(db: Session, data: LoginRequest) -> None:
    """Step 1 of login: check the password, then email an OTP. No token yet."""
    user = _by_email(db, data.email)
    if user is None:
        verify_password(data.password, DUMMY_HASH)  # same timing as a real check
        raise HTTPException(401, "Invalid email or password.")
    if not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Invalid email or password.")

    if user.role == Role.CUSTOMER and not user.is_verified:
        raise HTTPException(403, "Email not verified. Please complete the sign-up verification.")
    if not user.is_active:
        raise HTTPException(403, "Your account is blocked or deactivated. Please contact support.")

    otp_service.issue_otp(db, user.email, OtpPurpose.LOGIN, user.name)
    db.commit()


def verify_login(db: Session, data: VerifyOtpRequest) -> tuple[str, User]:
    """Step 2 of login: check the OTP, then issue the JWT."""
    otp_service.verify_otp(db, data.email, OtpPurpose.LOGIN, data.otp)
    user = _by_email(db, data.email)
    if user is None or not user.is_active:
        raise HTTPException(403, "Your account is blocked or deactivated. Please contact support.")
    db.commit()  # saves the OTP as used
    return create_access_token(user.id, user.role.value), user


def forgot_password(db: Session, email: str) -> None:
    user = _by_email(db, email)
    if user and user.is_active and (user.is_verified or user.role != Role.CUSTOMER):
        try:
            otp_service.issue_otp(db, user.email, OtpPurpose.FORGOT_PASSWORD, user.name)
            db.commit()
        except HTTPException as e:
            if e.status_code != 429:  # swallow the cooldown so the answer never reveals the account
                raise
            db.rollback()
    # The router always returns the same message, whether or not the email exists


def reset_password(db: Session, data: ResetPasswordRequest) -> None:
    otp_service.verify_otp(db, data.email, OtpPurpose.FORGOT_PASSWORD, data.otp)
    user = _by_email(db, data.email)
    if user is None:
        raise HTTPException(400, "Invalid request.")
    user.password_hash = hash_password(data.new_password)
    user.must_change_password = False
    db.commit()


def change_password(db: Session, user: User, data: ChangePasswordRequest) -> None:
    if not verify_password(data.current_password, user.password_hash):
        raise HTTPException(400, "Current password is incorrect.")
    if data.current_password == data.new_password:
        raise HTTPException(400, "New password must be different from the current one.")
    user.password_hash = hash_password(data.new_password)
    user.must_change_password = False
    db.commit()