from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from Persistence.database import Base


class Country(Base):
    """Read-only reference data loaded from countries.json, keyed by ISO code."""

    __tablename__ = "countries"

    code: Mapped[str] = mapped_column(String(2), primary_key=True)
    name: Mapped[str] = mapped_column(String(100))

    @property
    def id(self):
        return self.code
