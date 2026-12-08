import pytest
from fastapi.testclient import TestClient

import main
from src.movie_search import search_movies
from src.search_routes import cached_search, get_storage


@pytest.fixture
def search_client(storage):
    """API client whose /search routes read the temporary test database."""
    main.app.dependency_overrides[get_storage] = lambda: storage
    cached_search.cache_clear()
    with TestClient(main.app) as test_client:
        yield test_client
    main.app.dependency_overrides.clear()


# search_movies test
def test_genre_filter_and_min_ratings(storage):
    results = search_movies(genre="Comedy", min_ratings=10, storage=storage)
    # "Too Few Ratings" (3 ratings) is excluded; highest rated comes first.
    assert [m["title"] for m in results] == ["Popular Hit", "Hidden Gem B"]


def test_default_min_ratings_keeps_only_well_rated_movies(storage):
    results = search_movies(storage=storage)
    assert [m["title"] for m in results] == ["Popular Hit"]


def test_year_filter(storage):
    results = search_movies(year_min=2012, min_ratings=1, storage=storage)
    assert [m["title"] for m in results] == ["Too Few Ratings", "Hidden Gem A"]


def test_no_matches_returns_empty_list(storage):
    assert search_movies(min_rating=5.0, min_ratings=100, storage=storage) == []


# API test
def test_search_endpoint_returns_results(search_client):
    response = search_client.get(
        "/search", params={"genre": "Comedy", "min_ratings": 10})
    assert response.status_code == 200
    body = response.json()
    assert body["count"] == 2
    assert body["results"][0]["title"] == "Popular Hit"


def test_search_endpoint_empty_result(search_client):
    response = search_client.get(
        "/search", params={"min_rating": 5.0, "min_ratings": 100})
    assert response.status_code == 200
    assert response.json() == {"count": 0, "results": []}


def test_search_rejects_backwards_year_range(search_client):
    response = search_client.get(
        "/search", params={"year_min": 2010, "year_max": 1990})
    assert response.status_code == 422


def test_genres_endpoint(search_client):
    response = search_client.get("/search/genres")
    assert response.status_code == 200
    assert response.json() == ["Action", "Comedy", "Drama", "Horror"]


def test_repeated_search_hits_the_cache(search_client):
    params = {"genre": "Comedy", "min_ratings": 10}
    search_client.get("/search", params=params)
    search_client.get("/search", params=params)
    info = search_client.get("/search/cache-info").json()
    assert info["MISS"] == 1
    assert info["HIT"] == 1