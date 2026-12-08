"""Reusable FastAPI router for Jaesung's two-viewer match feature."""

import logging
import os
import sqlite3
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

from src.matching import find_matches
from src.storage import MovieStorage

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/match", tags=["Two-viewer match"])
PROJECT_ROOT = Path(__file__).resolve().parents[1]
Genre = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]


class MatchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    viewer1_genres: list[Genre] = Field(min_length=1, max_length=20)
    viewer2_genres: list[Genre] = Field(min_length=1, max_length=20)
    min_rating: float = Field(default=0.0, ge=0, le=5, allow_inf_nan=False)
    min_num_ratings: int = Field(default=10, ge=1, strict=True)
    limit: int = Field(default=10, ge=1, le=100, strict=True)

    @field_validator("viewer1_genres", "viewer2_genres")
    @classmethod
    def remove_duplicates(cls, genres):
        return list(dict.fromkeys(genre.lower() for genre in genres))


class MovieMatch(BaseModel):
    movie_id: int
    title: str
    year: int | None
    avg_rating: float
    num_ratings: int
    genres: list[str]
    viewer1_matches: list[str]
    viewer2_matches: list[str]


class MatchResponse(BaseModel):
    viewer1_genres: list[str]
    viewer2_genres: list[str]
    count: int
    movies: list[MovieMatch]


def get_storage():
    """Use B's database, without silently creating an empty one on a typo."""
    db_path = Path(os.environ.get("MOVIE_DB_PATH", PROJECT_ROOT / "data/movielens.db"))
    if not db_path.is_file():
        raise HTTPException(503, "Movie database not found. Run python setup_db.py first.")
    try:
        storage = MovieStorage(db_path)
        rows = storage.run_query("SELECT COUNT(*) AS total FROM movies")
        if not rows[0]["total"]:
            raise HTTPException(503, "Movie database is empty. Run python setup_db.py first.")
        return storage
    except sqlite3.Error:
        logger.exception("Could not open the movie database")
        raise HTTPException(503, "Movie database is unavailable. Check the database setup.") from None


def available_genres(storage):
    try:
        genres = storage.list_genres()
    except sqlite3.Error:
        logger.exception("Could not read movie genres")
        raise HTTPException(503, "Movie database is unavailable. Check the database setup.") from None
    if not genres:
        raise HTTPException(503, "No movie genres found. Run python setup_db.py first.")
    return genres


@router.get("/genres", response_model=dict[str, list[str]])
def get_genres(storage: MovieStorage = Depends(get_storage)):
    return {"genres": available_genres(storage)}


@router.post("", response_model=MatchResponse)
def match_movies(request: MatchRequest, storage: MovieStorage = Depends(get_storage)):
    known = {genre.lower(): genre for genre in available_genres(storage)}
    unknown = sorted(set(request.viewer1_genres + request.viewer2_genres) - known.keys())
    if unknown:
        raise HTTPException(422, f"Unknown genres: {', '.join(unknown)}. Use GET /match/genres.")
    viewer1 = [known[genre] for genre in request.viewer1_genres]
    viewer2 = [known[genre] for genre in request.viewer2_genres]
    try:
        movies = find_matches(storage, viewer1, viewer2, request.min_rating,
                              request.min_num_ratings, request.limit)
    except sqlite3.Error:
        logger.exception("Two-viewer movie query failed")
        raise HTTPException(503, "Movie database is unavailable. Check the database setup.") from None
    logger.info("Two-viewer match returned %s movies", len(movies))
    return {"viewer1_genres": viewer1, "viewer2_genres": viewer2,
            "count": len(movies), "movies": movies}
