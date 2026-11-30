def test_should_return_201_when_a_guest_reviews_a_place(client, place_id, guest_headers):
    body = {"rating": 4, "comment": "Nice."}

    response = client.post(f"/places/{place_id}/reviews", json=body, headers=guest_headers)

    assert response.status_code == 201


def test_should_return_400_when_host_reviews_own_place(client, place_id, host_headers):
    body = {"rating": 5, "comment": "My place is great."}

    response = client.post(f"/places/{place_id}/reviews", json=body, headers=host_headers)

    assert response.status_code == 400


def test_should_return_400_when_rating_is_above_five(client, place_id, guest_headers):
    body = {"rating": 6, "comment": "Too good."}

    response = client.post(f"/places/{place_id}/reviews", json=body, headers=guest_headers)

    assert response.status_code == 400


def test_should_return_404_when_reviewing_unknown_place(client, guest_headers):
    body = {"rating": 3, "comment": "Where am I?"}

    response = client.post("/places/missing/reviews", json=body, headers=guest_headers)

    assert response.status_code == 404


def test_should_list_reviews_for_a_place(client, place_id, review_id):
    body = client.get(f"/places/{place_id}/reviews").json

    assert [review["id"] for review in body] == [review_id]


def test_should_update_review_rating(client, review_id, guest_headers):
    body = client.put(f"/reviews/{review_id}", json={"rating": 2}, headers=guest_headers).json

    assert body["rating"] == 2


def test_should_return_204_when_deleting_a_review(client, review_id, guest_headers):
    response = client.delete(f"/reviews/{review_id}", headers=guest_headers)

    assert response.status_code == 204


def test_should_return_400_when_comment_contains_a_null_character(client, place_id, guest_headers):
    body = {"rating": 4, "comment": "a\u0000b"}

    response = client.post(f"/places/{place_id}/reviews", json=body, headers=guest_headers)

    assert response.status_code == 400
