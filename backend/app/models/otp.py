import enum
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.core.utils import utcnow


class OtpPurpose(str, enum.Enum):
    SIGNUP = "signup"
    LOGIN = "login"
    FORGOT_PASSWORD = "forgot_password"


class OtpCode(Base):
    __tablename__ = "otp_codes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(150), index=True, nullable=False)
    purpose: Mapped[OtpPurpose] = mapped_column(
        Enum(OtpPurpose, values_callable=lambda e: [m.value for m in e], native_enum=False, length=30),
        nullable=False,
    )
    code_hash: Mapped[str] = mapped_column(String(255), nullable=False)   # OTP is stored hashed, never plain
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)   # created + 5 min
    attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # max 3
    last_sent_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)  # resend after 60 s
    is_used: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)