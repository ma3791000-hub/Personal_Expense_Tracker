from decimal import Decimal


def test_expense_summary(client, auth_headers):
    category = client.post(
        "/api/categories/",
        json={"name": "Food"},
        headers=auth_headers
    )
    assert category.status_code == 201
    category_id = category.json()["id"]

    for title, amount, spent_at in [
        ("Lunch", 500, "2026-12-10T13:00:00+05:00"),
        ("Dinner", 300, "2026-12-10T18:00:00+05:00"),
    ]:
        response = client.post(
            "/api/expenses/",
            json={
                "title": title,
                "amount": amount,
                "spent_at": spent_at,
                "category_id": category_id
            },
            headers=auth_headers
        )
        assert response.status_code == 201

    response = client.get(
        "/api/reports/summary",
        params={
            "start_date": "2026-12-10T00:00:00+05:00",
            "end_date": "2026-12-10T23:59:59+05:00"
        },
        headers=auth_headers
    )

    assert response.status_code == 200
    data = response.json()

    assert Decimal(data["grand_total"]) == Decimal("800.00")
    assert len(data["categories"]) == 1
    assert data["categories"][0]["category_name"] == "Food"
    assert Decimal(data["categories"][0]["total_spent"]) == Decimal("800.00")


def test_summary_multiple_categories_and_range_exclusion(client, auth_headers):
    food = client.post(
        "/api/categories/",
        json={"name": "Food"},
        headers=auth_headers
    ).json()["id"]

    travel = client.post(
        "/api/categories/",
        json={"name": "Travel"},
        headers=auth_headers
    ).json()["id"]

    rows = [
        ("a", 100, "2026-12-10T10:00:00Z", food),
        ("b", 50.25, "2026-12-11T10:00:00Z", food),
        ("c", 200, "2026-12-12T10:00:00Z", travel),
        ("outside", 999, "2026-11-01T10:00:00Z", travel),
    ]

    for title, amount, spent_at, category_id in rows:
        response = client.post(
            "/api/expenses/",
            json={
                "title": title,
                "amount": amount,
                "spent_at": spent_at,
                "category_id": category_id
            },
            headers=auth_headers
        )
        assert response.status_code == 201

    response = client.get(
        "/api/reports/summary",
        params={
            "start_date": "2026-12-01T00:00:00Z",
            "end_date": "2026-12-31T23:59:59Z"
        },
        headers=auth_headers
    )

    assert response.status_code == 200
    data = response.json()

    assert Decimal(data["grand_total"]) == Decimal("350.25")

    totals = {
        category["category_name"]: Decimal(category["total_spent"])
        for category in data["categories"]
    }

    assert totals == {
        "Food": Decimal("150.25"),
        "Travel": Decimal("200")
    }


def test_summary_date_only_and_invalid_range(client, auth_headers):
    response = client.get(
        "/api/reports/summary",
        params={
            "start_date": "2026-12-01",
            "end_date": "2026-12-31"
        },
        headers=auth_headers
    )
    assert response.status_code == 200

    response = client.get(
        "/api/reports/summary",
        params={
            "start_date": "2026-12-31T00:00:00Z",
            "end_date": "2026-12-01T00:00:00Z"
        },
        headers=auth_headers
    )
    assert response.status_code == 422
