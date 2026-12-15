from datetime import datetime, timezone
from decimal import Decimal
from typing import Annotated, Generic, TypeVar

from pydantic import AfterValidator, BaseModel, PlainSerializer

T = TypeVar("T")


def _to_naive_utc(v: datetime) -> datetime:
    if v.tzinfo is not None:
        return v.astimezone(timezone.utc).replace(tzinfo=None)
    return v


def _to_iso_z(v: datetime) -> str:
    return v.replace(tzinfo=timezone.utc).isoformat().replace("+00:00", "Z")


# Datetimes in the API are always UTC. Input is converted to naive UTC for the DB,
# output always ends with "Z" so the browser converts it to the user's local time correctly.
UtcIn = Annotated[datetime, AfterValidator(_to_naive_utc)]
UtcOut = Annotated[datetime, PlainSerializer(_to_iso_z, return_type=str)]

# Money is sent to the frontend as a plain number (750.0), not a string
Money = Annotated[Decimal, PlainSerializer(lambda d: float(d), return_type=float)]


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    page_size: int


class StatusUpdate(BaseModel):
    is_active: bool