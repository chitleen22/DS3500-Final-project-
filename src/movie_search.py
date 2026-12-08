from .storage import MovieStorage


def search_movies(genre=None, year_min=None, year_max=None,
                  min_rating=0.5, min_ratings=50, limit=10, storage=None):
    if storage is None:
        storage = MovieStorage()
    sql = [
        "SELECT m.movie_id, m.title, m.year, m.num_ratings, m.avg_rating",
        "FROM movies m",
        "WHERE m.avg_rating >= ? AND m.num_ratings >= ?",
    ]
    params = [min_rating, min_ratings]

    if year_min is not None:
        sql.append("AND m.year >= ?")
        params.append(year_min)
    if year_max is not None:
        sql.append("AND m.year <= ?")
        params.append(year_max)
    if genre:
        sql.append(
            "AND EXISTS (SELECT 1 FROM movie_genres g "
            "WHERE g.movie_id = m.movie_id AND g.genre = ?)"
        )
        params.append(genre)

    sql.append("ORDER BY m.avg_rating DESC, m.num_ratings DESC, m.movie_id ASC LIMIT ?")
    params.append(limit)

    return storage.run_query(" ".join(sql), tuple(params))