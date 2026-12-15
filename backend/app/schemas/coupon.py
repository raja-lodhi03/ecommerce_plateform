from decimal import Decimal
from typing import Annotated

from pydantic import AfterValidator, BaseModel, Field, model_validator

from app.models.coupon import CouponType
from app.schemas.common import Money, UtcIn, UtcOut

CouponCode = Annotated[
    str,
    Field(min_length=3, max_length=30, pattern=r"^[A-Za-z0-9_-]+$"),
    AfterValidator(lambda v: v.upper()),
]


class _CouponRules(BaseModel):
    type: CouponType
    value: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    min_cart_value: Decimal = Field(default=Decimal("0"), ge=0, max_digits=10, decimal_places=2)
    max_discount: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    starts_at: UtcIn
    expires_at: UtcIn
    usage_limit: int = Field(ge=1)

    @model_validator(mode="after")
    def check_rules(self):
        if self.type == CouponType.PERCENTAGE and self.value > 100:
            raise ValueError("Percentage value cannot be more than 100")
        if self.type == CouponType.FLAT and self.max_discount is not None:
            raise ValueError("Maximum discount applies only to percentage coupons")
        if self.expires_at <= self.starts_at:
            raise ValueError("Expiry must be after the start date")
        return self


class CouponCreate(_CouponRules):
    code: CouponCode


class CouponUpdate(_CouponRules):  # the code itself cannot be changed
    pass


class CouponOut(BaseModel):
    id: int
    code: str
    type: CouponType
    value: Money
    min_cart_value: Money
    max_discount: Money | None
    starts_at: UtcOut
    expires_at: UtcOut
    usage_limit: int
    used_count: int
    is_active: bool