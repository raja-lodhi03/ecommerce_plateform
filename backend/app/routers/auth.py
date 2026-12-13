from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.otp import OtpCode
from app.models.user import User
from app.schemas.auth import (
    ChangePasswordRequest, ForgotPasswordRequest, LoginRequest, MessageResponse,
    ResendOtpRequest, ResetPasswordRequest, SignupRequest, VerifyOtpRequest,
)
from app.schemas.user import TokenResponse, UserOut
from app.services import auth_service, otp_service

router = APIRouter(prefix="/api/auth", tags=["Auth"])


@router.post("/signup", response_model=MessageResponse)
def signup(data: SignupRequest, db: Session = Depends(get_db)):
    auth_service.signup(db, data)
    return {"message": "OTP sent to your email. Verify it to activate your account."}


@router.post("/verify-signup-otp", response_model=MessageResponse)
def verify_signup_otp(data: VerifyOtpRequest, db: Session = Depends(get_db)):
    auth_service.verify_signup(db, data)
    return {"message": "Email verified. You can now log in."}


@router.post("/login", response_model=MessageResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    auth_service.login(db, data)
    return {"message": "OTP sent to your email."}


@router.post("/verify-login-otp", response_model=TokenResponse)
def verify_login_otp(data: VerifyOtpRequest, db: Session = Depends(get_db)):
    token, user = auth_service.verify_login(db, data)
    return TokenResponse(access_token=token, user=UserOut.model_validate(user))


@router.post("/resend-otp", response_model=MessageResponse)
def resend_otp(data: ResendOtpRequest, db: Session = Depends(get_db)):
    """Only works if an OTP was already requested for this email + purpose (so it can't be
    used to spam arbitrary inboxes). Enforces the 60-second rule."""
    has_previous = db.scalars(
        select(OtpCode.id).where(OtpCode.email == data.email, OtpCode.purpose == data.purpose).limit(1)
    ).first()
    user = db.scalars(select(User).where(User.email == data.email)).first()
    if has_previous and user and user.is_active:
        otp_service.issue_otp(db, user.email, data.purpose, user.name)
        db.commit()
    return {"message": "If an OTP was requested for this email, a new one has been sent."}


@router.post("/forgot-password", response_model=MessageResponse)
def forgot_password(data: ForgotPasswordRequest, db: Session = Depends(get_db)):
    auth_service.forgot_password(db, data.email)
    return {"message": "If this email is registered, an OTP has been sent."}


@router.post("/reset-password", response_model=MessageResponse)
def reset_password(data: ResetPasswordRequest, db: Session = Depends(get_db)):
    auth_service.reset_password(db, data)
    return {"message": "Password reset. You can now log in."}


@router.post("/change-password", response_model=MessageResponse)
def change_password(
    data: ChangePasswordRequest,
    user: User = Depends(get_current_user),  # any logged-in role, even with a temporary password
    db: Session = Depends(get_db),
):
    auth_service.change_password(db, user, data)
    return {"message": "Password changed."}


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user