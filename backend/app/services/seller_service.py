from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.email import send_seller_welcome
from app.core.id_generator import next_code
from app.core.security import generate_temp_password, hash_password
from app.models.user import Role, SellerProfile, User
from app.schemas.seller import SellerCreate


def create_seller(db: Session, data: SellerCreate) -> tuple[User, SellerProfile]:
    if db.scalars(select(User.id).where(User.email == data.email)).first():
        raise HTTPException(409, "This email is already registered.")

    temp_password = generate_temp_password()
    user = User(
        id=next_code(db, "SEL"),
        role=Role.SELLER,
        name=data.name,
        email=data.email,
        phone=data.phone,
        password_hash=hash_password(temp_password),
        is_verified=True,
        is_active=True,
        must_change_password=True,  # forced password change on first login
    )
    profile = SellerProfile(
        user_id=user.id,
        store_name=data.store_name,
        contact_email=data.contact_email,
        contact_phone=data.contact_phone,
        address=data.address,
    )
    db.add_all([user, profile])
    db.flush()

    # Email BEFORE commit: if sending fails, nothing is saved and the admin can simply retry
    send_seller_welcome(user.email, user.name, user.id, temp_password)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "This email is already registered.")
    return user, profile