from pydantic import BaseModel

from app.models.order import OrderStatus
from app.schemas.common import Money, UtcOut


class OrderSummary(BaseModel):
    id: str
    seller_id: str
    seller_store: str | None
    total: Money
    status: OrderStatus
    created_at: UtcOut