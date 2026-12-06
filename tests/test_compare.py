from src.api import app, get_storage
from src import MovieStorage
from fastapi.testclient import TestClient
import pytest

"""Run from the repo root: python -m pytest"""


@pytest.fixture
def client(tmp_path):
    storage = MovieStorage(tmp_path / "test.db")
    storage.save_movies([
        (1, "Toy Story", 1995, 215, 3.92),
        (2, "Jumanji", 1995, 110, 3.43),
        (3, "Heat", 1995, 102, 3.95),
    ])
    storage.save_genres([(1, "Animation"), (1, "Comedy"), (2, "Adventure")])
    app.dependency_overrides[get_storage] = lambda: storage
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_compare_returns_stats_in_picked_order(client):
    response = client.get("/movies/compare", params={"ids": [2, 1]})
    assert response.status_code == 200
    body = response.json()
    assert [m["title"] for m in body] == ["Jumanji", "Toy Story"]
    assert body[1]["num_ratings"] == 215
    assert set(body[1]["genres"].split(", ")) == {"Animation", "Comedy"}


def test_movie_without_genres_still_returned(client):
    body = client.get("/movies/compare", params={"ids": [1, 3]}).json()
    assert body[1]["genres"] is None


def test_needs_at_least_two_movies(client):
    assert client.get("/movies/compare",
                      params={"ids": [1, 1]}).status_code == 400


def test_unknown_id_is_404(client):
    assert client.get("/movies/compare",
                      params={"ids": [1, 999]}).status_code == 404
