import enum
from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.utils import utcnow


class OrderStatus(str, enum.Enum):
    PLACED = "Placed"
    CONFIRMED = "Confirmed"
    SHIPPED = "Shipped"
    OUT_FOR_DELIVERY = "Out for delivery"
    DELIVERED = "Delivered"
    CANCELLED = "Cancelled"


def _status_col():
    return Enum(OrderStatus, values_callable=lambda e: [m.value for m in e], native_enum=False, length=30)


class Order(Base):
    """One order per seller. A cart with 2 sellers becomes 2 rows here."""

    __tablename__ = "orders"

    id: Mapped[str] = mapped_column(String(20), primary_key=True)  # ORD-0001
    customer_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    seller_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    coupon_id: Mapped[int | None] = mapped_column(ForeignKey("coupons.id"))

    # Address is COPIED here, so editing/deleting a saved address never changes old orders
    ship_name: Mapped[str] = mapped_column(String(100), nullable=False)
    ship_phone: Mapped[str] = mapped_column(String(20), nullable=False)
    ship_address: Mapped[str] = mapped_column(String(500), nullable=False)

    subtotal: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0, nullable=False)
    total: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

    status: Mapped[OrderStatus] = mapped_column(_status_col(), default=OrderStatus.PLACED, index=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True, nullable=False)

    customer = relationship("User", foreign_keys=[customer_id])
    seller = relationship("User", foreign_keys=[seller_id])
    items: Mapped[list["OrderItem"]] = relationship(back_populates="order", cascade="all, delete-orphan")
    history: Mapped[list["OrderStatusHistory"]] = relationship(
        back_populates="order", cascade="all, delete-orphan", order_by="OrderStatusHistory.changed_at"
    )


class OrderItem(Base):
    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.id"), index=True, nullable=False)
    product_id: Mapped[str] = mapped_column(ForeignKey("products.id"), index=True, nullable=False)

    # Snapshot: name and price at the time of ordering
    product_name: Mapped[str] = mapped_column(String(200), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    line_total: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

    order: Mapped[Order] = relationship(back_populates="items")
    product = relationship("Product")


class OrderStatusHistory(Base):
    """Powers the status timeline with dates."""

    __tablename__ = "order_status_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.id"), index=True, nullable=False)
    status: Mapped[OrderStatus] = mapped_column(_status_col(), nullable=False)
    changed_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)
    changed_by: Mapped[str | None] = mapped_column(ForeignKey("users.id"))

    order: Mapped[Order] = relationship(back_populates="history")