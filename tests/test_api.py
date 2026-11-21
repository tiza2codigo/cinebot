import pytest
from fastapi.testclient import TestClient

from cinebot.api import app
from cinebot.config import settings


@pytest.fixture
def client():
    with TestClient(app) as client:
        yield client


def test_health(client, monkeypatch):
    monkeypatch.setattr(settings, "mode", "light")
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["mode"] == "light"


def test_unknown_movie(client):
    assert client.get("/movies/99999").status_code == 404


def test_bad_request(client):
    body = {"k": 3, "title_typo": "La sombra fría"}
    assert client.post("/recommend", json=body).status_code == 422
