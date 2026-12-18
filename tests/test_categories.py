def test_create_category(client, auth_headers):
    response = client.post(
        "/api/categories/",
        json={"name": "Food"},
        headers=auth_headers
    )

    assert response.status_code == 201

    data = response.json()
    assert data["name"] == "Food"
    assert data["id"] == 1


def test_delete_category_with_expenses(client, auth_headers):
    category_response = client.post(
        "/api/categories/",
        json={"name": "Food"},
        headers=auth_headers
    )

    assert category_response.status_code == 201
    category_id = category_response.json()["id"]

    expense_response = client.post(
        "/api/expenses/",
        json={
            "title": "Lunch",
            "amount": 500,
            "spent_at": "2026-12-10T13:00:00+05:00",
            "category_id": category_id
        },
        headers=auth_headers
    )

    assert expense_response.status_code == 201

    response = client.delete(
        f"/api/categories/{category_id}",
        headers=auth_headers
    )

    assert response.status_code == 409


def test_list_categories_and_duplicate_rejected(client, auth_headers):
    assert client.post(
        "/api/categories/",
        json={"name": "Food"},
        headers=auth_headers
    ).status_code == 201

    assert client.post(
        "/api/categories/",
        json={"name": "food"},
        headers=auth_headers
    ).status_code == 409

    response = client.get(
        "/api/categories/",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_delete_empty_category_and_missing_token(client, auth_headers):
    category_response = client.post(
        "/api/categories/",
        json={"name": "Misc"},
        headers=auth_headers
    )

    category_id = category_response.json()["id"]

    assert client.delete(
        f"/api/categories/{category_id}"
    ).status_code == 401

    assert client.delete(
        f"/api/categories/{category_id}",
        headers=auth_headers
    ).status_code == 204

    assert client.delete(
        f"/api/categories/{category_id}",
        headers=auth_headers
    ).status_code == 404
