from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.pagination import PageParams, count_total
from app.models.category import Category
from app.models.product import Product
from app.schemas.category import CategoryIn, CategoryOut
from app.schemas.common import Page, StatusUpdate

router = APIRouter(prefix="/categories", tags=["Admin: Categories"])


def _count(db: Session, category_id: int) -> int:
    return db.scalar(select(func.count(Product.id)).where(Product.category_id == category_id)) or 0


def _out(c: Category, count: int) -> CategoryOut:
    return CategoryOut(id=c.id, name=c.name, is_active=c.is_active, products_count=count)


def _get(db: Session, category_id: int) -> Category:
    c = db.get(Category, category_id)
    if c is None:
        raise HTTPException(404, "Category not found.")
    return c


def _ensure_unique(db: Session, name: str, exclude_id: int | None = None) -> None:
    stmt = select(Category.id).where(func.lower(Category.name) == name.lower())
    if exclude_id is not None:
        stmt = stmt.where(Category.id != exclude_id)
    if db.scalars(stmt).first():
        raise HTTPException(409, "A category with this name already exists.")


@router.get("", response_model=Page[CategoryOut])
def list_categories(pp: PageParams = Depends(), db: Session = Depends(get_db)):
    count = select(func.count(Product.id)).where(Product.category_id == Category.id).correlate(Category).scalar_subquery()
    stmt = select(Category, count.label("products_count"))
    total = count_total(db, stmt)
    rows = db.execute(stmt.order_by(Category.name).offset(pp.offset).limit(pp.page_size)).all()
    return Page(items=[_out(c, n) for c, n in rows], total=total, page=pp.page, page_size=pp.page_size)


@router.post("", response_model=CategoryOut, status_code=201)
def create_category(data: CategoryIn, db: Session = Depends(get_db)):
    name = data.name.strip()
    _ensure_unique(db, name)
    c = Category(name=name)
    db.add(c)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "A category with this name already exists.")
    return _out(c, 0)


@router.put("/{category_id}", response_model=CategoryOut)
def update_category(category_id: int, data: CategoryIn, db: Session = Depends(get_db)):
    c = _get(db, category_id)
    name = data.name.strip()
    _ensure_unique(db, name, exclude_id=c.id)
    c.name = name
    db.commit()
    return _out(c, _count(db, c.id))


@router.patch("/{category_id}/status", response_model=CategoryOut)
def set_category_status(category_id: int, data: StatusUpdate, db: Session = Depends(get_db)):
    """Deactivated categories disappear from the storefront menu and from the seller's
    category dropdown. Their products are hidden from the storefront too (Phase 6)."""
    c = _get(db, category_id)
    c.is_active = data.is_active
    db.commit()
    return _out(c, _count(db, c.id))