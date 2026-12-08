import logging

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

from src import MovieStorage
from src.api import app as compare_app
from src.match_routes import router as match_router
from src.search_routes import router as search_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s - %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


class MovieResponse(BaseModel):
    movie_id: int
    title: str
    year: int | None = None
    num_ratings: int
    avg_rating: float


app = FastAPI(title="Movie Night Finder API")
storage = MovieStorage()

# D: two-viewer match (/match/genres, /match)
app.include_router(match_router)

# C: compare movies (/movies, /movies/compare)
app.include_router(compare_app.router)

# A: filter + shortlist (/search, /search/genres)
app.include_router(search_router)


@app.get("/genres", response_model=list[str])
def get_genres():
    genres = storage.list_genres()
    logger.info(f"Returned genres: rows={len(genres)}")
    return genres


# B: hidden gems
@app.get("/hidden-gems", response_model=list[MovieResponse])
def get_hidden_gems(
    min_rating: float = Query(default=4.0, ge=0.5, le=5.0),
    min_count: int = Query(default=10, ge=1),
    max_count: int = Query(default=50, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
):
    if min_count > max_count:
        logger.warning(f"Invalid range: min_count={min_count}, max_count={max_count}")
        raise HTTPException(status_code=400, detail="min_count must not exceed max_count")
    gems = storage.find_hidden_gems(min_rating, min_count, max_count, limit)
    logger.info(f"Returned hidden gems: rows={len(gems)}")
    return gems
