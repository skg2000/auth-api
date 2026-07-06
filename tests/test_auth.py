def test_register_success_returns_token(client):
    resp = client.post("/auth/register", json={
        "name": "Jane Doe",
        "email": "jane@example.com",
        "password": "correct-password123",
    })
    body = resp.get_json()

    assert resp.status_code == 201
    assert "token" in body and body["token"]
    assert body["user"]["email"] == "jane@example.com"
    assert "password" not in body["user"]
    assert "password_hash" not in body["user"]


def test_duplicate_email_registration_fails(client, registered_user):
    resp = client.post("/auth/register", json={
        "name": "Another Jane",
        "email": registered_user["email"],
        "password": "another-password123",
    })

    assert resp.status_code == 409


def test_login_success(client, registered_user):
    resp = client.post("/auth/login", json={
        "email": registered_user["email"],
        "password": registered_user["password"],
    })
    body = resp.get_json()

    assert resp.status_code == 200
    assert "token" in body and body["token"]


def test_login_wrong_password_fails_with_generic_message(client, registered_user):
    resp = client.post("/auth/login", json={
        "email": registered_user["email"],
        "password": "totally-wrong-password",
    })
    body = resp.get_json()

    assert resp.status_code == 401
    assert body["error"] == "Invalid email or password"


def test_login_unknown_email_fails_with_same_generic_message(client):
    resp = client.post("/auth/login", json={
        "email": "nobody@example.com",
        "password": "whatever123",
    })
    body = resp.get_json()

    assert resp.status_code == 401
    assert body["error"] == "Invalid email or password"


def test_login_rate_limited_after_repeated_failures(client, registered_user):
    for _ in range(5):
        client.post("/auth/login", json={
            "email": registered_user["email"],
            "password": "wrong-password",
        })

    resp = client.post("/auth/login", json={
        "email": registered_user["email"],
        "password": registered_user["password"],  # even correct password is blocked now
    })

    assert resp.status_code == 429
