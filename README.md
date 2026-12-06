# Personal Movie Database

## Project Overview

This project evaluates Go as a language for building a database-backed personal movie application. Python and Polars read and validate four edited IMDb CSV files. The validated data is stored in a DuckDB relational database, which is then accessed by a Go command-line application.

The current application connects to DuckDB in read-only mode, reports the number of movies in the database, and executes a SQL JOIN query that ranks genres by average movie rank.

## Dataset

The assignment data is based on an IMDb archive maintained by Northwestern University:

https://arch.library.northwestern.edu/concern/datasets/3484zh40n

The assignment provides four edited CSV files containing movies released from 2000 through 2004:

| Table | Rows | Columns |
|---|---:|---|
| Movies | 11,502 | `movie_id`, `name`, `year`, `rank` |
| Actors | 130,002 | `actor_id`, `first_name`, `last_name`, `gender` |
| Genres | 18,548 | `movie_id`, `genre` |
| Roles | 203,027 | `actor_id`, `movie_id`, `role` |

The CSV files are not stored in Git because they are source datasets provided separately for the assignment. They should be placed in the local `data/` directory.

## Relational Schema

The database contains four related tables. The complete DuckDB schema is defined in `sql/schema.sql`.

### Movies

The `movies` table stores the movie name, release year, and IMDb rank.

- `movie_id` is the primary key.
- `year` must be 2000 or later.
- `rank` must be between 0 and 10.

### Actors

The `actors` table stores actor names and gender values.

- `actor_id` is the primary key.
- `gender` must be either `M` or `F`.

### Genres

The `genres` table connects movies to their genres.

- `(movie_id, genre)` is a composite primary key.
- `movie_id` is a foreign key referencing `movies.movie_id`.
- A movie may have more than one genre.

### Roles

The `roles` table connects actors to movies and records character or role names.

- `(actor_id, movie_id, role)` is a composite primary key.
- `actor_id` references `actors.actor_id`.
- `movie_id` references `movies.movie_id`.
- Blank role names from the source data are preserved as empty strings.

This table represents the many-to-many relationship between actors and movies: an actor can appear in multiple movies, and a movie can contain multiple actors.

## Project Structure

```text
personal-movie-database/
├── cmd/
│   └── movies/
│       ├── main.go
│       └── main_test.go
├── data/
│   ├── source CSV files
│   └── movies.duckdb
├── scripts/
│   └── load_data.py
├── sql/
│   ├── genre_rankings.sql
│   └── schema.sql
├── tests/
│   ├── test_database.py
│   └── test_validation.py
├── go.mod
├── go.sum
├── requirements.txt
└── README.md
```

## Setup

### Prerequisites

This project has been developed and tested with:

- Python 3.12
- Go 1.27.1
- Polars 2.2.0
- DuckDB for Python 2.0.1
- PyArrow 26.0.1
- DuckDB Go client 2.0.1

The DuckDB Go client uses cgo, so a C compiler is required.

Use these commands to set up the repository:

```bash
git clone https://github.com/gummybeardream/personal-movie-database.git
cd personal-movie-database
mkdir -p data
go mod download
```

### Python Environment

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the Python dependencies:

```bash
python -m pip install -r requirements.txt
```

Place these four files in `data/`:

```text
aan520_w5a_movies2000After.csv
aan520_w5a_actors2000After.csv
aan520_w5a_genres2000After.csv
aan520_w5a_roles2000After.csv
```

## Loading and Validating the Data

Run the Polars loader from the repository root:

```bash
python scripts/load_data.py
```

The loader:

1. Reads all four CSV files with explicit Polars data types.
2. Checks required values.
3. Checks primary-key and composite-key uniqueness.
4. Validates movie years and ranks.
5. Validates actor gender values.
6. Checks foreign-key relationships.
7. Executes the relational schema.
8. Inserts the validated DataFrames into DuckDB.
9. Verifies the number of stored rows.

The command creates `data/movies.duckdb`. If that generated database already exists, the loader removes and rebuilds it from the source CSV files.

## Go Application

The Go application uses Go's standard `database/sql` interface and the DuckDB Go driver. It opens `data/movies.duckdb` in read-only mode.

Run it from the repository root:

```bash
go run ./cmd/movies
```

The application currently:

- Checks that DuckDB can be opened.
- Prints the number of movies.
- Executes a JOIN query between genres and movies.
- Displays genre counts and average ranks.

Display the default top five genres

```bash
go run ./cmd/movies
```

Display the top three genres

```bash
go run ./cmd/movies 3
```

The optional command-line argument controls how many genres are displayed. It must be a positive whole number. The application rejects nonnumeric values, zero, negative values, and multiple arguments. If no argument is supplied, the application displays five genres.

## SQL Queries and Results

The genre-ranking query is stored in `sql/genre_rankings.sql`:

```sql
SELECT
    g.genre,
    COUNT(*) AS movie_count,
    ROUND(AVG(m.rank), 2) AS average_rank
FROM genres AS g
JOIN movies AS m ON g.movie_id = m.movie_id
GROUP BY g.genre
ORDER BY average_rank DESC, g.genre ASC;
```

### Example Query Results

| Genre | Movie count | Average rank |
|---|---:|---:|
| Documentary | 1,047 | 6.98 |
| Short | 2,055 | 6.84 |
| War | 154 | 6.64 |
| Animation | 416 | 6.55 |
| Music | 112 | 6.42 |

Documentary has the highest average rank, but genre counts should be considered because averages based on differently sized groups are not directly equivalent.

## Testing

Run the Python tests with:

```bash
python -m unittest discover -s tests -v
```
The current suite contains nine tests using synthetic data. It tests:

- Valid unique keys
- Duplicate primary keys
- Missing required values
- Invalid years
- Invalid ranks
- Invalid gender values
- Missing movie references
- Missing actor references
- DuckDB table creation and insertion

Run the current Go checks with:

```bash
go test ./...
go vet ./...
```

`main_test.go` uses a table-driven test for command-line input validation. It tests the default limit, a valid limit, nonnumeric input, zero, a negative number, and multiple arguments.

## Building the Executable

Build using this command:

```bash
mkdir -p bin
go build -o bin/movies ./cmd/movies
./bin/movies
./bin/movies 3
```
The executable was verified as a macOS ARM64 command-line executable. The bin directory is excluded from Git.

The executable must currently be launched from the repository root because it accesses data/movies.duckdb using a relative path.

## Personal Movie Collection Plans

A future collection table could record movies in my personal collection. Possible columns include:

- A collection entry ID
- A movie ID referencing the movies table
- Physical or digital format
- Storage location
- Date acquired
- Personal rating
- Viewing status
- Personal notes

This would allow the application to distinguish movies listed in IMDb from movies I actually own or can access. It would also be useful to use this database to keep track of movies I've seen and which ones I want to see in the future based on genres I enjoy.

I could record whether a movie is stored on a physical shelf, an external drive, or a digital service. The application could let me search my collection, filter movies by format or location, update viewing status, and identify unwatched movies in genres I enjoy. Unlike IMDb, it would combine public movie information with private information about what I own, where it is stored, and how I rated it.

## Future Enhancements

Possible future enhancements include:

- Searching by title, actor, genre, or year
- Filtering by minimum movie count
- Recording personal collection locations
- Recording personal ratings and reviews
- Tracking watched and unwatched movies
- Exporting query results
- Adding a recommendation system after collecting sufficient personal rating data

These are proposed features and are not part of the current implementation.

## GenAI Tools

Codex was used as a programming tutor during this project. It helped with:

- Interpreting the assignment requirements
- Inspecting the structure and relationships of the CSV data
- Explaining relational database concepts
- Reviewing SQL written by the student
- Explaining Python, Polars, DuckDB, Go, Git, and terminal concepts
- Reviewing code and identifying errors
- Planning validation rules and synthetic tests
- Organizing project documentation

The student created and reviewed the project files, ran the commands, evaluated the output, and corrected errors with AI guidance.
