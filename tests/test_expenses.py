def test_create_expense(client):
    category_response = client.post(
        "/api/categories/",
        json={"name": "Food"},
        headers={"X-API-Key": "test_api_key"}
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
        headers={"X-API-Key": "test_api_key"}
    )

    assert response.status_code == 201

    data = response.json()

    assert data["title"] == "Lunch"
    assert float(data["amount"]) == 500.00
    assert data["category_id"] == category_id

def test_reject_zero_amount(client):
    category_response = client.post(
        "/api/categories/",
        json={"name": "Food"},
        headers={"X-API-Key": "test_api_key"}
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
        headers={"X-API-Key": "test_api_key"}
    )

    assert response.status_code == 422


def test_reject_negative_amount(client):
    category_response = client.post(
        "/api/categories/",
        json={"name": "Food"},
        headers={"X-API-Key": "test_api_key"}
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
        headers={"X-API-Key": "test_api_key"}
    )

    assert response.status_code == 422

def test_create_expense_without_api_key(client):
    category_response = client.post(
        "/api/categories/",
        json={"name": "Food"},
        headers={"X-API-Key": "test_api_key"}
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

def test_filter_expenses_by_date(client):
    headers = {"X-API-Key": "test_api_key"}
    category_response = client.post(
        "/api/categories/",
        json={"name": "Food"},
        headers=headers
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
            headers=headers
        )
        assert response.status_code == 201
    response = client.get(
        "/api/expenses/",
        params={
            "start": "2026-12-05T00:00:00+05:00",
            "end": "2026-12-31T23:59:59+05:00"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["title"] == "New Lunch"
def test_expense_datetime_is_timezone_aware(client):
    category_response = client.post(
        "/api/categories/",
        json={"name": "Food"},
        headers={"X-API-Key": "test_api_key"}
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
        headers={"X-API-Key": "test_api_key"}
    )

    assert response.status_code == 201

    spent_at = response.json()["spent_at"]

    assert spent_at.endswith("Z") or spent_at.endswith("+00:00")
H = {"X-API-Key": "test_api_key"}


def _cat(client, name="Food"):
    return client.post("/api/categories/", json={"name": name}, headers=H).json()["id"]


def _exp(client, cid, title, amount, spent_at):
    r = client.post(
        "/api/expenses/",
        json={"title": title, "amount": amount, "spent_at": spent_at, "category_id": cid},
        headers=H,
    )
    assert r.status_code == 201
    return r.json()["id"]


def test_filter_by_category_and_pagination(client):
    food, travel = _cat(client, "Food"), _cat(client, "Travel")
    for i in range(3):
        _exp(client, food, f"meal{i}", 10, f"2026-12-0{i+1}T10:00:00Z")
    _exp(client, travel, "bus", 5, "2026-12-05T10:00:00Z")

    r = client.get("/api/expenses/", params={"category_id": food})
    assert len(r.json()) == 3
    r = client.get("/api/expenses/", params={"category_id": food, "limit": 2})
    assert len(r.json()) == 2
    r = client.get("/api/expenses/", params={"category_id": food, "limit": 2, "skip": 2})
    assert len(r.json()) == 1


def test_date_filter_without_timezone_does_not_crash(client):
    cid = _cat(client)
    _exp(client, cid, "x", 10, "2026-12-10T10:00:00Z")
    r = client.get("/api/expenses/", params={"start": "2026-12-01"})
    assert r.status_code == 200 and len(r.json()) == 1


def test_start_after_end_returns_422(client):
    r = client.get(
        "/api/expenses/",
        params={"start": "2026-12-31T00:00:00Z", "end": "2026-12-01T00:00:00Z"},
    )
    assert r.status_code == 422


def test_get_update_delete_expense(client):
    cid = _cat(client)
    eid = _exp(client, cid, "Lunch", 100, "2026-12-10T10:00:00Z")
    assert client.get(f"/api/expenses/{eid}").status_code == 200

    r = client.patch(f"/api/expenses/{eid}", json={"amount": 150.5}, headers=H)
    assert r.status_code == 200 and float(r.json()["amount"]) == 150.5
    assert client.patch(f"/api/expenses/{eid}", json={"amount": 0}, headers=H).status_code == 422
    assert client.patch(f"/api/expenses/{eid}", json={"title": "x"}).status_code == 401

    assert client.delete(f"/api/expenses/{eid}", headers=H).status_code == 204
    assert client.get(f"/api/expenses/{eid}").status_code == 404


def test_expense_with_unknown_category(client):
    r = client.post(
        "/api/expenses/",
        json={"title": "x", "amount": 5, "spent_at": "2026-12-10T10:00:00Z", "category_id": 999},
        headers=H,
    )
    assert r.status_code == 404
