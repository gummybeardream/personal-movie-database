from pathlib import Path

import duckdb
import polars as pl


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
SCHEMA_PATH = PROJECT_ROOT / "sql" / "schema.sql"
DATABASE_PATH = DATA_DIR / "movies.duckdb"
MOVIES_PATH = DATA_DIR / "aan520_w5a_movies2000After.csv"
ACTORS_PATH = DATA_DIR / "aan520_w5a_actors2000After.csv"
GENRES_PATH = DATA_DIR / "aan520_w5a_genres2000After.csv"
ROLES_PATH = DATA_DIR / "aan520_w5a_roles2000After.csv"


def print_summary(name: str, frame: pl.DataFrame) -> None:
    print(name)
    print(f"Rows: {frame.height}")
    print(f"Columns: {frame.columns}")
    print(frame.head())


def validate_no_nulls(
    table_name: str,
    frame: pl.DataFrame,
    required_columns: list[str],
) -> None:
    for column in required_columns:
        null_count = frame[column].null_count()

        if null_count > 0:
            raise ValueError(
                f"{table_name}.{column} contains {null_count} null values"
            )

    print(f"{table_name}: required-value validation passed")


def validate_unique_key(
    table_name: str,
    frame: pl.DataFrame,
    key_columns: list[str],
) -> None:
    key_data = frame.select(key_columns)
    duplicate_count = key_data.is_duplicated().sum()

    if duplicate_count > 0:
        raise ValueError(
            f"{table_name} contains {duplicate_count} rows with duplicate keys"
        )

    print(f"{table_name}: primary-key validation passed")


def validate_movie_values(movies: pl.DataFrame) -> None:
    invalid_year_count = movies.filter(
        pl.col("year") < 2000
    ).height

    invalid_rank_count = movies.filter(
        (pl.col("rank") < 0) | (pl.col("rank") > 10)
    ).height

    if invalid_year_count > 0:
        raise ValueError(
            f"movies contains {invalid_year_count} invalid years"
        )

    if invalid_rank_count > 0:
        raise ValueError(
            f"movies contains {invalid_rank_count} invalid ranks"
        )

    print("movies: year and rank validation passed")


def validate_actor_values(actors: pl.DataFrame) -> None:
    invalid_gender_count = actors.filter(
        ~pl.col("gender").is_in(["M", "F"])
    ).height

    if invalid_gender_count > 0:
        raise ValueError(
            f"actors contains {invalid_gender_count} invalid gender values"
        )

    print("actors: gender validation passed")


def validate_foreign_key(
    child_table: str,
    child_frame: pl.DataFrame,
    child_column: str,
    parent_table: str,
    parent_frame: pl.DataFrame,
    parent_column: str,
) -> None:
    parent_keys = parent_frame.select(parent_column).unique()

    missing_references = child_frame.join(
        parent_keys,
        left_on=child_column,
        right_on=parent_column,
        how="anti",
    )

    if missing_references.height > 0:
        raise ValueError(
            f"{child_table}.{child_column} contains "
            f"{missing_references.height} values not found in "
            f"{parent_table}.{parent_column}"
        )

    print(
        f"{child_table}.{child_column}: "
        f"foreign-key validation passed"
    )


def create_database(
    movies: pl.DataFrame,
    actors: pl.DataFrame,
    genres: pl.DataFrame,
    roles: pl.DataFrame,
    database_path: Path = DATABASE_PATH,
) -> None:
    if database_path.exists():
        print(f"Removing existing database: {database_path}")
        database_path.unlink()

    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    connection = duckdb.connect(str(database_path))

    try:
        connection.execute("BEGIN TRANSACTION")
        connection.execute(schema_sql)

        tables = (
            ("movies", movies),
            ("actors", actors),
            ("genres", genres),
            ("roles", roles),
        )
    
        for table_name, frame in tables:
            view_name = f"{table_name}_frame"
            connection.register(view_name, frame)
            connection.execute(
                f"INSERT INTO {table_name} SELECT * FROM {view_name}"
            )

        for table_name, frame in tables:
            stored_count = connection.execute(
                f"SELECT COUNT(*) FROM {table_name}"
            ).fetchone()[0]

            if stored_count != frame.height:
                raise ValueError(
                    f"{table_name} contains {stored_count} rows; "
                    f"expected {frame.height}"
                )

            print(
                f"{table_name}: stored {stored_count} rows"
            )

        connection.execute("COMMIT")
        print(f"Created database: {database_path}")

    except Exception:
        connection.execute("ROLLBACK")
        raise

    finally:
        connection.close()


def main() -> None:
    movies = pl.read_csv(
        MOVIES_PATH,
        schema_overrides={
            "movie_id": pl.Int64,
            "name": pl.String,
            "year": pl.Int64,
            "rank": pl.Float64,
        },
    )

    actors = pl.read_csv(
        ACTORS_PATH,
        schema_overrides={
            "actor_id": pl.Int64,
            "first_name": pl.String,
            "last_name": pl.String,
            "gender": pl.String,
        },
    )

    genres = pl.read_csv(
        GENRES_PATH,
        schema_overrides={
            "movie_id": pl.Int64,
            "genre": pl.String,
        },
    )

    roles = pl.read_csv(
        ROLES_PATH,
        schema_overrides={
            "actor_id": pl.Int64,
            "movie_id": pl.Int64,
            "role": pl.String,
        },
        empty_string_is_null=False,
    )

    validate_no_nulls(
        "movies",
        movies,
        ["movie_id", "name", "year", "rank"],
    )
    validate_no_nulls(
        "actors",
        actors,
        ["actor_id", "first_name", "last_name", "gender"],
    )
    validate_no_nulls(
        "genres",
        genres,
        ["movie_id", "genre"],
    )
    validate_no_nulls(
        "roles",
        roles,
        ["actor_id", "movie_id", "role"],
    )

    validate_unique_key("movies", movies, ["movie_id"])
    validate_unique_key("actors", actors, ["actor_id"])
    validate_unique_key("genres", genres, ["movie_id", "genre"])
    validate_unique_key(
        "roles",
        roles,
        ["actor_id", "movie_id", "role"],
    )

    validate_foreign_key(
        "genres",
        genres,
        "movie_id",
        "movies",
        movies,
        "movie_id",
    )

    validate_foreign_key(
        "roles",
        roles,
        "movie_id",
        "movies",
        movies,
        "movie_id",
    )

    validate_foreign_key(
        "roles",
        roles,
        "actor_id",
        "actors",
        actors,
        "actor_id",
    )

    validate_movie_values(movies)
    validate_actor_values(actors)

    create_database(movies, actors, genres, roles)

    print_summary("Movies", movies)
    print_summary("Actors", actors)
    print_summary("Genres", genres)
    print_summary("Roles", roles)


if __name__ == "__main__":
    main()