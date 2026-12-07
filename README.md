<<<<<<< HEAD
# DS3500-Final-project-

#part C Compare movies
In this section pick  2 to 5 movies and see their average rating, number of ratings and genres side by side, plus a bar chart of their average ratings in the order you picked them. The `GET /movies/compare?ids=1&ids=2` returns each movie's title, year, rating stats and genres in the order you picked them. It joins `movies` with `movie_genres` and returns a 400 if you pick fewer than 2 or more than 5 movies, and a 404 if an id doesn't exist. `GET /movies` returns every title for the picker. The Compare movies tab in `app.py`, built in `ui/compare.py`. The movie list is cached for 10 minutes so the picker doesn't reload it on every click. The `app.py` holds the page and one tab per feature. Each feature lives in `ui/<feature>.py` and exposes a `render()` function that the tab calls. Lastly teh `tests/test_compare.py` runs the endpoint against a temporary database, so it doesn't need the real data. Run with `python -m pytest`
=======
# DS3500 Movie Night

A MovieLens exploration app using SQLite, FastAPI, and Streamlit.
This branch adds Jaesung Kim's **D: Two-viewer match** feature on top of the
existing database setup. It can run independently while the other features
and the shared app layout are being developed.

## Contributions

| Role | Feature | Status in this branch |
| --- | --- | --- |
| A | Movie filters, shortlist, API response caching | Not included in this change |
| B | SQLite storage and data loading; hidden gems | Existing database setup reused; hidden gems not included |
| C | Movie comparison and shared Streamlit layout | Not included in this change |
| D — Jaesung Kim | Two-viewer match API, Streamlit component, tests, documentation | Implemented here; teammate PR review pending |

Full team integration and demo testing on the presentation computer remain
separate tasks. Team-wide caching is assigned to A; this feature currently
queries SQLite on each request and does not introduce its own cache.

## Setup

Use Python 3.10 or newer. Run commands from the repository root.

```bash
python -m venv .venv
```

Activate the environment:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# Windows Anaconda Prompt / Command Prompt
.venv\Scripts\activate.bat

# macOS / Linux
source .venv/bin/activate
```

Install the application and test dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

For application-only use, install `requirements.txt` instead.

### Get the data

1. Download **ml-latest-small.zip** from the
   [GroupLens MovieLens Latest Datasets page](https://grouplens.org/datasets/movielens/latest/).
2. Extract it so that these files are present:
   - `data/ml-latest-small/movies.csv`
   - `data/ml-latest-small/ratings.csv`
3. Build the database using B's existing loader:

```bash
python setup_db.py
```

The loader creates `data/movielens.db` with `movies` and `movie_genres` tables.
Downloaded data and the database are excluded from Git. See the dataset's
included README for its usage conditions.

### Run D's feature

In the first terminal, with the environment activated:

```bash
python -m uvicorn match_api:app --reload
```

In a second terminal, from the same repository with the environment activated:

```bash
python -m streamlit run match_app.py
```

Open <http://localhost:8501> for the interface and
<http://127.0.0.1:8000/docs> for interactive API examples.

Optional environment variables:

| Variable | Default | Purpose |
| --- | --- | --- |
| `MOVIE_DB_PATH` | Repository's `data/movielens.db` | Override the API's SQLite file; an absolute path is recommended |
| `MOVIE_API_URL` | `http://127.0.0.1:8000` | API URL used by the Streamlit component |

## D: Two-viewer match

Each viewer chooses one or more genres. A movie is eligible only if it has
**at least one genre selected by viewer 1 AND at least one genre selected by
viewer 2**. For example, Action and Comedy preferences can match an
Action/Comedy movie even though the viewers did not select the same genre.
A shared genre can satisfy both viewers. Multiple choices within one person's
list mean OR, not AND.

The API also applies a minimum average rating and minimum rating count.
Eligible movies are ordered by average rating descending, then number of
ratings descending, then movie ID ascending to break ties consistently.
The response shows which genres matched each viewer, so the recommendation
can be explained. There is no fallback that ignores one viewer's preferences.

This is a transparent genre-based rule, not a trained prediction model.
MovieLens averages use a 0.5–5 rating scale. Films with few ratings may have
unreliable averages; the default minimum count is 10. Old MovieLens data,
broad genre labels, and average ratings cannot guarantee individual enjoyment.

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

Each genre list must contain 1–20 nonblank names from `/match/genres`.
Case and surrounding spaces are normalized, and repeated names are removed.
`min_rating` must be 0–5 (default 0); `min_num_ratings` must be a positive
integer (default 10); `limit` must be an integer from 1–100 (default 10).
The interface starts at a minimum average rating of 3.0.

The response contains canonical `viewer1_genres`, `viewer2_genres`, `count`,
and `movies`. `count` is the number of returned movies, capped by `limit`.
Each movie contains `movie_id`, `title`, nullable `year`, `avg_rating`,
`num_ratings`, `genres`, `viewer1_matches`, and `viewer2_matches`.

- Valid request with no joint match: HTTP 200, `count: 0`, `movies: []`.
- Invalid or unknown input: HTTP 422 with validation information.
- Missing, empty, or unavailable database: HTTP 503 with setup guidance.
- The interface handles API connection failures and empty results.

### Files and later integration

| File | Responsibility |
| --- | --- |
| `src/matching.py` | Parameterized SQLite queries and matching logic |
| `src/match_routes.py` | Input validation, API router, database errors |
| `src/match_ui.py` | Reusable `render_two_viewer_match(api_base_url=None)` component |
| `match_api.py` | Standalone API entry point for this feature |
| `match_app.py` | Standalone Streamlit entry point for this feature |
| `tests/test_matching.py` | D's backend and API tests |
| `tests/test_match_ui.py` | D's Streamlit form tests |

When the shared API is ready, it can register `src.match_routes.router` with
`app.include_router(router)`. C can call `render_two_viewer_match()` inside
the match tab, optionally passing the shared API base URL. The component
does not configure the overall page or access SQLite directly.

### Tests

```bash
python -m pytest -q
```

Tests create temporary SQLite data and do not need the MovieLens download or
running servers. They verify two-sided matching, shared genres, multi-select
behavior, filters, tie-breaking, empty results, input validation, SQL parameter
safety, database errors, and the Streamlit form's results and error messages.
UI tests send their requests through the real FastAPI test client to the
temporary database.

See [D's demo notes](docs/two-viewer-demo.md) for a short demonstration and
explanation of the feature. Develop on `feature/two-viewer-match`, open a PR,
and have a teammate review it before merging into `main`.
>>>>>>> main
