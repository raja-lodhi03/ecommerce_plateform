import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app.core.config import settings


# ---------- Passwords (bcrypt) ----------
def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except ValueError:  # e.g. password longer than bcrypt's 72-byte limit
        return False


# Used to keep login timing the same when the email does not exist
DUMMY_HASH = hash_password("dummy-password-for-timing")


# ---------- OTP ----------
def generate_otp() -> str:
    return f"{secrets.randbelow(1_000_000):06d}"  # 6 digits, cryptographically random


def hash_otp(email: str, purpose: str, otp: str) -> str:
    """HMAC-SHA256 with the server secret. Stored hashed, and useless if the DB leaks."""
    msg = f"{email}:{purpose}:{otp}".encode("utf-8")
    return hmac.new(settings.jwt_secret.encode("utf-8"), msg, hashlib.sha256).hexdigest()


def verify_otp_hash(email: str, purpose: str, otp: str, stored_hash: str) -> bool:
    return hmac.compare_digest(hash_otp(email, purpose, otp), stored_hash)


# ---------- JWT ----------
def create_access_token(user_id: str, role: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user_id,
        "role": role,
        "iat": now,
        "exp": now + timedelta(minutes=settings.access_token_minutes),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict:
    """Raises jwt.PyJWTError if the token is invalid, tampered with or expired."""
    return jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])

# ---------- Temporary password (for seller accounts created by the admin) ----------
def generate_temp_password(length: int = 10) -> str:
    letters = "abcdefghjkmnpqrstuvwxyzABCDEFGHJKMNPQRSTUVWXYZ"  # no look-alikes (l, I, O, 0, 1)
    digits = "23456789"
    chars = [secrets.choice(letters), secrets.choice(digits)]
    chars += [secrets.choice(letters + digits) for _ in range(length - 2)]
    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)