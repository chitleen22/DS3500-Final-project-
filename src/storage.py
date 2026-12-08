import logging
import sqlite3
from pathlib import Path

logger = logging.getLogger(__name__)

CREATE_TABLES = [
    """
    CREATE TABLE IF NOT EXISTS movies (
        movie_id INTEGER PRIMARY KEY,
        title TEXT NOT NULL,
        year INTEGER,
        num_ratings INTEGER NOT NULL,
        avg_rating REAL NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS movie_genres (
        movie_id INTEGER NOT NULL,
        genre TEXT NOT NULL
    )
    """,
]


class MovieStorage:
    def __init__(self, db_path="data/movielens.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.db_path)
        try:
            for sql_statement in CREATE_TABLES:
                connection.execute(sql_statement)
            connection.commit()
            logger.debug(f"Database ready: {self.db_path}")
        finally:
            connection.close()

    def save_movies(self, rows):
        """rows: (movie_id, title, year, num_ratings, avg_rating) tuples."""
        self._replace_rows(
            "DELETE FROM movies",
            "INSERT INTO movies (movie_id, title, year, num_ratings, avg_rating) VALUES (?, ?, ?, ?, ?)",
            rows,
        )

    def save_genres(self, rows):
        """rows: (movie_id, genre) tuples."""
        self._replace_rows(
            "DELETE FROM movie_genres",
            "INSERT INTO movie_genres (movie_id, genre) VALUES (?, ?)",
            rows,
        )

    def _replace_rows(self, delete_statement, insert_statement, rows):
        # One transaction: either all rows are replaced or nothing changes.
        connection = sqlite3.connect(self.db_path)
        try:
            connection.execute(delete_statement)
            connection.executemany(insert_statement, rows)
            connection.commit()
            logger.debug(f"Saved rows={len(rows)}")
        except sqlite3.Error:
            connection.rollback()
            raise
        finally:
            connection.close()

    def run_query(self, sql_statement, params=()):
        """Run a SELECT with ? placeholders and return a list of dictionaries."""
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        try:
            rows = connection.execute(sql_statement, params).fetchall()
            return [dict(row) for row in rows]
        finally:
            connection.close()

    def list_genres(self):
        rows = self.run_query("SELECT DISTINCT genre FROM movie_genres ORDER BY genre")
        return [row["genre"] for row in rows]

    def find_hidden_gems(self, min_rating, min_count, max_count, limit):
        sql_statement = """
        SELECT movie_id, title, year, num_ratings, avg_rating
        FROM movies
        WHERE avg_rating >= ? AND num_ratings >= ? AND num_ratings <= ?
        ORDER BY avg_rating DESC, num_ratings DESC
        LIMIT ?
        """
        return self.run_query(sql_statement, (min_rating, min_count, max_count, limit))
