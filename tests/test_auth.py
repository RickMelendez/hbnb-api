import pytest

from app import create_app
from tests.conftest import GUEST, HOST, log_in, register


def test_should_return_token_for_valid_credentials(client, host_id):
    response = client.post("/auth/login", json={"email": HOST["email"], "password": HOST["password"]})

    assert "access_token" in response.json


def test_should_return_401_for_wrong_password(client, host_id):
    response = client.post("/auth/login", json={"email": HOST["email"], "password": "nope"})

    assert response.status_code == 401


def test_should_return_401_for_unknown_email(client):
    response = client.post("/auth/login", json={"email": "nobody@test.com", "password": "pw-123456"})

    assert response.status_code == 401


def test_should_log_in_with_differently_cased_email(client, host_id):
    response = client.post("/auth/login", json={"email": HOST["email"].upper(), "password": HOST["password"]})

    assert response.status_code == 200


def test_should_return_401_json_without_token(client):
    response = client.post("/amenities/", json={"name": "Sauna"})

    assert (response.status_code, "message" in response.json) == (401, True)


def test_should_return_401_json_with_garbage_token(client):
    response = client.post("/amenities/", json={"name": "Sauna"}, headers={"Authorization": "Bearer nope"})

    assert (response.status_code, "message" in response.json) == (401, True)


def test_should_return_own_email_from_me(client, host_headers):
    response = client.get("/auth/me", headers=host_headers)

    assert response.json["email"] == HOST["email"]


def test_should_set_review_author_from_token(client, place_id, guest_headers, guest_id):
    body = {"rating": 5, "comment": "Nice."}

    response = client.post(f"/places/{place_id}/reviews", json=body, headers=guest_headers)

    assert response.json["user_id"] == guest_id


def test_should_set_place_host_from_token(client, place_body, host_headers, host_id):
    response = client.post("/places/", json=place_body, headers=host_headers)

    assert response.json["host_id"] == host_id


def test_should_return_403_when_editing_someone_elses_place(client, place_id, guest_headers):
    response = client.put(f"/places/{place_id}", json={"price_per_night": 1}, headers=guest_headers)

    assert response.status_code == 403


def test_should_return_403_when_deleting_someone_elses_review(client, review_id, host_headers):
    response = client.delete(f"/reviews/{review_id}", headers=host_headers)

    assert response.status_code == 403


def test_should_return_403_when_deleting_another_user(client, host_id, guest_headers):
    response = client.delete(f"/users/{host_id}", headers=guest_headers)

    assert response.status_code == 403


def test_should_return_403_when_editing_seed_data(seeded_client):
    headers = log_in(seeded_client, register(seeded_client, GUEST))
    place_id = seeded_client.get("/places/").json[0]["id"]

    response = seeded_client.put(f"/places/{place_id}", json={"price_per_night": 1}, headers=headers)

    assert response.status_code == 403


def test_should_refuse_to_start_without_jwt_signing_key(monkeypatch):
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)

    with pytest.raises(RuntimeError):
        create_app(database_url="sqlite://", seed=False, testing=False)


def test_should_refuse_a_jwt_signing_key_shorter_than_32_characters(monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", "x" * 31)

    with pytest.raises(RuntimeError):
        create_app(database_url="sqlite://", seed=False, testing=False)
