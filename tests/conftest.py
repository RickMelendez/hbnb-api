import pytest

from app import create_app

HOST = {"email": "host@test.com", "first_name": "Hana", "last_name": "Host", "password": "pw-123456"}
GUEST = {"email": "guest@test.com", "first_name": "Gil", "last_name": "Guest", "password": "pw-123456"}


@pytest.fixture
def client():
    return create_app(database_url="sqlite://", seed=False, testing=True).test_client()


@pytest.fixture
def host_id(client):
    return client.post("/users/", json=HOST).json["id"]


@pytest.fixture
def guest_id(client):
    return client.post("/users/", json=GUEST).json["id"]


@pytest.fixture
def city_id(client):
    return client.post("/cities/", json={"name": "San Juan", "country_code": "PR"}).json["id"]


@pytest.fixture
def amenity_id(client):
    return client.post("/amenities/", json={"name": "WiFi"}).json["id"]


@pytest.fixture
def place_body(host_id, city_id, amenity_id):
    return {
        "name": "Test Condo",
        "description": "A place for tests.",
        "address": "1 Test St",
        "city_id": city_id,
        "host_id": host_id,
        "latitude": 18.46,
        "longitude": -66.11,
        "number_of_rooms": 2,
        "number_of_bathrooms": 1,
        "price_per_night": 120.0,
        "max_guests": 4,
        "amenity_ids": [amenity_id],
    }


@pytest.fixture
def place_id(client, place_body):
    return client.post("/places/", json=place_body).json["id"]


@pytest.fixture
def review_id(client, place_id, guest_id):
    body = {"user_id": guest_id, "rating": 5, "comment": "Loved it."}
    return client.post(f"/places/{place_id}/reviews", json=body).json["id"]
