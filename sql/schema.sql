CREATE TABLE movies (
    movie_id INTEGER PRIMARY KEY,
    name VARCHAR NOT NULL,
    year INTEGER NOT NULL,
    rank DOUBLE NOT NULL,
    CHECK (year >= 2000),
    CHECK (rank >= 0 AND rank <= 10)
);

CREATE TABLE actors (
    actor_id INTEGER PRIMARY KEY,
    first_name VARCHAR NOT NULL,
    last_name VARCHAR NOT NULL,
    gender VARCHAR NOT NULL,
    CHECK (gender IN ('M', 'F'))
);


CREATE TABLE genres (
    movie_id INTEGER NOT NULL,
    genre VARCHAR NOT NULL,
    PRIMARY KEY (movie_id, genre),
    FOREIGN KEY (movie_id) REFERENCES movies(movie_id)
);

CREATE TABLE roles (
    actor_id INTEGER NOT NULL,
    movie_id INTEGER NOT NULL,
    role VARCHAR NOT NULL,
    PRIMARY KEY (actor_id, movie_id, role),
    FOREIGN KEY (actor_id) REFERENCES actors(actor_id),
    FOREIGN KEY (movie_id) REFERENCES movies(movie_id)
);
