from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.pagination import PageParams, count_total
from app.models.product import Product
from app.models.user import Role, SellerProfile, User
from app.schemas.common import Page, StatusUpdate
from app.schemas.seller import SellerCreate, SellerOut, SellerUpdate
from app.services import seller_service

router = APIRouter(prefix="/sellers", tags=["Admin: Sellers"])


def _base_stmt():
    products_count = (
        select(func.count(Product.id)).where(Product.seller_id == User.id).correlate(User).scalar_subquery()
    )
    return (
        select(User, SellerProfile, products_count.label("products_count"))
        .join(SellerProfile, SellerProfile.user_id == User.id)
        .where(User.role == Role.SELLER)
    )


def _out(user: User, profile: SellerProfile, products_count: int) -> SellerOut:
    return SellerOut(
        id=user.id, name=user.name, email=user.email, phone=user.phone,
        store_name=profile.store_name, contact_email=profile.contact_email,
        contact_phone=profile.contact_phone, address=profile.address,
        is_active=user.is_active, products_count=products_count, created_at=user.created_at,
    )


def _get_row(db: Session, seller_id: str):
    row = db.execute(_base_stmt().where(User.id == seller_id)).first()
    if row is None:
        raise HTTPException(404, "Seller not found.")
    return row


@router.post("", response_model=SellerOut, status_code=201)
def create_seller(data: SellerCreate, db: Session = Depends(get_db)):
    user, profile = seller_service.create_seller(db, data)
    return _out(user, profile, 0)


@router.get("", response_model=Page[SellerOut])
def list_sellers(
    search: str | None = None,
    status: Literal["active", "inactive"] | None = None,
    pp: PageParams = Depends(),
    db: Session = Depends(get_db),
):
    stmt = _base_stmt()
    if search:
        like = f"%{search.strip()}%"
        stmt = stmt.where(or_(
            User.name.ilike(like), User.email.ilike(like), User.id.ilike(like), SellerProfile.store_name.ilike(like)
        ))
    if status:
        stmt = stmt.where(User.is_active.is_(status == "active"))

    total = count_total(db, stmt)
    rows = db.execute(stmt.order_by(User.created_at.desc(), User.id.desc()).offset(pp.offset).limit(pp.page_size)).all()
    return Page(items=[_out(u, p, c) for u, p, c in rows], total=total, page=pp.page, page_size=pp.page_size)


@router.get("/{seller_id}", response_model=SellerOut)
def get_seller(seller_id: str, db: Session = Depends(get_db)):
    user, profile, count = _get_row(db, seller_id)
    return _out(user, profile, count)


@router.put("/{seller_id}", response_model=SellerOut)
def update_seller(seller_id: str, data: SellerUpdate, db: Session = Depends(get_db)):
    user, profile, count = _get_row(db, seller_id)
    user.name, user.phone = data.name, data.phone
    profile.store_name, profile.contact_email = data.store_name, data.contact_email
    profile.contact_phone, profile.address = data.contact_phone, data.address
    db.commit()
    return _out(user, profile, count)


@router.patch("/{seller_id}/status", response_model=SellerOut)
def set_seller_status(seller_id: str, data: StatusUpdate, db: Session = Depends(get_db)):
    """Deactivate / reactivate. A deactivated seller cannot log in, their existing token stops
    working immediately, and (Phase 6) all their products disappear from the storefront."""
    user, profile, count = _get_row(db, seller_id)
    user.is_active = data.is_active
    db.commit()
    return _out(user, profile, count)