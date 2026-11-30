"""Sample listings from the HBnB designs, so the demo has data on first visit."""
import secrets

from Models import Amenity, City, Place, Review, User


def seed_demo_data(data_manager):
    grace = _demo_user("grace.hopper@hbnb.test", "Grace", "Hopper")
    ada = _demo_user("ada.lovelace@hbnb.test", "Ada", "Lovelace")
    nia = _demo_user("nia.reyes@hbnb.test", "Nia", "Reyes")
    kitchen, wifi = Amenity("Kitchen"), Amenity("Wifi")
    san_juan, ponce = City("San Juan", "PR"), City("Ponce", "PR")

    canal_loft = Place(
        name="Canal Loft",
        description="A bright loft near the old canal. Two rooms, a small kitchen, and a desk.",
        address="8 Calle Luna",
        city_id=san_juan.id, host_id=grace.id,
        latitude=18.4655, longitude=-66.1057,
        number_of_rooms=2, number_of_bathrooms=1,
        price_per_night=120.0, max_guests=3,
        amenities=[kitchen, wifi],
    )
    hill_studio = Place(
        name="Hill Studio",
        description="One-room studio on a steep street. Good light in the morning.",
        address="41 Calle Cuesta",
        city_id=ponce.id, host_id=grace.id,
        latitude=18.0111, longitude=-66.6141,
        number_of_rooms=1, number_of_bathrooms=1,
        price_per_night=85.0, max_guests=2,
        amenities=[wifi],
    )
    reviews = [
        Review(canal_loft.id, ada.id, 5, "Quiet and easy to find."),
        Review(canal_loft.id, nia.id, 4, "The light in the kitchen was excellent."),
    ]

    entities = (grace, ada, nia, kitchen, wifi, san_juan, ponce, canal_loft, hill_studio, *reviews)
    for entity in entities:
        entity.is_seed = True
    # One transaction: a crash mid-seed leaves no half-seeded rows behind.
    data_manager.save_all(entities)


def _demo_user(email, first_name, last_name):
    # Nobody logs in as a sample user, so the password is random and thrown away.
    return User(email, first_name, last_name, secrets.token_urlsafe(16))
