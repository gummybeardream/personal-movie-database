import tempfile
import unittest
from pathlib import Path

import duckdb
import polars as pl

from scripts.load_data import create_database


class TestDatabaseCreation(unittest.TestCase):
    def test_create_database_stores_all_tables(self) -> None:
        movies = pl.DataFrame(
            {
                "movie_id": [1],
                "name": ["Test Movie"],
                "year": [2001],
                "rank": [8.0],
            }
        )
        actors = pl.DataFrame(
            {
                "actor_id": [10],
                "first_name": ["Test"],
                "last_name": ["Actor"],
                "gender": ["F"],
            }
        )
        genres = pl.DataFrame(
            {
                "movie_id": [1],
                "genre": ["Drama"],
            }
        )
        roles = pl.DataFrame(
            {
                "actor_id": [10],
                "movie_id": [1],
                "role": ["Lead"],
            }
        )

        with tempfile.TemporaryDirectory() as temp_directory:
            database_path = Path(temp_directory) / "test.duckdb"

            create_database(
                movies,
                actors,
                genres,
                roles,
                database_path=database_path,
            )

            connection = duckdb.connect(
                str(database_path),
                read_only=True,
            )

            try:
                for table_name in (
                    "movies",
                    "actors",
                    "genres",
                    "roles",
                ):
                    stored_count = connection.execute(
                        f"SELECT COUNT(*) FROM {table_name}"
                    ).fetchone()[0]

                    self.assertEqual(stored_count, 1)

            finally:
                connection.close()


if __name__ == "__main__":
    unittest.main()