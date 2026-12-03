"""
Builds data/movielens.db from the MovieLens small dataset.
Put movies.csv and ratings.csv from ml-latest-small.zip in data/ml-latest-small/,
then run from the repo root: python setup_db.py
"""

import logging
from pathlib import Path

import pandas as pd

from src import MovieStorage

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s - %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

DATA_DIR = Path("data") / "ml-latest-small"


def split_title(raw_title):
    """'Toy Story (1995)' -> ('Toy Story', 1995). Year is None if missing."""
    raw_title = raw_title.strip()
    if raw_title.endswith(")") and raw_title[-6:-5] == "(" and raw_title[-5:-1].isdigit():
        return raw_title[:-6].strip(), int(raw_title[-5:-1])
    return raw_title, None


def summarize_ratings(ratings_df):
    """One row per movie with its rating count and average rating."""
    summary = ratings_df.groupby("movieId", as_index=False).agg(
        num_ratings=("rating", "count"),
        avg_rating=("rating", "mean"),
    )
    summary["avg_rating"] = summary["avg_rating"].round(2)
    return summary


def main():
    movies_df = pd.read_csv(DATA_DIR / "movies.csv")
    summary = summarize_ratings(pd.read_csv(DATA_DIR / "ratings.csv"))
    stats = {
        movie_id: (num_ratings, avg_rating)
        for movie_id, num_ratings, avg_rating in zip(
            summary["movieId"].tolist(),
            summary["num_ratings"].tolist(),
            summary["avg_rating"].tolist(),
        )
    }

    movie_rows = []
    genre_rows = []
    for movie_id, raw_title, genres in zip(
        movies_df["movieId"].tolist(), movies_df["title"].tolist(), movies_df["genres"].tolist()
    ):
        if movie_id not in stats:  # skip movies nobody rated
            continue
        title, year = split_title(raw_title)
        num_ratings, avg_rating = stats[movie_id]
        movie_rows.append((movie_id, title, year, num_ratings, avg_rating))
        for genre in genres.split("|"):
            if genre != "(no genres listed)":
                genre_rows.append((movie_id, genre))

    storage = MovieStorage()
    storage.save_movies(movie_rows)
    storage.save_genres(genre_rows)
    logger.info(f"Saved movies={len(movie_rows)}, genre rows={len(genre_rows)}")


if __name__ == "__main__":
    main()
