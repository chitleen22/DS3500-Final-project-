# DS3500 Final Project: Movie Night Finder

Movie Night Finder helps people pick something to watch. Users explore the MovieLens dataset through filters, charts, and comparisons in a Streamlit app, which gets its results from a FastAPI server backed by SQLite.

## Features

| Member | Feature | What a user can do | Status |
| --- | --- | --- | --- |
| **A: Anna** | **A: Filter + shortlist, caching** | **Pick genre, years, and min rating to see top matching movies** | **Implemented in this PR** |
| Keanu Choe | B: Hidden gems + database | Find highly rated movies few people have rated, shown on a chart | Implemented in this PR |
| C | Compare movies, app layout | Pick movies and see their stats side by side | Merged; shared app integration pending |
| Jaesung Kim | D: Two-viewer match | Two people choose genres and get movies that fit both of them | Merged |

## Remaining tasks

| Task | Owner |
| --- | --- |
| Cache repeated responses with parameter-based keys and a TTL (data never changes, so no invalidation needed) | **A (Anna): done.** Parameter-based cache, no TTL needed |
| Turn Streamlit sections into tabs | C |
| Merge all features and check the full app runs | D |
| Demo prep | Everyone |

## Setup

Use Python 3.10 or newer. From the repo root:

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -r requirements-dev.txt
mkdir -p data
curl -L -o data/ml-latest-small.zip https://files.grouplens.org/datasets/movielens/ml-latest-small.zip
unzip data/ml-latest-small.zip -d data
python setup_db.py
```

This builds `data/movielens.db` with `movies` and `movie_genres` tables. The data isn't in the repo because MovieLens asks that it not be redistributed, so each person downloads it. You can also download it from the [GroupLens page](https://grouplens.org/datasets/movielens/latest/) and unzip it into `data/`.

## Run

B and D currently run together using the commands below. C uses a separate
launcher; unifying these entry points is still a final integration task.

From the repo root, in two terminals:

```bash
python -m uvicorn main:app --reload
python -m streamlit run streamlit_app.py
```

Open http://localhost:8501 for the app and http://127.0.0.1:8000/docs for the API.

**A (Anna):** the Filter & shortlist feature is the last section of
`streamlit_app.py` and the first tab of the tabbed page
(`python -m streamlit run app.py`). Either way, `main:app` must be running.

Tests: `python -m pytest -v` (tests use temporary sample databases, so no download or running servers needed)

## Database

| Table | Columns |
| --- | --- |
| movies | movie_id, title, year, num_ratings, avg_rating |
| movie_genres | movie_id, genre (one row per genre per movie) |

Only movies with at least one rating are stored. Use `storage.run_query(sql, params)` in `src/storage.py` to query it.

## Adding a feature

1. Branch off the latest main: `git checkout main`, `git pull origin main`, `git checkout -b feature/your-feature`
2. Add your endpoint to `main.py` (or a router included in `main.py`)
3. Add your Streamlit section as a function and call it in `streamlit_app.py`
4. Add tests to `tests/`. Fixtures in `tests/conftest.py` give you temporary databases with sample movies
5. Push and open a PR for review

## B: Hidden gems (Keanu Choe)

**What it does:** finds highly rated movies that not many people have rated. The user sets a minimum average rating, a range for the number of ratings, and how many movies to show. Results appear as a scatter chart (number of ratings vs. average rating) and a table.

**Endpoint:** `GET /hidden-gems?min_rating=4.0&min_count=10&max_count=50&limit=20` returns movies rated at least `min_rating` with between `min_count` and `max_count` ratings, highest rated first. A reversed range returns 400; out-of-range values return 422.

**Files:** `find_hidden_gems()` in `src/storage.py`, the `/hidden-gems` endpoint in `main.py`, `sections/hidden_gems.py`

**Tests** (`tests/test_api.py`): `test_hidden_gems_filters_and_sorts`, `test_hidden_gems_limit`, `test_hidden_gems_no_matches`, `test_hidden_gems_reversed_range_returns_400`, `test_hidden_gems_invalid_limit_returns_422`

**Limitations:** an average from 10 to 50 ratings is less reliable than one from hundreds, so a "gem" can just be a few enthusiastic raters. MovieLens small is a sample of about 600 users, so it reflects their tastes, not everyone's.

Also set up the shared database (`setup_db.py`, `src/storage.py`), the `/genres` endpoint, and the `storage` and `main_client` test fixtures.

## D: Two-viewer match (Jaesung Kim)

Each viewer chooses one or more genres. A movie is eligible only if it has **at least one genre selected by viewer 1 AND at least one genre selected by viewer 2**. For example, Action and Comedy preferences can match an Action/Comedy movie even though the viewers did not select the same genre. A shared genre can satisfy both viewers. Multiple choices within one person's list mean OR, not AND.

The API also applies a minimum average rating and minimum rating count. Eligible movies are ordered by average rating descending, then number of ratings descending, then movie ID ascending to break ties consistently. The response shows which genres matched each viewer, so the recommendation can be explained. There is no fallback that ignores one viewer's preferences.

This is a transparent genre-based rule, not a trained prediction model. MovieLens averages use a 0.5-5 rating scale. Films with few ratings may have unreliable averages; the default minimum count is 10. Old MovieLens data, broad genre labels, and average ratings cannot guarantee individual enjoyment.

### API

`GET /match/genres` returns the genre choices stored in SQLite.

`POST /match` accepts JSON such as:

```json
{
  "viewer1_genres": ["Action"],
  "viewer2_genres": ["Comedy"],
  "min_rating": 3.0,
  "min_num_ratings": 10,
  "limit": 10
}
```

Each genre list must contain 1-20 nonblank names from `/match/genres`. Case and surrounding spaces are normalized, and repeated names are removed. `min_rating` must be 0-5 (default 0); `min_num_ratings` must be a positive integer (default 10); `limit` must be an integer from 1-100 (default 10). The interface starts at a minimum average rating of 3.0.

The response contains canonical `viewer1_genres`, `viewer2_genres`, `count`, and `movies`. `count` is the number of returned movies, capped by `limit`. Each movie contains `movie_id`, `title`, nullable `year`, `avg_rating`, `num_ratings`, `genres`, `viewer1_matches`, and `viewer2_matches`.

- Valid request with no joint match: HTTP 200, `count: 0`, `movies: []`.
- Invalid or unknown input: HTTP 422 with validation information.
- Missing, empty, or unavailable database: HTTP 503 with setup guidance.
- The interface handles API connection failures and empty results.

Optional environment variables:

| Variable | Default | Purpose |
| --- | --- | --- |
| `MOVIE_DB_PATH` | Repository's `data/movielens.db` | Override the API's SQLite file; an absolute path is recommended |
| `MOVIE_API_URL` | `http://127.0.0.1:8000` | API URL used by the Streamlit component |

### Files

| File | Responsibility |
| --- | --- |
| `src/matching.py` | Parameterized SQLite queries and matching logic |
| `src/match_routes.py` | Input validation, API router, database errors (included in `main.py`) |
| `src/match_ui.py` | Reusable `render_two_viewer_match(api_base_url=None)` component (called in `streamlit_app.py`) |
| `match_api.py` | Standalone API entry point for this feature |
| `match_app.py` | Standalone Streamlit entry point for this feature |
| `tests/test_matching.py` | D's backend and API tests |
| `tests/test_match_ui.py` | D's Streamlit form tests |

The feature runs inside the main app. It can also run on its own with `python -m uvicorn match_api:app --reload` and `python -m streamlit run match_app.py`.

### Tests

They verify two-sided matching, shared genres, multi-select behavior, filters, tie-breaking, empty results, input validation, SQL parameter safety, database errors, and the Streamlit form's results and error messages. UI tests send their requests through the real FastAPI test client to the temporary database.

See [D's demo notes](docs/two-viewer-demo.md) for a short demonstration and explanation of the feature.


## C: Compare movies

In this section pick  2 to 5 movies and see their average rating, number of ratings and genres side by side, plus a bar chart of their average ratings in the order you picked them. The `GET /movies/compare?ids=1&ids=2` returns each movie's title, year, rating stats and genres in the order you picked them. It joins `movies` with `movie_genres` and returns a 400 if you pick fewer than 2 or more than 5 movies, and a 404 if an id doesn't exist. `GET /movies` returns every title for the picker. The Compare movies tab in `app.py`, built in `ui/compare.py`. The movie list is cached for 10 minutes so the picker doesn't reload it on every click. The `app.py` holds the page and one tab per feature. Each feature lives in `ui/<feature>.py` and exposes a `render()` function that the tab calls. Lastly teh `tests/test_compare.py` runs the endpoint against a temporary database, so it doesn't need the real data. Run with `python -m pytest`

Run C with `python -m uvicorn src.api:app --reload` and
`python -m streamlit run app.py`. Run either API launcher at a time, since
both default to port 8000. The A, B, and D tabs in `app.py` are currently
placeholders; B and D work through `streamlit_app.py` as described above.

---

## A: Filter + shortlist, caching (Anna)

> **This whole section is Anna's part (A).** Every file in the "Files" table
> below was written for A. The only other places A touched are listed under
> "Shared files A edited".

**A's responsibilities:** the Filter + shortlist feature, and caching for
repeated searches.

| Assignment item | Where it is |
| --- | --- |
| Backend (FastAPI endpoint) | `src/search_routes.py`, `src/movie_search.py` |
| Frontend (Streamlit) | `ui/filter_shortlist.py` |
| Caching | `cached_search` in `src/search_routes.py`, `GET /search/cache-info` |
| Tests | `tests/test_search.py` |
| README section | this section |

### What A does

Pick a genre, a range of release years and a minimum average rating, and the
app shows the top matching movies, best rated first. Repeated searches are
cached.

### How to use A

Start the API (`python -m uvicorn main:app --reload`) and the app
(`python -m streamlit run app.py` for the tabbed page, or
`python -m streamlit run streamlit_app.py`), then open the **Filter & shortlist**
tab or section, choose your filters and click **Search**.

### A's API

`GET /search` returns `{"count": ..., "results": [...]}`. All parameters are
optional.

| Parameter | Meaning | Default |
| --- | --- | --- |
| `genre` | One genre name, such as `Comedy` | any |
| `year_min` | Earliest release year | none |
| `year_max` | Latest release year | none |
| `min_rating` | Minimum average rating (0.5 to 5.0) | 0.5 |
| `min_ratings` | Minimum number of ratings | 50 |
| `limit` | Maximum number of movies (1 to 100) | 10 |

`year_min` must not be greater than `year_max`; otherwise the API returns a 422
error. Movies without a release year are left out whenever a year filter is
used. Results are sorted by average rating, then number of ratings, then movie
id, so ties always come back in the same order.

`GET /search/genres` returns every genre name, which fills the dropdown.

### Why A uses a minimum number of ratings

An average of very few ratings is unreliable. Without a minimum, a movie with a
single 5.0 rating would beat a classic rated by thousands of people. The default
of 50 keeps the shortlist trustworthy, and users can change it.

### A's caching

Search results are cached in memory (`functools.lru_cache`), keyed on the exact
filter values and the database path.

- **What is cached:** the list of movies for each unique combination of filters.
- **Why:** a repeated search skips the database query and returns right away.
- **How to see it:** open `GET /search/cache-info` for hit and miss counts. The
  first search with a new set of filters is a miss, and an identical repeat is a
  hit. Each search also logs the counts in the API terminal.
- **Expiry:** none. The MovieLens data never changes, so cached results never
  go stale on their own. The cache holds up to 256 searches and is cleared when
  the API restarts.
- **If the data changes:** if `setup_db.py` is re-run while the API is running,
  restart the API so the cache is emptied.

### A's files

| File | Responsibility |
| --- | --- |
| `src/movie_search.py` | `search_movies()`: parameterized SQLite query |
| `src/search_routes.py` | `/search` router, validation, cache (included in `main.py`) |
| `ui/filter_shortlist.py` | `render()` for the Filter & shortlist tab (called in `app.py` and `streamlit_app.py`) |
| `tests/test_search.py` | A's search and cache tests |

### Shared files A edited

Only a few lines each, so teammates' code is untouched.

| File | A's change |
| --- | --- |
| `main.py` | Import and include `search_router` |
| `app.py` | Import `filter_shortlist` and use it for the "Filter & shortlist" tab |
| `streamlit_app.py` | Import `render` and call it at the bottom |
| `README.md` | The lines marked **A** in the Features, Remaining tasks and Run sections, and this section |

### A's tests

`python -m pytest tests/test_search.py -q` runs the tests for this feature. They
use a temporary database, not the real one.