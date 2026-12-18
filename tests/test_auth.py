def test_signup_success(client):
    response = client.post(
        "/api/auth/signup",
        json={
            "email": "ahad@example.com",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 201
    data = response.json()

    assert data["email"] == "ahad@example.com"
    assert "id" in data
    assert "hashed_password" not in data
    assert "password" not in data


def test_signup_duplicate_email(client):
    payload = {
        "email": "ahad@example.com",
        "password": "StrongPassword123"
    }

    first = client.post("/api/auth/signup", json=payload)
    second = client.post("/api/auth/signup", json=payload)

    assert first.status_code == 201
    assert second.status_code == 409


def test_login_success(client):
    client.post(
        "/api/auth/signup",
        json={
            "email": "ahad@example.com",
            "password": "StrongPassword123"
        }
    )

    response = client.post(
        "/api/auth/login",
        json={
            "email": "ahad@example.com",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 200
    data = response.json()

    assert data["token_type"] == "bearer"
    assert "access_token" in data


def test_login_wrong_password(client):
    client.post(
        "/api/auth/signup",
        json={
            "email": "ahad@example.com",
            "password": "StrongPassword123"
        }
    )

    response = client.post(
        "/api/auth/login",
        json={
            "email": "ahad@example.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401


def test_login_unknown_email(client):
    response = client.post(
        "/api/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 401
