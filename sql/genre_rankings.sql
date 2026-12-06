SELECT
    g.genre,
    COUNT(*) AS movie_count,
    ROUND(AVG(m.rank), 2) AS average_rank
FROM genres AS g
JOIN movies AS m ON g.movie_id = m.movie_id
GROUP BY g.genre
ORDER BY average_rank DESC, g.genre ASC;