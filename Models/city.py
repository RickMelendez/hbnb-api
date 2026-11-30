from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base_model import Base, BaseModel
from .limits import NAME_LENGTH


class City(BaseModel, Base):
    __tablename__ = "cities"
    __table_args__ = (UniqueConstraint("country_code", "name"),)

    name: Mapped[str] = mapped_column(String(NAME_LENGTH))
    country_code: Mapped[str] = mapped_column(ForeignKey("countries.code"))

    country: Mapped["Country"] = relationship()

    def __init__(self, name, country_code):
        super().__init__()
        self.name = name
        self.country_code = country_code
