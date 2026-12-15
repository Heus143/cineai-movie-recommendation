
import duckdb


def create_database(ratings):
    """
    Create an in-memory DuckDB database and
    generate movie rating statistics.
    """

    if ratings is None or ratings.empty:
        raise ValueError("Ratings dataset is empty.")

    required_columns = {"userId", "movieId", "rating"}

    missing_columns = required_columns - set(ratings.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    connection = duckdb.connect(":memory:")

    try:
        connection.register("ratings_data", ratings)

        result = connection.execute("""
            SELECT
                COUNT(*) AS total_ratings,
                COUNT(DISTINCT userId) AS total_users,
                COUNT(DISTINCT movieId) AS total_movies,
                COALESCE(ROUND(AVG(rating), 2), 0)
                    AS average_rating
            FROM ratings_data
        """).df()

        return result

    finally:
        connection.close()
