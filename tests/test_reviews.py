def test_should_return_201_when_a_guest_reviews_a_place(client, place_id, guest_id):
    body = {"user_id": guest_id, "rating": 4, "comment": "Nice."}

    response = client.post(f"/places/{place_id}/reviews", json=body)

    assert response.status_code == 201


def test_should_return_400_when_host_reviews_own_place(client, place_id, host_id):
    body = {"user_id": host_id, "rating": 5, "comment": "My place is great."}

    response = client.post(f"/places/{place_id}/reviews", json=body)

    assert response.status_code == 400


def test_should_return_400_when_rating_is_above_five(client, place_id, guest_id):
    body = {"user_id": guest_id, "rating": 6, "comment": "Too good."}

    response = client.post(f"/places/{place_id}/reviews", json=body)

    assert response.status_code == 400


def test_should_return_404_when_reviewing_unknown_place(client, guest_id):
    body = {"user_id": guest_id, "rating": 3, "comment": "Where am I?"}

    response = client.post("/places/missing/reviews", json=body)

    assert response.status_code == 404


def test_should_list_reviews_for_a_place(client, place_id, review_id):
    body = client.get(f"/places/{place_id}/reviews").json

    assert [review["id"] for review in body] == [review_id]


def test_should_update_review_rating(client, review_id):
    body = client.put(f"/reviews/{review_id}", json={"rating": 2}).json

    assert body["rating"] == 2


def test_should_return_204_when_deleting_a_review(client, review_id):
    response = client.delete(f"/reviews/{review_id}")

    assert response.status_code == 204
