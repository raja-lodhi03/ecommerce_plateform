from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.pagination import PageParams, count_total
from app.models.coupon import Coupon
from app.schemas.common import Page, StatusUpdate
from app.schemas.coupon import CouponCreate, CouponOut, CouponUpdate

router = APIRouter(prefix="/coupons", tags=["Admin: Coupons"])


def _get(db: Session, coupon_id: int) -> Coupon:
    c = db.get(Coupon, coupon_id)
    if c is None:
        raise HTTPException(404, "Coupon not found.")
    return c


@router.get("", response_model=Page[CouponOut])
def list_coupons(pp: PageParams = Depends(), db: Session = Depends(get_db)):
    stmt = select(Coupon)
    total = count_total(db, stmt)
    rows = db.scalars(stmt.order_by(Coupon.created_at.desc(), Coupon.id.desc()).offset(pp.offset).limit(pp.page_size)).all()
    return Page(items=[CouponOut.model_validate(c, from_attributes=True) for c in rows],
                total=total, page=pp.page, page_size=pp.page_size)


@router.post("", response_model=CouponOut, status_code=201)
def create_coupon(data: CouponCreate, db: Session = Depends(get_db)):
    if db.scalars(select(Coupon.id).where(func.upper(Coupon.code) == data.code)).first():
        raise HTTPException(409, "A coupon with this code already exists.")
    c = Coupon(**data.model_dump())
    db.add(c)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "A coupon with this code already exists.")
    return CouponOut.model_validate(c, from_attributes=True)


@router.put("/{coupon_id}", response_model=CouponOut)
def update_coupon(coupon_id: int, data: CouponUpdate, db: Session = Depends(get_db)):
    c = _get(db, coupon_id)
    if data.usage_limit < c.used_count:
        raise HTTPException(400, f"Usage limit cannot be below the {c.used_count} uses already recorded.")
    for field, value in data.model_dump().items():
        setattr(c, field, value)
    db.commit()
    return CouponOut.model_validate(c, from_attributes=True)


@router.patch("/{coupon_id}/status", response_model=CouponOut)
def set_coupon_status(coupon_id: int, data: StatusUpdate, db: Session = Depends(get_db)):
    c = _get(db, coupon_id)
    c.is_active = data.is_active
    db.commit()
    return CouponOut.model_validate(c, from_attributes=True)