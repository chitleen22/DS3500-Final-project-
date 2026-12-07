"""Jaesung Kim's tests for D: SQL matching and HTTP validation."""

import sqlite3

import pytest

from src.matching import find_matches
from src.storage import MovieStorage


def test_different_preferences_require_both_viewers_and_break_ties(client):
    response = client.post("/match", json={"viewer1_genres": ["Action"],
                                          "viewer2_genres": ["Comedy"]})
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 3
    assert [movie["movie_id"] for movie in data["movies"]] == [5, 1, 7]
    assert data["movies"][0]["year"] is None
    for movie in data["movies"]:
        assert movie["viewer1_matches"] == ["Action"]
        assert movie["viewer2_matches"] == ["Comedy"]


def test_shared_genre_can_satisfy_both_people(client):
    data = client.post("/match", json={"viewer1_genres": ["Drama"],
                                     "viewer2_genres": ["Drama", "Romance"]}).json()
    assert [movie["movie_id"] for movie in data["movies"]] == [6]
    assert data["movies"][0]["viewer2_matches"] == ["Drama", "Romance"]


def test_any_selected_genre_can_match_without_duplicate_movies(client):
    data = client.post("/match", json={"viewer1_genres": ["Action", "Adventure"],
                                     "viewer2_genres": ["Comedy", "Action"]}).json()
    ids = [movie["movie_id"] for movie in data["movies"]]
    assert ids == [2, 5, 1, 7, 8]
    assert len(ids) == len(set(ids))


def test_filter_and_result_limit(client):
    response = client.post("/match", json={"viewer1_genres": ["Action"],
                                          "viewer2_genres": ["Comedy"],
                                          "min_rating": 4.5, "min_num_ratings": 1, "limit": 2})
    assert [m["movie_id"] for m in response.json()["movies"]] == [4, 5]
    high = client.post("/match", json={"viewer1_genres": ["Action"],
                                      "viewer2_genres": ["Comedy"], "min_rating": 4.6})
    assert high.json()["movies"] == []


def test_no_joint_match_returns_empty_results_without_one_sided_fallback(client):
    response = client.post("/match", json={"viewer1_genres": ["Action"],
                                          "viewer2_genres": ["Romance"]})
    assert response.status_code == 200
    assert response.json()["count"] == 0
    assert response.json()["movies"] == []


def test_case_spaces_and_repeated_preferences_are_normalized(client):
    response = client.post("/match", json={"viewer1_genres": [" action ", "ACTION"],
                                          "viewer2_genres": ["comedy"]})
    assert response.status_code == 200
    assert response.json()["viewer1_genres"] == ["Action"]
    assert response.json()["viewer2_genres"] == ["Comedy"]
    assert response.json()["count"] == 3


@pytest.mark.parametrize("changes", [
    {"viewer1_genres": []}, {"viewer2_genres": []}, {"viewer1_genres": ["   "]},
    {"viewer1_genres": "Action"}, {"viewer2_genres": ["NotAGenre"]},
    {"min_rating": -1}, {"min_rating": 5.1}, {"min_rating": "NaN"},
    {"min_num_ratings": 0}, {"min_num_ratings": 1.5},
    {"limit": 0}, {"limit": 101}, {"limit": True}, {"typo": 5},
])
def test_invalid_inputs_are_rejected(client, changes):
    payload = {"viewer1_genres": ["Action"], "viewer2_genres": ["Comedy"]}
    payload.update(changes)
    assert client.post("/match", json=payload).status_code == 422


def test_genres_are_sorted_and_unique(client):
    response = client.get("/match/genres")
    assert response.status_code == 200
    assert response.json()["genres"] == ["Action", "Adventure", "Comedy", "Drama", "Romance"]


def test_sql_parameters_do_not_execute_genre_input(movie_storage):
    results = find_matches(movie_storage, ["Action') OR 1=1 --"], ["Comedy"])
    assert results == []
    assert movie_storage.run_query("SELECT COUNT(*) AS n FROM movies")[0]["n"] == 8


def test_missing_database_returns_setup_error_without_creating_file(client, tmp_path, monkeypatch):
    missing = tmp_path / "missing.db"
    monkeypatch.setenv("MOVIE_DB_PATH", str(missing))
    assert client.get("/match/genres").status_code == 503
    response = client.post("/match", json={"viewer1_genres": ["Action"],
                                          "viewer2_genres": ["Comedy"]})
    assert response.status_code == 503
    assert "setup_db.py" in response.json()["detail"]
    assert not missing.exists()


def test_empty_database_returns_setup_error(client, tmp_path, monkeypatch):
    empty = tmp_path / "empty.db"
    MovieStorage(empty)
    monkeypatch.setenv("MOVIE_DB_PATH", str(empty))
    assert client.get("/match/genres").status_code == 503


def test_corrupt_database_returns_setup_error(client, tmp_path, monkeypatch):
    corrupt = tmp_path / "corrupt.db"
    corrupt.write_text("not a sqlite database")
    monkeypatch.setenv("MOVIE_DB_PATH", str(corrupt))
    assert client.get("/match/genres").status_code == 503


def test_database_query_failure_returns_service_error(client, monkeypatch):
    def failed_query(*args, **kwargs):
        raise sqlite3.OperationalError("locked")

    monkeypatch.setattr("src.match_routes.find_matches", failed_query)
    response = client.post("/match", json={"viewer1_genres": ["Action"],
                                          "viewer2_genres": ["Comedy"]})
    assert response.status_code == 503
