import pytest

from app import create_app
from models import db


@pytest.fixture
def app():
  application = create_app("testing")
  with application.app_context():
    db.create_all()
    yield application
    db.session.remove()
    db.drop_all()


@pytest.fixture
def client(app):
  return app.test_client()


@pytest.fixture
def auth_headers(client):
  res = client.post("/api/auth/login", json={"email": "user@ayurveda.com", "password": "User@123"})
  token = res.get_json()["token"]
  return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
