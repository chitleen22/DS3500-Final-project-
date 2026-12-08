"""Router for the filter + shortlist feature."""

import logging
from functools import lru_cache

from fastapi import APIRouter, Depends, HTTPException, Query

from src.movie_search import search_movies
from src.storage import MovieStorage

logger = logging.getLogger("uvicorn.error")
router = APIRouter(prefix="/search", tags=["Filter + shortlist"])


def get_storage():
    return MovieStorage()


@lru_cache(maxsize=256)
def cached_search(genre, year_min, year_max, min_rating, min_ratings, limit, db_path):
    """Run the search once per unique set of filters, then reuse the answer."""
    return tuple(search_movies(genre, year_min, year_max, min_rating,
                               min_ratings, limit, storage=MovieStorage(db_path)))


@router.get("/genres")
def genres(storage: MovieStorage = Depends(get_storage)):
    """Every genre name, used to fill the genre dropdown."""
    return storage.list_genres()


@router.get("/cache-info")
def cache_info():
    """Hit and miss counts, handy for showing the cache in the demo."""
    info = cached_search.cache_info() # pylint: disable=no-value-for-parameter
    return {"HIT": info.hits, "MISS": info.misses, "size": info.currsize}


@router.get("")
def search(
    genre: str | None = None,
    year_min: int | None = Query(None, ge=1800, le=2100),
    year_max: int | None = Query(None, ge=1800, le=2100),
    min_rating: float = Query(0.5, ge=0.5, le=5.0),
    min_ratings: int = Query(50, ge=1),
    limit: int = Query(10, ge=1, le=100),
    storage: MovieStorage = Depends(get_storage),
):
    """Top movies matching the filters, best rated first."""
    if year_min is not None and year_max is not None and year_min > year_max:
        raise HTTPException(status_code=422, detail="year_min must be <= year_max.")
    results = list(cached_search(genre, year_min, year_max, min_rating,
                                 min_ratings, limit, str(storage.db_path)))
    info = cached_search.cache_info() # pylint: disable=no-value-for-parameter
    logger.info(f"Search cache: HIT={info.hits} MISS={info.misses}")
    return {"count": len(results), "results": results}