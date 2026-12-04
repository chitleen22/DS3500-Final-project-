import pytest
from fastapi.testclient import TestClient

import main
from src import MovieStorage

# (movie_id, title, year, num_ratings, avg_rating)
SAMPLE_MOVIES = [
    (1, "Popular Hit", 2010, 300, 4.5),
    (2, "Hidden Gem A", 2015, 20, 4.6),
    (3, "Hidden Gem B", 2001, 12, 4.2),
    (4, "Low Rated", 2005, 25, 3.1),
    (5, "Too Few Ratings", 2019, 3, 5.0),
]
SAMPLE_GENRES = [(1, "Action"), (1, "Comedy"), (2, "Drama"), (3, "Comedy"), (4, "Horror"), (5, "Comedy")]


@pytest.fixture
def storage(tmp_path):
    storage = MovieStorage(tmp_path / "movielens.db")
    storage.save_movies(SAMPLE_MOVIES)
    storage.save_genres(SAMPLE_GENRES)
    return storage


@pytest.fixture
def client(storage, monkeypatch):
    monkeypatch.setattr(main, "storage", storage)
    with TestClient(main.app) as test_client:
        yield test_client
