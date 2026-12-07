"""Movie recommendations that satisfy both viewers' genre preferences."""


def find_matches(storage, viewer1_genres, viewer2_genres, min_rating=0.0,
                 min_num_ratings=10, limit=10):
    """Require at least one preferred genre per viewer; rank by rating/count/id."""
    viewer1 = {genre.lower() for genre in viewer1_genres}
    viewer2 = {genre.lower() for genre in viewer2_genres}
    if not viewer1 or not viewer2:
        raise ValueError("Both viewers must select at least one genre.")

    placeholders1 = ", ".join("?" for _ in viewer1)
    placeholders2 = ", ".join("?" for _ in viewer2)
    # EXISTS avoids duplicate movies when several selected genres match.
    movies = storage.run_query(
        f"""
        SELECT m.movie_id, m.title, m.year, m.avg_rating, m.num_ratings
        FROM movies AS m
        WHERE m.avg_rating >= ? AND m.num_ratings >= ?
          AND EXISTS (
              SELECT 1 FROM movie_genres AS g
              WHERE g.movie_id = m.movie_id
                AND LOWER(g.genre) IN ({placeholders1})
          )
          AND EXISTS (
              SELECT 1 FROM movie_genres AS g
              WHERE g.movie_id = m.movie_id
                AND LOWER(g.genre) IN ({placeholders2})
          )
        ORDER BY m.avg_rating DESC, m.num_ratings DESC, m.movie_id ASC
        LIMIT ?
        """,
        (min_rating, min_num_ratings, *sorted(viewer1), *sorted(viewer2), limit),
    )
    if not movies:
        return []

    ids = [movie["movie_id"] for movie in movies]
    genre_rows = storage.run_query(
        f"SELECT DISTINCT movie_id, genre FROM movie_genres "
        f"WHERE movie_id IN ({', '.join('?' for _ in ids)}) ORDER BY genre",
        ids,
    )
    genres_by_movie = {movie_id: [] for movie_id in ids}
    for row in genre_rows:
        genres_by_movie[row["movie_id"]].append(row["genre"])
    for movie in movies:
        genres = genres_by_movie[movie["movie_id"]]
        movie["genres"] = genres
        movie["viewer1_matches"] = [g for g in genres if g.lower() in viewer1]
        movie["viewer2_matches"] = [g for g in genres if g.lower() in viewer2]
    return movies
