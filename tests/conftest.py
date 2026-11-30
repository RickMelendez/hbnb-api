import pytest

from app import create_app

HOST = {"email": "host@test.com", "first_name": "Hana", "last_name": "Host", "password": "pw-123456"}
GUEST = {"email": "guest@test.com", "first_name": "Gil", "last_name": "Guest", "password": "pw-123456"}


def register(client, user):
    client.post("/users/", json=user)
    return user


def log_in(client, user):
    response = client.post("/auth/login", json={"email": user["email"], "password": user["password"]})
    return {"Authorization": f"Bearer {response.json['access_token']}"}


@pytest.fixture
def client():
    return create_app(database_url="sqlite://", seed=False, testing=True).test_client()


@pytest.fixture
def seeded_client():
    return create_app(database_url="sqlite://", seed=True, testing=True).test_client()


@pytest.fixture
def host_id(client):
    return client.post("/users/", json=HOST).json["id"]


@pytest.fixture
def guest_id(client):
    return client.post("/users/", json=GUEST).json["id"]


@pytest.fixture
def host_headers(client, host_id):
    return log_in(client, HOST)


@pytest.fixture
def guest_headers(client, guest_id):
    return log_in(client, GUEST)


@pytest.fixture
def city_id(client, host_headers):
    body = {"name": "San Juan", "country_code": "PR"}
    return client.post("/cities/", json=body, headers=host_headers).json["id"]


@pytest.fixture
def amenity_id(client, host_headers):
    return client.post("/amenities/", json={"name": "WiFi"}, headers=host_headers).json["id"]


@pytest.fixture
def place_body(city_id, amenity_id):
    return {
        "name": "Test Condo",
        "description": "A place for tests.",
        "address": "1 Test St",
        "city_id": city_id,
        "latitude": 18.46,
        "longitude": -66.11,
        "number_of_rooms": 2,
        "number_of_bathrooms": 1,
        "price_per_night": 120.0,
        "max_guests": 4,
        "amenity_ids": [amenity_id],
    }


@pytest.fixture
def place_id(client, place_body, host_headers):
    return client.post("/places/", json=place_body, headers=host_headers).json["id"]


@pytest.fixture
def review_id(client, place_id, guest_headers):
    body = {"rating": 5, "comment": "Loved it."}
    return client.post(f"/places/{place_id}/reviews", json=body, headers=guest_headers).json["id"]
