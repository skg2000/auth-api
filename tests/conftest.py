import pytest

from app import create_app
from app.extensions import db


@pytest.fixture
def app():
    test_app = create_app({
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "TESTING": True,
        "JWT_SECRET": "test-secret",
        "JWT_EXP_MINUTES": 60,
    })
    yield test_app
    with test_app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def registered_user(client):
    """Registers a user and returns (email, password, token)."""
    email = "jane@example.com"
    password = "correct-password123"
    resp = client.post("/auth/register", json={
        "name": "Jane Doe",
        "email": email,
        "password": password,
    })
    token = resp.get_json()["token"]
    return {"email": email, "password": password, "token": token}
