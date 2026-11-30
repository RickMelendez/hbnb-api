from tests.conftest import HOST


def test_should_return_201_when_creating_a_valid_user(client):
    response = client.post("/users/", json=HOST)

    assert response.status_code == 201


def test_should_never_return_password_fields(client):
    body = client.post("/users/", json=HOST).json

    assert not {"password", "password_hash"} & body.keys()


def test_should_store_email_in_lowercase(client):
    body = client.post("/users/", json={**HOST, "email": "Host@Test.COM"}).json

    assert body["email"] == "host@test.com"


def test_should_return_409_when_email_is_already_registered(client, host_id):
    response = client.post("/users/", json={**HOST, "email": "HOST@test.com"})

    assert response.status_code == 409


def test_should_return_400_when_email_is_invalid(client):
    response = client.post("/users/", json={**HOST, "email": "not-an-email"})

    assert response.status_code == 400


def test_should_return_400_when_password_is_missing(client):
    body = {key: value for key, value in HOST.items() if key != "password"}

    response = client.post("/users/", json=body)

    assert response.status_code == 400


def test_should_return_400_when_body_is_not_json(client):
    response = client.post("/users/", data="hello", content_type="text/plain")

    assert response.status_code == 400


def test_should_return_404_for_unknown_user(client):
    response = client.get("/users/does-not-exist")

    assert response.status_code == 404


def test_should_update_only_the_fields_sent(client, host_id, host_headers):
    body = client.put(f"/users/{host_id}", json={"first_name": "Hanna"}, headers=host_headers).json

    assert (body["first_name"], body["last_name"]) == ("Hanna", HOST["last_name"])


def test_should_return_409_when_updating_to_another_users_email(client, host_id, guest_id, guest_headers):
    response = client.put(f"/users/{guest_id}", json={"email": HOST["email"]}, headers=guest_headers)

    assert response.status_code == 409


def test_should_delete_places_hosted_by_a_deleted_user(client, host_id, place_id, host_headers):
    client.delete(f"/users/{host_id}", headers=host_headers)

    assert client.get(f"/places/{place_id}").status_code == 404


def test_should_list_reviews_written_by_a_user(client, guest_id, review_id):
    body = client.get(f"/users/{guest_id}/reviews").json

    assert [review["id"] for review in body] == [review_id]


def test_should_return_400_when_first_name_is_longer_than_the_column(client):
    response = client.post("/users/", json={**HOST, "first_name": "x" * 101})

    assert response.status_code == 400
