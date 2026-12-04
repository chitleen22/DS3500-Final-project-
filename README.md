# DS3500 Final Project: Movie Night Finder

Movie Night Finder helps people pick something to watch. Users explore the MovieLens dataset through filters, charts, and comparisons in a Streamlit app, which gets its results from a FastAPI server backed by SQLite.

## Features

| Member | Feature | What a user can do | Status |
| --- | --- | --- | --- |
| A | Filter + shortlist, caching | Pick genre, years, and min rating to see top matching movies | Not started |
| Keanu Choe | Hidden gems + database | Find highly rated movies few people have rated, shown on a chart | In review |
| C | Compare movies, app layout | Pick movies and see their stats side by side | Not started |
| D | Two-viewer match, integration | Two people enter genres and get movies they'd both like | Not started |

## Remaining tasks

| Task | Owner |
| --- | --- |
| Cache repeated responses with parameter-based keys and a TTL (data never changes, so no invalidation needed) | A |
| Turn Streamlit sections into tabs | C |
| Merge all features and check the full app runs | D |
| Demo prep | Everyone |

## Setup

From the repo root:

```bash
python -m pip install -r requirements.txt
mkdir -p data
curl -L -o data/ml-latest-small.zip https://files.grouplens.org/datasets/movielens/ml-latest-small.zip
unzip data/ml-latest-small.zip -d data
python setup_db.py
```

This builds `data/movielens.db`. The data isn't in the repo because MovieLens asks that it not be redistributed, so each person downloads it.

## Run

From the repo root, in two terminals:

```bash
python -m uvicorn main:app --reload
python -m streamlit run streamlit_app.py
```

Tests: `python -m pytest -v`

## Database

| Table | Columns |
| --- | --- |
| movies | movie_id, title, year, num_ratings, avg_rating |
| movie_genres | movie_id, genre (one row per genre per movie) |

Only movies with at least one rating are stored. Use `storage.run_query(sql, params)` in `src/storage.py` to query it.

## Adding a feature

1. Branch off the latest main: `git checkout main`, `git pull origin main`, `git checkout -b feature/your-feature`
2. Add your endpoint to `main.py` (reuse `MovieResponse` if you return movies)
3. Add your Streamlit section as a function in `sections/your_feature.py` and call it in `streamlit_app.py`
4. Add tests to `tests/`. The `client` and `storage` fixtures in `tests/conftest.py` give you a temporary database with sample movies
5. Push and open a PR for review

## Hidden gems (Keanu Choe)

**What it does:** finds highly rated movies that not many people have rated. The user sets a minimum average rating, a range for the number of ratings, and how many movies to show. Results appear as a scatter chart (number of ratings vs. average rating) and a table.

**Endpoint:** `GET /hidden-gems?min_rating=4.0&min_count=10&max_count=50&limit=20` returns movies rated at least `min_rating` with between `min_count` and `max_count` ratings, highest rated first. A reversed range returns 400; out-of-range values return 422.

**Files:** `find_hidden_gems()` in `src/storage.py`, the `/hidden-gems` endpoint in `main.py`, `sections/hidden_gems.py`

**Tests** (`tests/test_api.py`): `test_hidden_gems_filters_and_sorts`, `test_hidden_gems_limit`, `test_hidden_gems_no_matches`, `test_hidden_gems_reversed_range_returns_400`, `test_hidden_gems_invalid_limit_returns_422`

**Limitations:** an average from 10 to 50 ratings is less reliable than one from hundreds, so a "gem" can just be a few enthusiastic raters. MovieLens small is a sample of about 600 users, so it reflects their tastes, not everyone's.

Also set up the shared database (`setup_db.py`, `src/storage.py`), the `/genres` endpoint, and the test fixtures in `tests/conftest.py`.
