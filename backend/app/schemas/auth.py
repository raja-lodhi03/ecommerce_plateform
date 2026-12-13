import re
from typing import Annotated

from pydantic import AfterValidator, BaseModel, EmailStr, Field

from app.models.otp import OtpPurpose


def check_password_strength(v: str) -> str:
    if len(v) < 8:
        raise ValueError("Password must be at least 8 characters")
    if len(v.encode("utf-8")) > 72:  # bcrypt limit
        raise ValueError("Password is too long (max 72 bytes)")
    if not re.search(r"[A-Za-z]", v) or not re.search(r"\d", v):
        raise ValueError("Password must contain at least one letter and one number")
    return v


Email = Annotated[EmailStr, AfterValidator(lambda v: v.strip().lower())]
NewPassword = Annotated[str, AfterValidator(check_password_strength)]
Otp = Annotated[str, Field(pattern=r"^\d{6}$")]


class SignupRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: Email
    phone: str = Field(pattern=r"^(\+91)?[6-9]\d{9}$")
    password: NewPassword


class VerifyOtpRequest(BaseModel):
    email: Email
    otp: Otp


class ResendOtpRequest(BaseModel):
    email: Email
    purpose: OtpPurpose


class LoginRequest(BaseModel):
    email: Email
    password: str = Field(min_length=1, max_length=128)


class ForgotPasswordRequest(BaseModel):
    email: Email


class ResetPasswordRequest(BaseModel):
    email: Email
    otp: Otp
    new_password: NewPassword


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: NewPassword


class MessageResponse(BaseModel):
    message: str