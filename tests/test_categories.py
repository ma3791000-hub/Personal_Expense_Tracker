def test_create_category(client):
    response = client.post(
        "/api/categories/",
        json={"name": "Food"},
        headers={"X-API-Key": "test_api_key"}
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "Food"
    assert data["id"] == 1

def test_delete_category_with_expenses(client):
    category_response = client.post(
        "/api/categories/",
        json={"name": "Food"},
        headers={"X-API-Key": "test_api_key"}
    )

    category_id = category_response.json()["id"]
    expense_response = client.post(
        "/api/expenses/",
        json={
            "title": "Lunch",
            "amount": 500,
            "spent_at": "2026-12-10T13:00:00+05:00",
            "category_id": category_id
        },
        headers={"X-API-Key": "test_api_key"}
    )

    assert expense_response.status_code == 201
    response = client.delete(
        f"/api/categories/{category_id}",
        headers={"X-API-Key": "test_api_key"}
    )

    assert response.status_code == 409
def test_list_categories_is_public_and_duplicate_rejected(client):
    h = {"X-API-Key": "test_api_key"}
    assert client.post("/api/categories/", json={"name": "Food"}, headers=h).status_code == 201
    assert client.post("/api/categories/", json={"name": "food"}, headers=h).status_code == 409
    r = client.get("/api/categories/")
    assert r.status_code == 200 and len(r.json()) == 1


def test_delete_empty_category_and_missing_key(client):
    h = {"X-API-Key": "test_api_key"}
    cid = client.post("/api/categories/", json={"name": "Misc"}, headers=h).json()["id"]
    assert client.delete(f"/api/categories/{cid}").status_code == 401
    assert client.delete(f"/api/categories/{cid}", headers=h).status_code == 204
    assert client.delete(f"/api/categories/{cid}", headers=h).status_code == 404
