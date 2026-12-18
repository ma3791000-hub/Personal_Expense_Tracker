def test_create_expense(client, auth_headers):
    category_response = client.post(
        "/api/categories/",
        json={"name": "Food"},
        headers=auth_headers
    )
    assert category_response.status_code == 201

    category_id = category_response.json()["id"]
    response = client.post(
        "/api/expenses/",
        json={
            "title": "Lunch",
            "amount": 500,
            "spent_at": "2026-12-10T13:00:00+05:00",
            "category_id": category_id
        },
        headers=auth_headers
    )

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Lunch"
    assert float(data["amount"]) == 500.00
    assert data["category_id"] == category_id


def test_reject_zero_amount(client, auth_headers):
    category_response = client.post(
        "/api/categories/",
        json={"name": "Food"},
        headers=auth_headers
    )
    category_id = category_response.json()["id"]

    response = client.post(
        "/api/expenses/",
        json={
            "title": "Lunch",
            "amount": 0,
            "spent_at": "2026-12-10T13:00:00+05:00",
            "category_id": category_id
        },
        headers=auth_headers
    )
    assert response.status_code == 422


def test_reject_negative_amount(client, auth_headers):
    category_response = client.post(
        "/api/categories/",
        json={"name": "Food"},
        headers=auth_headers
    )
    category_id = category_response.json()["id"]

    response = client.post(
        "/api/expenses/",
        json={
            "title": "Lunch",
            "amount": -100,
            "spent_at": "2026-12-10T13:00:00+05:00",
            "category_id": category_id
        },
        headers=auth_headers
    )
    assert response.status_code == 422


def test_create_expense_without_token(client, auth_headers):
    category_response = client.post(
        "/api/categories/",
        json={"name": "Food"},
        headers=auth_headers
    )
    category_id = category_response.json()["id"]

    response = client.post(
        "/api/expenses/",
        json={
            "title": "Lunch",
            "amount": 500,
            "spent_at": "2026-12-10T13:00:00+05:00",
            "category_id": category_id
        }
    )
    assert response.status_code == 401


def test_filter_expenses_by_date(client, auth_headers):
    category_response = client.post(
        "/api/categories/",
        json={"name": "Food"},
        headers=auth_headers
    )
    category_id = category_response.json()["id"]

    expenses = [
        {
            "title": "Old Lunch",
            "amount": 100,
            "spent_at": "2026-12-01T12:00:00+05:00",
            "category_id": category_id
        },
        {
            "title": "New Lunch",
            "amount": 200,
            "spent_at": "2026-12-10T12:00:00+05:00",
            "category_id": category_id
        }
    ]

    for expense in expenses:
        response = client.post(
            "/api/expenses/",
            json=expense,
            headers=auth_headers
        )
        assert response.status_code == 201

    response = client.get(
        "/api/expenses/",
        params={
            "start": "2026-12-05T00:00:00+05:00",
            "end": "2026-12-31T23:59:59+05:00"
        },
        headers=auth_headers
    )

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "New Lunch"


def test_expense_datetime_is_timezone_aware(client, auth_headers):
    category_response = client.post(
        "/api/categories/",
        json={"name": "Food"},
        headers=auth_headers
    )
    category_id = category_response.json()["id"]

    response = client.post(
        "/api/expenses/",
        json={
            "title": "Lunch",
            "amount": 500,
            "spent_at": "2026-12-10T13:00:00+05:00",
            "category_id": category_id
        },
        headers=auth_headers
    )

    assert response.status_code == 201
    spent_at = response.json()["spent_at"]
    assert spent_at.endswith("Z") or spent_at.endswith("+00:00")


def _cat(client, auth_headers, name="Food"):
    response = client.post(
        "/api/categories/",
        json={"name": name},
        headers=auth_headers
    )
    assert response.status_code == 201
    return response.json()["id"]


def _exp(client, auth_headers, cid, title, amount, spent_at):
    response = client.post(
        "/api/expenses/",
        json={
            "title": title,
            "amount": amount,
            "spent_at": spent_at,
            "category_id": cid
        },
        headers=auth_headers
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_filter_by_category_and_pagination(client, auth_headers):
    food = _cat(client, auth_headers, "Food")
    travel = _cat(client, auth_headers, "Travel")

    for i in range(3):
        _exp(
            client, auth_headers, food,
            f"meal{i}", 10, f"2026-12-0{i+1}T10:00:00Z"
        )

    _exp(client, auth_headers, travel, "bus", 5, "2026-12-05T10:00:00Z")

    response = client.get(
        "/api/expenses/",
        params={"category_id": food},
        headers=auth_headers
    )
    assert response.status_code == 200
    assert len(response.json()) == 3

    response = client.get(
        "/api/expenses/",
        params={"category_id": food, "limit": 2},
        headers=auth_headers
    )
    assert len(response.json()) == 2

    response = client.get(
        "/api/expenses/",
        params={"category_id": food, "limit": 2, "skip": 2},
        headers=auth_headers
    )
    assert len(response.json()) == 1


def test_date_filter_without_timezone_does_not_crash(client, auth_headers):
    category_id = _cat(client, auth_headers)
    _exp(client, auth_headers, category_id, "x", 10, "2026-12-10T10:00:00Z")

    response = client.get(
        "/api/expenses/",
        params={"start": "2026-12-01"},
        headers=auth_headers
    )
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_start_after_end_returns_422(client, auth_headers):
    response = client.get(
        "/api/expenses/",
        params={
            "start": "2026-12-31T00:00:00Z",
            "end": "2026-12-01T00:00:00Z"
        },
        headers=auth_headers
    )
    assert response.status_code == 422


def test_get_update_delete_expense(client, auth_headers):
    category_id = _cat(client, auth_headers)
    expense_id = _exp(
        client, auth_headers, category_id,
        "Lunch", 100, "2026-12-10T10:00:00Z"
    )

    assert client.get(
        f"/api/expenses/{expense_id}",
        headers=auth_headers
    ).status_code == 200

    response = client.patch(
        f"/api/expenses/{expense_id}",
        json={"amount": 150.5},
        headers=auth_headers
    )
    assert response.status_code == 200
    assert float(response.json()["amount"]) == 150.5

    assert client.patch(
        f"/api/expenses/{expense_id}",
        json={"amount": 0},
        headers=auth_headers
    ).status_code == 422

    assert client.patch(
        f"/api/expenses/{expense_id}",
        json={"title": "x"}
    ).status_code == 401

    assert client.delete(
        f"/api/expenses/{expense_id}",
        headers=auth_headers
    ).status_code == 204

    assert client.get(
        f"/api/expenses/{expense_id}",
        headers=auth_headers
    ).status_code == 404


def test_expense_with_unknown_category(client, auth_headers):
    response = client.post(
        "/api/expenses/",
        json={
            "title": "x",
            "amount": 5,
            "spent_at": "2026-12-10T10:00:00Z",
            "category_id": 999
        },
        headers=auth_headers
    )
    assert response.status_code == 404
