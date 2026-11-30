from app import create_app
from tests.conftest import HOST

WEB_ORIGIN = "https://hbnb-web.vercel.app"


def find_place(client, name):
    return next(place for place in client.get("/places/").json if place["name"] == name)


def test_should_hide_email_in_public_user_list(client, host_id):
    assert "email" not in client.get("/users/").json[0]


def test_should_hide_email_on_a_public_user(client, host_id):
    assert "email" not in client.get(f"/users/{host_id}").json


def test_should_return_email_to_the_user_who_registered(client):
    assert client.post("/users/", json=HOST).json["email"] == HOST["email"]


def test_should_include_host_name_on_places(seeded_client):
    host = find_place(seeded_client, "Canal Loft")["host"]

    assert (host["first_name"], host["last_name"]) == ("Grace", "Hopper")


def test_should_include_city_and_country_on_places(seeded_client):
    place = find_place(seeded_client, "Hill Studio")

    assert (place["city"]["name"], place["country"]["name"]) == ("Ponce", "Puerto Rico")


def test_should_include_amenity_names_on_places(seeded_client):
    amenities = find_place(seeded_client, "Canal Loft")["amenities"]

    assert sorted(amenity["name"] for amenity in amenities) == ["Kitchen", "Wifi"]


def test_should_include_author_name_on_reviews(seeded_client):
    place_id = find_place(seeded_client, "Canal Loft")["id"]

    reviews = seeded_client.get(f"/places/{place_id}/reviews").json

    assert {review["author"]["first_name"] for review in reviews} == {"Ada", "Nia"}


def test_should_allow_configured_origin(monkeypatch):
    monkeypatch.setenv("ALLOWED_ORIGINS", WEB_ORIGIN)
    client = create_app(database_url="sqlite://", seed=False, testing=True).test_client()

    response = client.get("/places/", headers={"Origin": WEB_ORIGIN})

    assert response.headers.get("Access-Control-Allow-Origin") == WEB_ORIGIN


def test_should_not_allow_unknown_origin(monkeypatch):
    monkeypatch.setenv("ALLOWED_ORIGINS", WEB_ORIGIN)
    client = create_app(database_url="sqlite://", seed=False, testing=True).test_client()

    response = client.get("/places/", headers={"Origin": "https://evil.example"})

    assert "Access-Control-Allow-Origin" not in response.headers
