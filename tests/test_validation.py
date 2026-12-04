import unittest

import polars as pl

from scripts.load_data import (
    validate_actor_values,
    validate_foreign_key,
    validate_movie_values,
    validate_no_nulls,
    validate_unique_key,
)


class TestValidation(unittest.TestCase):
    def test_valid_unique_key_passes(self) -> None:
        movies = pl.DataFrame(
            {
                "movie_id": [1, 2],
            }
        )

        validate_unique_key("movies", movies, ["movie_id"])

    def test_duplicate_key_raises_error(self) -> None:
        movies = pl.DataFrame(
            {
                "movie_id": [1, 1],
            }
        )

        with self.assertRaises(ValueError):
            validate_unique_key("movies", movies, ["movie_id"])

    def test_null_required_value_raises_error(self) -> None:
        movies = pl.DataFrame(
            {
                "movie_id": [1, 2],
                "name": ["Movie One", None],
            }
        )

        with self.assertRaises(ValueError):
            validate_no_nulls(
                "movies",
                movies,
                ["movie_id", "name"],
            )

    def test_invalid_year_raises_error(self) -> None:
        movies = pl.DataFrame(
            {
                "year": [1999],
                "rank": [7.5],
            }
        )

        with self.assertRaises(ValueError):
            validate_movie_values(movies)

    def test_invalid_rank_raises_error(self) -> None:
        movies = pl.DataFrame(
            {
                "year": [2001],
                "rank": [10.5],
            }
        )

        with self.assertRaises(ValueError):
            validate_movie_values(movies)

    def test_invalid_gender_raises_error(self) -> None:
        actors = pl.DataFrame(
            {
                "gender": ["X"],
            }
        )

        with self.assertRaises(ValueError):
            validate_actor_values(actors)

    def test_unknown_movie_reference_raises_error(self) -> None:
        movies = pl.DataFrame(
            {
                "movie_id": [1],
            }
        )
        genres = pl.DataFrame(
            {
                "movie_id": [999],
                "genre": ["Drama"],
            }
        )

        with self.assertRaises(ValueError):
            validate_foreign_key(
                "genres",
                genres,
                "movie_id",
                "movies",
                movies,
                "movie_id",
            )

    def test_unknown_actor_reference_raises_error(self) -> None:
        actors = pl.DataFrame(
            {
                "actor_id": [1],
            }
        )
        roles = pl.DataFrame(
            {
                "actor_id": [999],
                "movie_id": [10],
                "role": ["Example Role"],
            }
        )

        with self.assertRaises(ValueError):
            validate_foreign_key(
                "roles",
                roles,
                "actor_id",
                "actors",
                actors,
                "actor_id",
            )


if __name__ == "__main__":
    unittest.main()