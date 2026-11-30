from Persistence import manager


def test_should_list_countries_from_countries_json(client):
    codes = {country["code"] for country in client.get("/countries/").json}

    assert {"US", "PR"} <= codes


def test_should_find_country_by_lowercase_code(client):
    body = client.get("/countries/pr").json

    assert body["name"] == "Puerto Rico"


def test_should_return_404_for_unknown_country(client):
    response = client.get("/countries/ZZ")

    assert response.status_code == 404


def test_should_list_cities_of_a_country(client, city_id):
    body = client.get("/countries/PR/cities").json

    assert [city["id"] for city in body] == [city_id]


def test_should_return_400_when_city_country_does_not_exist(client, host_headers):
    response = client.post("/cities/", json={"name": "Atlantis", "country_code": "ZZ"}, headers=host_headers)

    assert response.status_code == 400


def test_should_return_409_for_duplicate_city_in_same_country(client, city_id, host_headers):
    response = client.post("/cities/", json={"name": "san juan", "country_code": "pr"}, headers=host_headers)

    assert response.status_code == 409


def test_should_return_409_when_deleting_a_city_that_has_places(client, city_id, place_id, host_headers):
    response = client.delete(f"/cities/{city_id}", headers=host_headers)

    assert response.status_code == 409


def test_should_return_409_for_duplicate_amenity_name(client, amenity_id, host_headers):
    response = client.post("/amenities/", json={"name": "wifi"}, headers=host_headers)

    assert response.status_code == 409


def test_should_remove_deleted_amenity_from_places(client, amenity_id, place_id, host_headers):
    client.delete(f"/amenities/{amenity_id}", headers=host_headers)

    assert client.get(f"/places/{place_id}").json["amenity_ids"] == []


def test_should_serve_swagger_ui_at_root(client):
    response = client.get("/")

    assert b"swagger" in response.data.lower()


def test_should_return_503_when_demo_storage_is_full(client, host_headers, monkeypatch):
    monkeypatch.setattr(manager, "MAX_ENTITIES_PER_TYPE", 0)

    response = client.post("/amenities/", json={"name": "Sauna"}, headers=host_headers)

    assert response.status_code == 503
