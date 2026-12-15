from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.pagination import PageParams, count_total
from app.models.order import Order
from app.models.user import Role, SellerProfile, User
from app.schemas.common import Page, StatusUpdate
from app.schemas.order import OrderSummary
from app.schemas.user import CustomerOut

router = APIRouter(prefix="/customers", tags=["Admin: Customers"])


def _out(user: User, orders_count: int) -> CustomerOut:
    return CustomerOut(
        id=user.id, name=user.name, email=user.email, phone=user.phone, is_active=user.is_active,
        is_verified=user.is_verified, orders_count=orders_count, created_at=user.created_at,
    )


def _get_customer(db: Session, customer_id: str) -> User:
    user = db.scalars(select(User).where(User.id == customer_id, User.role == Role.CUSTOMER)).first()
    if user is None:
        raise HTTPException(404, "Customer not found.")
    return user


@router.get("", response_model=Page[CustomerOut])
def list_customers(
    search: str | None = None,
    status: Literal["active", "blocked"] | None = None,
    pp: PageParams = Depends(),
    db: Session = Depends(get_db),
):
    orders_count = select(func.count(Order.id)).where(Order.customer_id == User.id).correlate(User).scalar_subquery()
    stmt = select(User, orders_count.label("orders_count")).where(User.role == Role.CUSTOMER)
    if search:
        like = f"%{search.strip()}%"
        stmt = stmt.where(or_(User.name.ilike(like), User.email.ilike(like), User.id.ilike(like), User.phone.ilike(like)))
    if status:
        stmt = stmt.where(User.is_active.is_(status == "active"))

    total = count_total(db, stmt)
    rows = db.execute(stmt.order_by(User.created_at.desc(), User.id.desc()).offset(pp.offset).limit(pp.page_size)).all()
    return Page(items=[_out(u, c) for u, c in rows], total=total, page=pp.page, page_size=pp.page_size)


@router.patch("/{customer_id}/status", response_model=CustomerOut)
def set_customer_status(customer_id: str, data: StatusUpdate, db: Session = Depends(get_db)):
    """Block (is_active=false) or unblock a customer. Takes effect on their very next request."""
    user = _get_customer(db, customer_id)
    user.is_active = data.is_active
    db.commit()
    count = db.scalar(select(func.count(Order.id)).where(Order.customer_id == user.id)) or 0
    return _out(user, count)


@router.get("/{customer_id}/orders", response_model=Page[OrderSummary])
def customer_orders(customer_id: str, pp: PageParams = Depends(), db: Session = Depends(get_db)):
    _get_customer(db, customer_id)
    stmt = (
        select(Order, SellerProfile.store_name)
        .join(SellerProfile, SellerProfile.user_id == Order.seller_id, isouter=True)
        .where(Order.customer_id == customer_id)
    )
    total = count_total(db, stmt)
    rows = db.execute(stmt.order_by(Order.created_at.desc(), Order.id.desc()).offset(pp.offset).limit(pp.page_size)).all()
    items = [
        OrderSummary(id=o.id, seller_id=o.seller_id, seller_store=store, total=o.total, status=o.status, created_at=o.created_at)
        for o, store in rows
    ]
    return Page(items=items, total=total, page=pp.page, page_size=pp.page_size)