from src.storage import MovieStorage
from fastapi import Depends, FastAPI, HTTPException, Query
"""FastAPI backend. Each feature adds its endpoints to this one app."""


app = FastAPI(title="Movie Explorer API")


def get_storage():
    # A dependency, so tests can swap in a temporary database.
    return MovieStorage()


@app.get("/movies")
def list_movies(storage: MovieStorage = Depends(get_storage)):
    """Every movie's id, title and year, used to fill the movie pickers."""
    return storage.run_query("SELECT movie_id, title, year FROM movies ORDER BY title")


@app.get("/movies/compare")
def compare_movies(
    ids: list[int] = Query(..., description="2 to 5 movie ids"),
    storage: MovieStorage = Depends(get_storage),
):
    """Stats and genres for each picked movie, in the order they were picked."""
    unique_ids = list(dict.fromkeys(ids))  # drop repeats, keep order
    if not 2 <= len(unique_ids) <= 5:
        raise HTTPException(
            status_code=400, detail="Pick between 2 and 5 different movies.")

    # Only "?" placeholders go into the f-string; the ids themselves are passed
    # as parameters, so this is still safe from SQL injection.
    placeholders = ",".join("?" * len(unique_ids))
    rows = storage.run_query(
        f"""
        SELECT m.movie_id, m.title, m.year, m.num_ratings, m.avg_rating,
               GROUP_CONCAT(g.genre, ', ') AS genres
        FROM movies m
        LEFT JOIN movie_genres g ON g.movie_id = m.movie_id
        WHERE m.movie_id IN ({placeholders})
        GROUP BY m.movie_id
        """,
        unique_ids,
    )

    found = {row["movie_id"]: row for row in rows}
    missing = [movie_id for movie_id in unique_ids if movie_id not in found]
    if missing:
        raise HTTPException(
            status_code=404, detail=f"No movie with id(s) {missing}.")
    return [found[movie_id] for movie_id in unique_ids]
