from pathlib import Path

import polars as pl


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
MOVIES_PATH = DATA_DIR / "aan520_w5a_movies2000After.csv"
ACTORS_PATH = DATA_DIR / "aan520_w5a_actors2000After.csv"
GENRES_PATH = DATA_DIR / "aan520_w5a_genres2000After.csv"
ROLES_PATH = DATA_DIR / "aan520_w5a_roles2000After.csv"

def print_summary(name: str, frame: pl.DataFrame) -> None:
    print(name)
    print(f"Rows: {frame.height}")
    print(f"Columns: {frame.columns}")
    print(frame.head())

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

print_summary("Movies", movies)
print_summary("Actors", actors)
print_summary("Genres", genres)
print_summary("Roles", roles)