"""Columns and behavior shared by every stored entity."""
import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def utc_now():
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    """Registry of every table, used to create the schema."""


class BaseModel:
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # Sample rows shown in the public demo; the API refuses to change them.
    is_seed: Mapped[bool] = mapped_column(Boolean, default=False)

    def __init__(self):
        # Set here, not as column defaults, so ids exist before the first flush.
        self.id = str(uuid.uuid4())
        self.created_at = utc_now()
        self.updated_at = utc_now()
        self.is_seed = False

    def update(self, data):
        for key, value in data.items():
            setattr(self, key, value)
        self.updated_at = utc_now()
