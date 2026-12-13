from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class IdCounter(Base):
    """One row per prefix (CUS, SEL, ADM, PRD, ORD). last_number only ever goes up."""

    __tablename__ = "id_counters"

    prefix: Mapped[str] = mapped_column(String(10), primary_key=True)
    last_number: Mapped[int] = mapped_column(Integer, default=0, nullable=False)