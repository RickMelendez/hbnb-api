def test_should_return_201_when_creating_a_valid_place(client, place_body):
    response = client.post("/places/", json=place_body)

    assert response.status_code == 201


def test_should_return_400_when_host_does_not_exist(client, place_body):
    response = client.post("/places/", json={**place_body, "host_id": "ghost"})

    assert response.status_code == 400


def test_should_return_400_when_city_does_not_exist(client, place_body):
    response = client.post("/places/", json={**place_body, "city_id": "nowhere"})

    assert response.status_code == 400


def test_should_return_400_when_an_amenity_does_not_exist(client, place_body):
    response = client.post("/places/", json={**place_body, "amenity_ids": ["missing"]})

    assert response.status_code == 400


def test_should_return_400_when_latitude_is_out_of_range(client, place_body):
    response = client.post("/places/", json={**place_body, "latitude": 91})

    assert response.status_code == 400


def test_should_return_400_when_price_is_negative(client, place_body):
    response = client.post("/places/", json={**place_body, "price_per_night": -1})

    assert response.status_code == 400


def test_should_return_400_when_a_number_field_is_a_boolean(client, place_body):
    response = client.post("/places/", json={**place_body, "max_guests": True})

    assert response.status_code == 400


def test_should_update_price_without_resending_other_fields(client, place_id):
    body = client.put(f"/places/{place_id}", json={"price_per_night": 80}).json

    assert body["price_per_night"] == 80


def test_should_delete_reviews_when_their_place_is_deleted(client, place_id, review_id):
    client.delete(f"/places/{place_id}")

    assert client.get(f"/reviews/{review_id}").status_code == 404
