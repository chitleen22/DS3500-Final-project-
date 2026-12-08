import pytest
from fastapi.testclient import TestClient

import main
from match_api import app as match_api_app
from src import MovieStorage


# ---------- Hidden gems (Keanu) ----------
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
def main_client(storage, monkeypatch):
    monkeypatch.setattr(main, "storage", storage)
    with TestClient(main.app) as test_client:
        yield test_client


# ---------- Two-viewer match (Jaesung) ----------
@pytest.fixture
def movie_storage(tmp_path, monkeypatch):
    db_path = tmp_path / "movies.db"
    storage = MovieStorage(db_path)
    storage.save_movies([
        (1, "Action Comedy", 2000, 100, 4.5),
        (2, "Only Action", 2001, 200, 5.0),
        (3, "Only Comedy", 2002, 200, 4.9),
        (4, "Rare Action Comedy", 2003, 2, 4.9),
        (5, "Popular Action Comedy", None, 150, 4.5),
        (6, "Drama Romance", 2005, 60, 4.8),
        (7, "Another Action Comedy", 2006, 100, 4.5),
        (8, "Adventure Comedy", 2007, 50, 3.5),
    ])
    storage.save_genres([
        (1, "Action"), (1, "Comedy"), (2, "Action"), (3, "Comedy"),
        (4, "Action"), (4, "Comedy"), (5, "Action"), (5, "Comedy"),
        (6, "Drama"), (6, "Romance"), (7, "Action"), (7, "Comedy"),
        (8, "Adventure"), (8, "Comedy"),
    ])
    monkeypatch.setenv("MOVIE_DB_PATH", str(db_path))
    return storage


@pytest.fixture
def client(movie_storage):
    with TestClient(match_api_app) as test_client:
        yield test_client
