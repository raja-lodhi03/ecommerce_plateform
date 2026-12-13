"""First-admin setup script. Run from the backend folder:  python -m scripts.create_admin"""
import getpass
import sys

from sqlalchemy import select

import app.models  # noqa: F401
from app.core.database import Base, SessionLocal, engine
from app.core.id_generator import next_code, seed_counters
from app.core.security import hash_password
from app.models.user import Role, User
from app.schemas.auth import check_password_strength


def main() -> None:
    Base.metadata.create_all(bind=engine)  # works even if the server never ran
    with SessionLocal() as db:
        seed_counters(db)

        if db.scalars(select(User).where(User.role == Role.ADMIN)).first():
            if input("An admin already exists. Create another one? (y/N): ").strip().lower() != "y":
                sys.exit("Cancelled.")

        name = input("Admin name: ").strip()
        email = input("Admin email: ").strip().lower()
        phone = input("Phone (optional): ").strip() or None
        password = getpass.getpass("Password: ")
        if password != getpass.getpass("Confirm password: "):
            sys.exit("Passwords do not match.")
        try:
            check_password_strength(password)
        except ValueError as e:
            sys.exit(str(e))
        if not name or "@" not in email:
            sys.exit("A valid name and email are required.")
        if db.scalars(select(User).where(User.email == email)).first():
            sys.exit("That email is already registered.")

        admin = User(
            id=next_code(db, "ADM"), role=Role.ADMIN, name=name, email=email, phone=phone,
            password_hash=hash_password(password), is_verified=True, is_active=True,
        )
        db.add(admin)
        db.commit()
        print(f"Admin created: {admin.id} ({email})")


if __name__ == "__main__":
    main()