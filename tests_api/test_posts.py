"""Contract checks against JSONPlaceholder's simulated public demo API."""
import logging
import pytest
import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
pytestmark = pytest.mark.api


def request(method, path, **kwargs):
    response = requests.request(method, BASE_URL + path, timeout=15, **kwargs)
    logging.info("%s %s -> %s (%.3fs)", method, path, response.status_code,
                 response.elapsed.total_seconds())
    return response


def test_get_post():
    response = request("GET", "/posts/1")
    assert response.status_code == 200
    assert "application/json" in response.headers["Content-Type"]
    data = response.json()
    assert data["id"] == 1
    assert isinstance(data["userId"], int)
    assert isinstance(data["title"], str) and data["title"]
    assert isinstance(data["body"], str)


def test_create_post():
    payload = {"title": "QA demo", "body": "Synthetic test data", "userId": 1}
    response = request("POST", "/posts", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert isinstance(data["id"], int)
    assert all(data[key] == value for key, value in payload.items())


def test_delete_post_simulated():
    response = request("DELETE", "/posts/1")
    assert response.status_code == 200
    assert response.json() == {}


def test_missing_post():
    response = request("GET", "/posts/999999")
    assert response.status_code == 404
    assert response.json() == {}
