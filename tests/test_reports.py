from datetime import datetime, timedelta, timezone
from decimal import Decimal
def test_expense_summary(client):
    headers = {"X-API-Key": "test_api_key"}

    category = client.post(
        "/api/categories/",
        json={"name": "Food"},
        headers=headers
    )
    category_id = category.json()["id"]

    client.post(
        "/api/expenses/",
        json={
            "title": "Lunch",
            "amount": 500,
            "spent_at": "2026-12-10T13:00:00+05:00",
            "category_id": category_id
        },
        headers=headers
    )

    client.post(
        "/api/expenses/",
        json={
            "title": "Dinner",
            "amount": 300,
            "spent_at": "2026-12-10T18:00:00+05:00",
            "category_id": category_id
        },
        headers=headers
    )

    response = client.get(
        "/api/reports/summary",
        params={
            "start_date": "2026-12-10T00:00:00+05:00",
            "end_date": "2026-12-10T23:59:59+05:00"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert Decimal(data["grand_total"]) == Decimal("800.00")
    assert len(data["categories"]) == 1
    assert data["categories"][0]["category_name"] == "Food"
    assert Decimal(data["categories"][0]["total_spent"]) == Decimal("800.00")


def test_summary_multiple_categories_and_range_exclusion(client):
    h = {"X-API-Key": "test_api_key"}
    food = client.post("/api/categories/", json={"name": "Food"}, headers=h).json()["id"]
    travel = client.post("/api/categories/", json={"name": "Travel"}, headers=h).json()["id"]
    rows = [
        ("a", 100, "2026-12-10T10:00:00Z", food),
        ("b", 50.25, "2026-12-11T10:00:00Z", food),
        ("c", 200, "2026-12-12T10:00:00Z", travel),
        ("outside", 999, "2026-11-01T10:00:00Z", travel),
    ]
    for t, a, s, c in rows:
        r = client.post(
            "/api/expenses/",
            json={"title": t, "amount": a, "spent_at": s, "category_id": c},
            headers=h,
        )
        assert r.status_code == 201

    r = client.get(
        "/api/reports/summary",
        params={"start_date": "2026-12-01T00:00:00Z", "end_date": "2026-12-31T23:59:59Z"},
    )
    data = r.json()
    assert Decimal(data["grand_total"]) == Decimal("350.25")
    totals = {c["category_name"]: Decimal(c["total_spent"]) for c in data["categories"]}
    assert totals == {"Food": Decimal("150.25"), "Travel": Decimal("200")}


def test_summary_date_only_and_invalid_range(client):
    r = client.get("/api/reports/summary", params={"start_date": "2026-12-01", "end_date": "2026-12-31"})
    assert r.status_code == 200
    r = client.get(
        "/api/reports/summary",
        params={"start_date": "2026-12-31T00:00:00Z", "end_date": "2026-12-01T00:00:00Z"},
    )
    assert r.status_code == 422
