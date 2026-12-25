"""HTTP smoke tests for the existing HSLU DevOps service."""
import importlib

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client(monkeypatch, tmp_path):
    # A service launched by a process manager need not have the repository as cwd.
    monkeypatch.chdir(tmp_path)
    main = importlib.import_module("server.py.main")
    with TestClient(main.app) as test_client:
        yield test_client


def test_liveness(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.parametrize("route", [
    "/",
    "/hangman/singleplayer/local/",
    "/battleship/simulation/",
    "/battleship/singleplayer",
    "/uno/simulation/",
    "/uno/singleplayer",
    "/dog/simulation/",
    "/dog/singleplayer",
])
def test_html_route(client, route):
    response = client.get(route)
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "<html" in response.text.lower()


def test_static_asset(client):
    response = client.get("/inc/static/css/styles.css")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/css")
    assert response.content


def test_missing_route(client):
    assert client.get("/not-a-route").status_code == 404
