from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.counter import IdCounter

PREFIXES = ["CUS", "SEL", "ADM", "PRD", "ORD"]


def seed_counters(db: Session) -> None:
    """Make sure every prefix has a counter row (called once at startup)."""
    existing = set(db.scalars(select(IdCounter.prefix)))
    for prefix in PREFIXES:
        if prefix not in existing:
            db.add(IdCounter(prefix=prefix, last_number=0))
    db.commit()


def next_code(db: Session, prefix: str) -> str:
    """Returns CUS-0001, CUS-0002 ... Never reused.

    Locks the counter row (SELECT ... FOR UPDATE) so two requests at the same moment
    can never get the same number. Call it inside the same transaction that inserts the row.
    """
    counter = db.execute(
        select(IdCounter).where(IdCounter.prefix == prefix).with_for_update()
    ).scalar_one()
    counter.last_number += 1
    db.flush()
    return f"{prefix}-{counter.last_number:04d}"