def create_user_and_login(client, email):
    signup = client.post(
        "/api/auth/signup",
        json={
            "email": email,
            "password": "StrongPassword123"
        }
    )
    assert signup.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={
            "email": email,
            "password": "StrongPassword123"
        }
    )
    assert login.status_code == 200

    token = login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_users_have_separate_categories_and_expenses(client):
    user_a = create_user_and_login(client, "usera@example.com")
    user_b = create_user_and_login(client, "userb@example.com")

   
    category_a = client.post(
        "/api/categories/",
        json={"name": "Food"},
        headers=user_a
    )
    assert category_a.status_code == 201
    category_a_id = category_a.json()["id"]

   
    category_b = client.post(
        "/api/categories/",
        json={"name": "Food"},
        headers=user_b
    )
    assert category_b.status_code == 201


    expense_a = client.post(
        "/api/expenses/",
        json={
            "title": "User A Lunch",
            "amount": 500,
            "spent_at": "2026-12-10T13:00:00Z",
            "category_id": category_a_id
        },
        headers=user_a
    )
    assert expense_a.status_code == 201
    categories_b = client.get(
        "/api/categories/",
        headers=user_b
    )
    assert categories_b.status_code == 200
    assert len(categories_b.json()) == 1
    assert categories_b.json()[0]["name"] == "Food"
    assert categories_b.json()[0]["id"] != category_a_id
    expenses_b = client.get(
        "/api/expenses/",
        headers=user_b
    )
    assert expenses_b.status_code == 200
    assert expenses_b.json() == []
    expense_id = expense_a.json()["id"]
    assert client.get(
        f"/api/expenses/{expense_id}",
        headers=user_b
    ).status_code == 404

   
    assert client.delete(
        f"/api/categories/{category_a_id}",
        headers=user_b
    ).status_code == 404


def test_reports_are_separate_for_each_user(client):
    user_a = create_user_and_login(client, "reporta@example.com")
    user_b = create_user_and_login(client, "reportb@example.com")

   
    category = client.post(
        "/api/categories/",
        json={"name": "Food"},
        headers=user_a
    )
    assert category.status_code == 201
    category_id = category.json()["id"]

  
    expense = client.post(
        "/api/expenses/",
        json={
            "title": "User A Expense",
            "amount": 750,
            "spent_at": "2026-12-10T10:00:00Z",
            "category_id": category_id
        },
        headers=user_a
    )
    assert expense.status_code == 201

  
    report_params = {
        "start_date": "2026-12-01T00:00:00Z",
        "end_date": "2026-12-31T23:59:59Z"
    }

    report_a = client.get(
        "/api/reports/summary",
        params=report_params,
        headers=user_a
    )

    report_b = client.get(
        "/api/reports/summary",
        params=report_params,
        headers=user_b
    )

    assert report_a.status_code == 200
    assert report_b.status_code == 200

    
    assert float(report_a.json()["grand_total"]) == 750.0

   
    assert float(report_b.json()["grand_total"]) == 0.0
