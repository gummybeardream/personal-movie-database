package main

import (
	"database/sql"
	"fmt"
	"log"
	"os"
	"strconv"

	_ "github.com/duckdb/duckdb-go/v2"
)

const databasePath = "data/movies.duckdb?access_mode=read_only"
const defaultGenreLimit = 5
const genreRankingsQuery = `
	SELECT
		g.genre,
		COUNT(*) AS movie_count,
		ROUND(AVG(m.rank), 2) AS average_rank
	FROM genres AS g
	JOIN movies AS m ON g.movie_id = m.movie_id
	GROUP BY g.genre
	ORDER BY average_rank DESC, g.genre ASC
	LIMIT ?
`

func main() {
	if err := run(os.Args[1:]); err != nil {
		log.Fatal(err)
	}
}

func run(args []string) error {
	limit, err := parseGenreLimit(args)
	if err != nil {
		return err
	}

	db, err := sql.Open("duckdb", databasePath)
	if err != nil {
		return fmt.Errorf("open database: %w", err)
	}
	defer db.Close()

	if err := db.Ping(); err != nil {
		return fmt.Errorf("connect to database: %w", err)
	}

	var movieCount int
	err = db.QueryRow("SELECT COUNT(*) FROM movies").Scan(&movieCount)
	if err != nil {
		return fmt.Errorf("query movie count: %w", err)
	}

	fmt.Printf("Movies in database: %d\n", movieCount)

	if err := printGenreRankings(db, limit); err != nil {
		return err
	}

	return nil
}

func parseGenreLimit(args []string) (int, error) {
	if len(args) == 0 {
		return defaultGenreLimit, nil
	}

	if len(args) > 1 {
		return 0, fmt.Errorf("usage: movies [number-of-genres]")
	}

	limit, err := strconv.Atoi(args[0])
	if err != nil {
		return 0, fmt.Errorf("number of genres must be a whole number")
	}

	if limit < 1 {
		return 0, fmt.Errorf("number of genres must be at least 1")
	}

	return limit, nil
}

func printGenreRankings(db *sql.DB, limit int) error {
	rows, err := db.Query(genreRankingsQuery, limit)
	if err != nil {
		return fmt.Errorf("query genre rankings: %w", err)
	}
	defer rows.Close()

	fmt.Printf("\nTop %d genres by average movie rank:\n", limit)
	fmt.Printf("%-15s %12s %14s\n", "Genre", "Movie Count", "Average Rank")

	for rows.Next() {
		var genre string
		var movieCount int64
		var averageRank float64

		if err := rows.Scan(&genre, &movieCount, &averageRank); err != nil {
			return fmt.Errorf("read genre ranking: %w", err)
		}

		fmt.Printf("%-15s %12d %14.2f\n", genre, movieCount, averageRank)
	}

	if err := rows.Err(); err != nil {
		return fmt.Errorf("iterate genre rankings: %w", err)
	}

	return nil
}
