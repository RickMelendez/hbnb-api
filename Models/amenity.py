from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from .base_model import Base, BaseModel
from .limits import NAME_LENGTH


class Amenity(BaseModel, Base):
    __tablename__ = "amenities"

    name: Mapped[str] = mapped_column(String(NAME_LENGTH), unique=True)

    def __init__(self, name):
        super().__init__()
        self.name = name
