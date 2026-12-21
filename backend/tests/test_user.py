import os
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

os.environ.setdefault("DB_ADDR", "localhost")
os.environ.setdefault("DB_USER", "test")
os.environ.setdefault("DB_PASSWORD", "test")
os.environ.setdefault("DB_NAME", "test")

import pytest
from fastapi.testclient import TestClient

from user_backend.__main__ import app

PREFIX = "/api/v1/users"

client = TestClient(app)


@pytest.fixture
def db():
    session = MagicMock()
    with patch("user_backend.routers.user.Database") as database:
        database.return_value.__enter__.return_value = session
        yield session


def make_user(user_id=1, name="Ivan", age=20, male=True):
    return SimpleNamespace(id=user_id, name=name, age=age, male=male)


def test_get_user(db):
    db.execute.return_value.first.return_value = make_user()
    response = client.get(f"{PREFIX}/1")
    assert response.status_code == 200
    assert response.json() == {"id": 1, "name": "Ivan", "age": 20, "male": True}


def test_get_user_not_found(db):
    db.execute.return_value.first.return_value = None
    response = client.get(f"{PREFIX}/1")
    assert response.status_code == 404


def test_get_users(db):
    db.execute.return_value.all.return_value = [make_user(1), make_user(2, "Anna", 25, False)]
    response = client.get(f"{PREFIX}/")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_create_user(db):
    db.add.side_effect = lambda user: setattr(user, "id", 1)
    response = client.post(f"{PREFIX}/", json={"name": "Ivan", "age": 20, "male": True})
    assert response.status_code == 201
    assert response.json() == 1


def test_update_user(db):
    user = make_user()
    db.execute.return_value.first.return_value = user
    response = client.put(f"{PREFIX}/1", json={"name": "Petr"})
    assert response.status_code == 204
    assert user.name == "Petr"


def test_update_user_not_found(db):
    db.execute.return_value.first.return_value = None
    response = client.put(f"{PREFIX}/1", json={"name": "Petr"})
    assert response.status_code == 404


def test_delete_user(db):
    user = make_user()
    db.scalars.return_value.first.return_value = user
    response = client.delete(f"{PREFIX}?user_id=1")
    assert response.status_code == 204
    db.delete.assert_called_once_with(user)


def test_delete_user_not_found(db):
    db.scalars.return_value.first.return_value = None
    response = client.delete(f"{PREFIX}?user_id=1")
    assert response.status_code == 404
