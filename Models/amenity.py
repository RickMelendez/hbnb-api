from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from Persistence.database import Base

from .base_model import BaseModel


class Amenity(BaseModel, Base):
    __tablename__ = "amenities"

    name: Mapped[str] = mapped_column(String(100), unique=True)

    def __init__(self, name):
        super().__init__()
        self.name = name
