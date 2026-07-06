def test_get_profile_with_no_token_fails(client):
    resp = client.get("/profile/me")
    assert resp.status_code == 401


def test_get_profile_with_invalid_token_fails(client):
    resp = client.get("/profile/me", headers={"Authorization": "Bearer not-a-real-token"})
    assert resp.status_code == 401


def test_get_profile_with_valid_token_succeeds(client, registered_user):
    resp = client.get("/profile/me", headers={
        "Authorization": f"Bearer {registered_user['token']}"
    })
    body = resp.get_json()

    assert resp.status_code == 200
    assert body["email"] == registered_user["email"]


def test_update_profile_updates_allowed_fields_only(client, registered_user):
    resp = client.put("/profile/me", headers={
        "Authorization": f"Bearer {registered_user['token']}"
    }, json={
        "name": "Jane Updated",
        "bio": "Backend dev",
        "avatar_url": "https://example.com/avatar.png",
        "user_id": "some-other-user-id",  # should be silently ignored
    })
    body = resp.get_json()

    assert resp.status_code == 200
    assert body["name"] == "Jane Updated"
    assert body["bio"] == "Backend dev"
    assert body["id"] != "some-other-user-id"


def test_update_profile_without_token_fails(client):
    resp = client.put("/profile/me", json={"name": "Nope"})
    assert resp.status_code == 401
