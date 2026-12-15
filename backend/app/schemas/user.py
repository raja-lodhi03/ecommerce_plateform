from pydantic import BaseModel, ConfigDict

from app.models.user import Role
from app.schemas.common import UtcOut


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    email: str
    phone: str | None
    role: Role
    must_change_password: bool


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class CustomerOut(BaseModel):
    id: str
    name: str
    email: str
    phone: str | None
    is_active: bool
    is_verified: bool
    orders_count: int
    created_at: UtcOut