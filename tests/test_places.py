def test_should_return_201_when_creating_a_valid_place(client, place_body, host_headers):
    response = client.post("/places/", json=place_body, headers=host_headers)

    assert response.status_code == 201


def test_should_return_400_when_city_does_not_exist(client, place_body, host_headers):
    response = client.post("/places/", json={**place_body, "city_id": "nowhere"}, headers=host_headers)

    assert response.status_code == 400


def test_should_return_400_when_an_amenity_does_not_exist(client, place_body, host_headers):
    response = client.post("/places/", json={**place_body, "amenity_ids": ["missing"]}, headers=host_headers)

    assert response.status_code == 400


def test_should_return_400_when_latitude_is_out_of_range(client, place_body, host_headers):
    response = client.post("/places/", json={**place_body, "latitude": 91}, headers=host_headers)

    assert response.status_code == 400


def test_should_return_400_when_price_is_negative(client, place_body, host_headers):
    response = client.post("/places/", json={**place_body, "price_per_night": -1}, headers=host_headers)

    assert response.status_code == 400


def test_should_return_400_when_a_number_field_is_a_boolean(client, place_body, host_headers):
    response = client.post("/places/", json={**place_body, "max_guests": True}, headers=host_headers)

    assert response.status_code == 400


def test_should_update_price_without_resending_other_fields(client, place_id, host_headers):
    body = client.put(f"/places/{place_id}", json={"price_per_night": 80}, headers=host_headers).json

    assert body["price_per_night"] == 80


def test_should_delete_reviews_when_their_place_is_deleted(client, place_id, review_id, host_headers):
    client.delete(f"/places/{place_id}", headers=host_headers)

    assert client.get(f"/reviews/{review_id}").status_code == 404


def test_should_return_400_when_a_name_is_longer_than_the_column(client, place_body, host_headers):
    response = client.post("/places/", json={**place_body, "name": "x" * 201}, headers=host_headers)

    assert response.status_code == 400


def test_should_return_400_when_room_count_is_absurd(client, place_body, host_headers):
    response = client.post("/places/", json={**place_body, "number_of_rooms": 10_000_000_000}, headers=host_headers)

    assert response.status_code == 400


def test_should_return_400_when_price_is_infinite(client, place_body, host_headers):
    body = '{"price_per_night": Infinity}'

    response = client.put(f"/places/{client.post('/places/', json=place_body, headers=host_headers).json['id']}",
                          data=body, content_type="application/json", headers=host_headers)

    assert response.status_code == 400
