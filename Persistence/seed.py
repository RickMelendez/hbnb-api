"""Sample listings so the public Swagger page has data to explore on first visit."""
import secrets

from Models.amenity import Amenity
from Models.city import City
from Models.place import Place
from Models.review import Review
from Models.user import User


def seed_demo_data(data_manager):
    host = User("host@example.com", "Demo", "Host", secrets.token_urlsafe(16))
    guest = User("guest@example.com", "Demo", "Guest", secrets.token_urlsafe(16))
    wifi, pool, air = Amenity("WiFi"), Amenity("Pool"), Amenity("Air conditioning")
    san_juan = City("San Juan", "PR")
    rincon = City("Rincon", "PR")

    condo = Place(
        name="Old San Juan Condo",
        description="Two blocks from El Morro, with a rooftop terrace.",
        address="101 Calle del Cristo",
        city_id=san_juan.id, host_id=host.id,
        latitude=18.4655, longitude=-66.1166,
        number_of_rooms=2, number_of_bathrooms=1,
        price_per_night=145.0, max_guests=4,
        amenity_ids=[wifi.id, air.id],
    )
    surf_house = Place(
        name="Rincon Surf House",
        description="Walk to the beach. Board rack and outdoor shower.",
        address="22 Carretera 413",
        city_id=rincon.id, host_id=host.id,
        latitude=18.3402, longitude=-67.2499,
        number_of_rooms=3, number_of_bathrooms=2,
        price_per_night=210.0, max_guests=6,
        amenity_ids=[wifi.id, pool.id],
    )
    review = Review(condo.id, guest.id, 5, "Great location and a spotless place.")

    for entity in (host, guest, wifi, pool, air, san_juan, rincon,
                   condo, surf_house, review):
        data_manager.save(entity)
