from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from .base_model import Base
from .limits import COUNTRY_CODE_LENGTH, NAME_LENGTH


class Country(Base):
    """Read-only reference data loaded from countries.json, keyed by ISO code."""

    __tablename__ = "countries"

    code: Mapped[str] = mapped_column(String(COUNTRY_CODE_LENGTH), primary_key=True)
    name: Mapped[str] = mapped_column(String(NAME_LENGTH))

    @property
    def id(self):
        return self.code
