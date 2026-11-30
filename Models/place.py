from sqlalchemy import Column, Float, ForeignKey, Integer, String, Table, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base_model import Base, BaseModel
from .limits import ADDRESS_LENGTH, TITLE_LENGTH

place_amenities = Table(
    "place_amenities",
    Base.metadata,
    Column("place_id", ForeignKey("places.id", ondelete="CASCADE"), primary_key=True),
    Column("amenity_id", ForeignKey("amenities.id", ondelete="CASCADE"), primary_key=True),
)


class Place(BaseModel, Base):
    __tablename__ = "places"

    name: Mapped[str] = mapped_column(String(TITLE_LENGTH))
    description: Mapped[str] = mapped_column(Text)
    address: Mapped[str] = mapped_column(String(ADDRESS_LENGTH))
    city_id: Mapped[str] = mapped_column(ForeignKey("cities.id"))
    host_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    number_of_rooms: Mapped[int] = mapped_column(Integer)
    number_of_bathrooms: Mapped[int] = mapped_column(Integer)
    price_per_night: Mapped[float] = mapped_column(Float)
    max_guests: Mapped[int] = mapped_column(Integer)

    host: Mapped["User"] = relationship(back_populates="places")
    city: Mapped["City"] = relationship()
    amenities: Mapped[list["Amenity"]] = relationship(secondary=place_amenities)
    reviews: Mapped[list["Review"]] = relationship(
        back_populates="place", cascade="all, delete-orphan")

    def __init__(self, name, description, address, city_id, host_id, latitude,
                 longitude, number_of_rooms, number_of_bathrooms, price_per_night,
                 max_guests, amenities=None):
        super().__init__()
        self.name = name
        self.description = description
        self.address = address
        self.city_id = city_id
        self.host_id = host_id
        self.latitude = latitude
        self.longitude = longitude
        self.number_of_rooms = number_of_rooms
        self.number_of_bathrooms = number_of_bathrooms
        self.price_per_night = price_per_night
        self.max_guests = max_guests
        self.amenities = amenities or []

    @property
    def amenity_ids(self):
        return [amenity.id for amenity in self.amenities]
