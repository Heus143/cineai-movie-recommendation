
def clean_data(movies, ratings, tags):
    """
    Clean MovieLens movies, ratings, and tags datasets.
    """

    movies = movies.copy()
    ratings = ratings.copy()
    tags = tags.copy()

    # Remove duplicate records
    movies = movies.drop_duplicates(subset="movieId")
    ratings = ratings.drop_duplicates()
    tags = tags.drop_duplicates()

    # Remove missing essential values
    movies = movies.dropna(subset=["movieId", "title"])
    ratings = ratings.dropna(
        subset=["userId", "movieId", "rating"]
    )
    tags = tags.dropna(
        subset=["userId", "movieId", "tag"]
    )

    # Clean movie genres
    movies["genres"] = movies["genres"].fillna("")

    # Remove invalid ratings
    ratings = ratings[
        ratings["rating"].between(0.5, 5.0)
    ]

    # Remove invalid IDs
    ratings = ratings[
        (ratings["userId"] > 0) &
        (ratings["movieId"] > 0)
    ]

    tags = tags[
        (tags["userId"] > 0) &
        (tags["movieId"] > 0)
    ]

    # Standardize tag text
    tags["tag"] = tags["tag"].astype(str).str.strip()
    tags = tags[tags["tag"] != ""]

    return movies, ratings, tags


def check_data_quality(movies, ratings, tags):
    """
    Display basic data quality information.
    """

    print("\n========== DATA QUALITY REPORT ==========")

    print("\nMovies Dataset:")
    print("Rows:", len(movies))
    print("Missing Values:\n", movies.isnull().sum())
    print("Duplicate Movie IDs:", movies["movieId"].duplicated().sum())

    print("\nRatings Dataset:")
    print("Rows:", len(ratings))
    print("Missing Values:\n", ratings.isnull().sum())
    print("Duplicate Records:", ratings.duplicated().sum())

    print("\nTags Dataset:")
    print("Rows:", len(tags))
    print("Missing Values:\n", tags.isnull().sum())

    print("\nData Cleaning Completed!")
    print("=========================================")
