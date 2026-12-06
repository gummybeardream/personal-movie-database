package main

import (
	"database/sql"
	"fmt"
	"log"

	_ "github.com/duckdb/duckdb-go/v2"
)

const databasePath = "data/movies.duckdb?access_mode=read_only"
const genreRankingsQuery = `
	SELECT
		g.genre,
		COUNT(*) AS movie_count,
		ROUND(AVG(m.rank), 2) AS average_rank
	FROM genres AS g
	JOIN movies AS m ON g.movie_id = m.movie_id
	GROUP BY g.genre
	ORDER BY average_rank DESC, g.genre ASC
`

func main() {
	if err := run(); err != nil {
		log.Fatal(err)
	}
}

func run() error {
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

	if err := printGenreRankings(db); err != nil {
		return err
	}

	return nil
}

func printGenreRankings(db *sql.DB) error {
	rows, err := db.Query(genreRankingsQuery)
	if err != nil {
		return fmt.Errorf("query genre rankings: %w", err)
	}
	defer rows.Close()

	fmt.Println("\nAverage movie rank by genre:")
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
