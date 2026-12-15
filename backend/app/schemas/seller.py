from pydantic import BaseModel, Field

from app.schemas.auth import Email
from app.schemas.common import UtcOut

PHONE = r"^(\+91)?[6-9]\d{9}$"


class SellerCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: Email
    phone: str = Field(pattern=PHONE)
    store_name: str = Field(min_length=2, max_length=150)
    contact_email: Email | None = None
    contact_phone: str | None = Field(default=None, pattern=PHONE)
    address: str | None = Field(default=None, max_length=300)


class SellerUpdate(BaseModel):  # email is not editable: it is the login identity
    name: str = Field(min_length=2, max_length=100)
    phone: str = Field(pattern=PHONE)
    store_name: str = Field(min_length=2, max_length=150)
    contact_email: Email | None = None
    contact_phone: str | None = Field(default=None, pattern=PHONE)
    address: str | None = Field(default=None, max_length=300)


class SellerOut(BaseModel):
    id: str
    name: str
    email: str
    phone: str | None
    store_name: str
    contact_email: str | None
    contact_phone: str | None
    address: str | None
    is_active: bool
    products_count: int
    created_at: UtcOut