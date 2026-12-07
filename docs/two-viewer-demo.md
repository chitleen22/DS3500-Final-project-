# D — Two-viewer match: demo notes

Contributor: Jaesung Kim

## Before presenting

Follow the README setup, load MovieLens, and start the API and standalone
Streamlit app. Run `python -m pytest -q`. Later, repeat the demonstration in
the integrated app on the actual presentation computer.

## Short demo

1. Select **Action** for viewer 1 and **Comedy** for viewer 2.
2. Keep the minimum average rating at **3.0**, minimum rating count at **10**,
   and maximum results at **10**. Click **Find movies**.
3. Point to the two match columns. Each result has an Action match for one
   viewer and a Comedy match for the other. The viewers do not need to
   select the same genre because a movie can have several genres.
4. Increase the minimum average rating and search again. Explain how the
   result list changes. Raising filters can produce no results, which is
   displayed as a normal outcome with suggestions for adjusting the search.
5. Show `/docs` and expand `POST /match` to explain the request fields and
   the response's movie list. Show a test in `tests/test_matching.py` that
   excludes movies matching only one person.

## Suggested explanation

“My feature helps two people pick a movie together. Each person chooses
genres, and Streamlit sends their choices to FastAPI through an HTTP request.
The API validates the inputs and queries the SQLite database. It checks each
person's preferences separately, so a movie must satisfy both people. It then
sorts eligible movies by average rating and rating count. The interface shows
the matched genres for each person so users can understand the results.”

## Questions to prepare for

- **What if they like different genres?** An Action/Comedy movie can satisfy
  Action for viewer 1 and Comedy for viewer 2. A movie matching just one
  person is excluded.
- **Does it need every selected genre?** No. At least one per viewer is enough.
- **What if both select the same genre?** One matching genre can satisfy both.
- **What if there are no results?** Return an empty list and suggest broadening
  preferences or lowering rating filters. Do not silently ignore a viewer.
- **Why filter the number of ratings?** One high rating is less reliable than
  many ratings. The default minimum is 10, and users can adjust it.
- **How is the SQL safe?** User input is passed through `?` parameters. Only
  placeholder counts are constructed in the SQL string.
- **How did you test it?** Temporary SQLite records include movies satisfying
  both people, only one person, and neither. API and UI tests check the results,
  filters, invalid inputs, empty results, and database/connection errors.
- **Is this machine learning?** No. It is a rule using movie genres and ratings.
- **What remains for the team?** Register the router and UI component in the
  shared application, connect the other features, complete shared caching,
  obtain teammate PR review, and test the combined presentation flow.
